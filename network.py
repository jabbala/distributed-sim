"""
Network communication layer for the distributed system simulator.

Handles message passing, network delays, and partition simulation.
"""
from typing import Dict, List, Tuple, Optional, Callable
from dataclasses import dataclass
import logging
import random
import time
from threading import Thread, Lock

from node import Node, Message
from constants import MessageType, NodeStatus

logger = logging.getLogger(__name__)


@dataclass
class NetworkConfig:
    """Configuration for network behavior."""
    latency_ms: int = 10  # Message latency
    drop_rate: float = 0.0  # Percentage of dropped messages (0-1)
    partition_probability: float = 0.0  # Probability of network partition
    partition_duration_ms: int = 5000  # Duration of partition


class Network:
    """
    Network abstraction that simulates message passing between nodes.
    
    Handles network delays, drops, and partitions.
    """

    def __init__(self, config: NetworkConfig = None):
        """
        Initialize the network.
        
        Args:
            config: Network configuration
        """
        self.config = config or NetworkConfig()
        self.nodes: Dict[str, Node] = {}
        self.message_queue: List[Tuple[Message, float]] = []  # (message, delivery_time)
        self.partitions: Dict[Tuple[str, str], bool] = {}  # (node1, node2) -> is_partitioned
        self.lock = Lock()
        
        self._message_callbacks: Dict[MessageType, List[Callable]] = {}
        
        logger.info("Network initialized")

    def register_node(self, node: Node) -> None:
        """Register a node in the network."""
        self.nodes[node.node_id] = node
        logger.info(f"Node {node.node_id} registered in network")

    def subscribe_to_messages(self, message_type: MessageType, callback: Callable) -> None:
        """Subscribe to messages of a specific type."""
        if message_type not in self._message_callbacks:
            self._message_callbacks[message_type] = []
        self._message_callbacks[message_type].append(callback)

    def send_message(self, message: Message) -> bool:
        """
        Send a message through the network.
        
        Args:
            message: Message to send
            
        Returns:
            True if message was queued
        """
        with self.lock:
            # Check if sender and receiver are partitioned
            if self._are_partitioned(message.sender_id, message.receiver_id):
                logger.warning(
                    f"Message dropped: partition between {message.sender_id} "
                    f"and {message.receiver_id}"
                )
                return False
            
            # Simulate message drop
            if random.random() < self.config.drop_rate:
                logger.warning(f"Message dropped: {message.message_type.name}")
                return False
            
            # Simulate network latency
            delivery_time = time.time() + (self.config.latency_ms / 1000.0)
            self.message_queue.append((message, delivery_time))
            
            logger.debug(
                f"Message queued: {message.message_type.name} from {message.sender_id} "
                f"to {message.receiver_id}"
            )
            return True

    def broadcast_message(self, message: Message, exclude: List[str] = None) -> int:
        """
        Broadcast a message to all nodes.
        
        Args:
            message: Message to broadcast
            exclude: Node IDs to exclude
            
        Returns:
            Number of messages sent
        """
        exclude = exclude or []
        count = 0
        
        for node_id in self.nodes:
            if node_id not in exclude and node_id != message.sender_id:
                # Create individual message for each receiver
                individual_message = Message(
                    message_type=message.message_type,
                    sender_id=message.sender_id,
                    receiver_id=node_id,
                    timestamp=message.timestamp,
                    data=message.data.copy()
                )
                if self.send_message(individual_message):
                    count += 1
        
        return count

    def process_messages(self) -> int:
        """
        Process all pending messages that are ready for delivery.
        
        Returns:
            Number of messages processed
        """
        with self.lock:
            current_time = time.time()
            processed = 0
            remaining = []
            
            for message, delivery_time in self.message_queue:
                if delivery_time <= current_time:
                    # Deliver message
                    if self._deliver_message(message):
                        processed += 1
                else:
                    remaining.append((message, delivery_time))
            
            self.message_queue = remaining
            return processed

    def _deliver_message(self, message: Message) -> bool:
        """Deliver a single message to its receiver."""
        receiver = self.nodes.get(message.receiver_id)
        
        if not receiver:
            logger.warning(f"Receiver {message.receiver_id} not found")
            return False
        
        # Route message based on type
        if message.message_type == MessageType.REPLICATE:
            receiver.receive_replication(message)
        elif message.message_type == MessageType.READ:
            pass  # Handled by client
        elif message.message_type == MessageType.WRITE:
            pass  # Handled by client
        
        # Trigger callbacks
        if message.message_type in self._message_callbacks:
            for callback in self._message_callbacks[message.message_type]:
                callback(message)
        
        logger.debug(f"Message delivered: {message.message_type.name} to {message.receiver_id}")
        return True

    def create_partition(self, node1_id: str, node2_id: str) -> bool:
        """
        Create a network partition between two nodes.
        
        Args:
            node1_id: First node ID
            node2_id: Second node ID
            
        Returns:
            True if partition created
        """
        with self.lock:
            key = tuple(sorted([node1_id, node2_id]))
            self.partitions[key] = True
            
            # Update node status
            node1 = self.nodes.get(node1_id)
            node2 = self.nodes.get(node2_id)
            
            if node1:
                node1.status = NodeStatus.PARTITIONED
            if node2:
                node2.status = NodeStatus.PARTITIONED
            
            logger.warning(f"Network partition created between {node1_id} and {node2_id}")
            return True

    def heal_partition(self, node1_id: str, node2_id: str) -> bool:
        """
        Heal a network partition.
        
        Args:
            node1_id: First node ID
            node2_id: Second node ID
            
        Returns:
            True if partition healed
        """
        with self.lock:
            key = tuple(sorted([node1_id, node2_id]))
            if key in self.partitions:
                del self.partitions[key]
            
            # Update node status
            node1 = self.nodes.get(node1_id)
            node2 = self.nodes.get(node2_id)
            
            if node1:
                node1.status = NodeStatus.HEALTHY
            if node2:
                node2.status = NodeStatus.HEALTHY
            
            logger.info(f"Network partition healed between {node1_id} and {node2_id}")
            return True

    def _are_partitioned(self, node1_id: str, node2_id: str) -> bool:
        """Check if two nodes are partitioned."""
        key = tuple(sorted([node1_id, node2_id]))
        return self.partitions.get(key, False)

    def get_network_stats(self) -> Dict:
        """Get network statistics."""
        return {
            "total_nodes": len(self.nodes),
            "pending_messages": len(self.message_queue),
            "active_partitions": len(self.partitions),
            "latency_ms": self.config.latency_ms,
            "drop_rate": self.config.drop_rate
        }
