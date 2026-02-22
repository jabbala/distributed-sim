"""
Leader node implementation for the distributed system.

Handles write coordination, replication, and consensus decisions.
"""
from typing import List, Tuple, Dict, Any, Optional
import logging
import time
import uuid

from node import Node, Message
from constants import Role, MessageType, CAP_Mode

logger = logging.getLogger(__name__)


class Leader(Node):
    """
    Leader node that coordinates writes and maintains consistency.
    
    Extends the base Node class with leader-specific functionality.
    """

    def __init__(
        self,
        node_id: str,
        cap_mode: CAP_Mode = CAP_Mode.AP,
        replication_delay_ms: int = 100
    ):
        """
        Initialize a leader node.
        
        Args:
            node_id: Unique identifier for the leader
            cap_mode: CAP theorem trade-off mode
            replication_delay_ms: Delay for replication
        """
        super().__init__(node_id, role=Role.LEADER, cap_mode=cap_mode, 
                        replication_delay_ms=replication_delay_ms)
        
        self.replicas: List[str] = []
        self.replication_acks: Dict[str, int] = {}  # replica_id -> acks received
        self.pending_writes: Dict[str, Dict[str, Any]] = {}  # operation_id -> write data
        
        logger.info(f"Leader {node_id} initialized")

    def register_replica(self, replica_id: str) -> bool:
        """
        Register a replica with this leader.
        
        Args:
            replica_id: ID of the replica to register
            
        Returns:
            True if registered successfully
        """
        if replica_id not in self.replicas:
            self.replicas.append(replica_id)
            self.replication_acks[replica_id] = 0
            logger.info(f"Leader {self.node_id} registered replica {replica_id}")
            return True
        return False

    def receive_write_request(
        self,
        key: str,
        value: Any
    ) -> Tuple[bool, str, str]:
        """
        Receive and process a write request from a client.
        
        Args:
            key: Key to write
            value: Value to write
            
        Returns:
            (success, message, operation_id)
        """
        if not self.is_available:
            return False, "Leader is unavailable", ""
        
        if not self.is_leader:
            return False, "Not a leader", ""
        
        operation_id = str(uuid.uuid4())
        
        try:
            # Perform local write
            success, msg = self.write(key, value, operation_id)
            
            if not success:
                return False, msg, operation_id
            
            # Store pending write for replication tracking
            self.pending_writes[operation_id] = {
                "key": key,
                "value": value,
                "timestamp": time.time(),
                "acks_required": self._get_acks_required()
            }
            
            # Handle based on CAP mode
            if self.cap_mode == CAP_Mode.AP:
                # Availability + Partition Tolerance
                # Return success immediately, replicate asynchronously
                self.replicate_write(key, value, operation_id)
                return True, "Write accepted (will be replicated)", operation_id
            
            elif self.cap_mode == CAP_Mode.CA:
                # Consistency + Availability (no partition handling)
                # Wait for all replicas to acknowledge
                return self._wait_for_replication(operation_id)
            
            elif self.cap_mode == CAP_Mode.CP:
                # Consistency + Partition Tolerance
                # Wait for majority acknowledgment
                return self._wait_for_majority(operation_id)
            
            else:
                return True, "Write accepted", operation_id
        
        except Exception as e:
            logger.error(f"Write request failed: {str(e)}")
            return False, str(e), operation_id

    def receive_read_request(self, key: str) -> Tuple[bool, Any]:
        """
        Receive and process a read request.
        
        Args:
            key: Key to read
            
        Returns:
            (success, value)
        """
        if not self.is_available:
            return False, None
        
        success, value = self.read(key)
        return success, value

    def replicate_write(self, key: str, value: Any, operation_id: str) -> int:
        """
        Broadcast write to replicas.
        
        Args:
            key: Key to replicate
            value: Value to replicate
            operation_id: Operation identifier
            
        Returns:
            Number of replicas notified
        """
        if not self.replicas:
            return 0
        
        count = 0
        for replica_id in self.replicas:
            message = Message(
                message_type=MessageType.REPLICATE,
                sender_id=self.node_id,
                receiver_id=replica_id,
                timestamp=time.time(),
                data={
                    "key": key,
                    "value": value,
                    "operation_id": operation_id
                }
            )
            self.pending_replications[operation_id] = message
            count += 1
        
        logger.info(f"Leader {self.node_id} replicating {key} to {count} replicas")
        return count

    def mark_replica_acked(self, operation_id: str, replica_id: str) -> int:
        """
        Mark that a replica acknowledged a write.
        
        Args:
            operation_id: Operation identifier
            replica_id: ID of the replica that acknowledged
            
        Returns:
            Total acks received for this operation
        """
        if operation_id not in self.pending_writes:
            return 0
        
        self.replication_acks[replica_id] = self.replication_acks.get(replica_id, 0) + 1
        
        total_acks = sum(1 for rid in self.replicas 
                        if self.replication_acks.get(rid, 0) > 0)
        
        logger.info(f"Operation {operation_id} has {total_acks} acks out of {len(self.replicas)}")
        return total_acks

    def _get_acks_required(self) -> int:
        """Get number of acks required based on CAP mode."""
        if self.cap_mode == CAP_Mode.AP:
            return 0  # No acks required, eventual consistency
        elif self.cap_mode == CAP_Mode.CA:
            return len(self.replicas)  # All acks required
        elif self.cap_mode == CAP_Mode.CP:
            return (len(self.replicas) // 2) + 1  # Majority
        return 0

    def _wait_for_replication(self, operation_id: str, timeout_ms: int = 5000) -> Tuple[bool, str, str]:
        """Wait for all replicas to acknowledge."""
        required_acks = len(self.replicas)
        start_time = time.time()
        
        while time.time() - start_time < (timeout_ms / 1000.0):
            acked = sum(1 for rid in self.replicas 
                       if self.replication_acks.get(rid, 0) > 0)
            
            if acked >= required_acks:
                logger.info(f"Operation {operation_id} fully replicated")
                return True, "Write replicated to all nodes", operation_id
            
            time.sleep(0.01)  # Small sleep to avoid busy waiting
        
        logger.warning(f"Operation {operation_id} replication timeout")
        return False, "Replication timeout", operation_id

    def _wait_for_majority(self, operation_id: str, timeout_ms: int = 5000) -> Tuple[bool, str, str]:
        """Wait for majority of replicas to acknowledge."""
        required_acks = (len(self.replicas) // 2) + 1
        start_time = time.time()
        
        while time.time() - start_time < (timeout_ms / 1000.0):
            acked = sum(1 for rid in self.replicas 
                       if self.replication_acks.get(rid, 0) > 0)
            
            if acked >= required_acks:
                logger.info(f"Operation {operation_id} has majority acks")
                return True, "Write replicated to majority", operation_id
            
            time.sleep(0.01)
        
        logger.warning(f"Operation {operation_id} majority ack timeout")
        return False, "Majority replication timeout", operation_id

    def handle_replica_failure(self, replica_id: str) -> None:
        """
        Handle a replica failure/disconnection.
        
        Args:
            replica_id: ID of failed replica
        """
        if replica_id in self.replicas:
            self.replicas.remove(replica_id)
            logger.warning(f"Leader {self.node_id} handling failure of {replica_id}")

    def get_leader_state(self) -> Dict[str, Any]:
        """Get leader-specific state information."""
        base_state = self.get_state()
        base_state.update({
            "replicas": self.replicas,
            "num_replicas": len(self.replicas),
            "pending_writes": len(self.pending_writes),
            "replication_acks": dict(self.replication_acks)
        })
        return base_state