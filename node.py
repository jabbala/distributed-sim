"""
Node abstraction for the distributed system simulator.

Represents nodes (leaders and replicas) in the CAP theorem simulator.
"""
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import auto
import logging
import time
from datetime import datetime

from constants import Role, NodeStatus, MessageType, CAP_Mode

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class LogEntry:
    """Represents a single entry in the distributed log."""
    key: str
    value: Any
    timestamp: float
    operation_id: str
    is_replicated: bool = False


@dataclass
class Message:
    """Represents a message between nodes."""
    message_type: MessageType
    sender_id: str
    receiver_id: str
    timestamp: float
    data: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not isinstance(self.timestamp, (int, float)):
            raise ValueError("Timestamp must be numeric")


class Node:
    """
    Base node class representing a member of the distributed system.
    
    Handles state management, replication, and consensus operations.
    """

    def __init__(
        self,
        node_id: str,
        role: Role = Role.REPLICA,
        cap_mode: CAP_Mode = CAP_Mode.AP,
        replication_delay_ms: int = 100
    ):
        """
        Initialize a node.
        
        Args:
            node_id: Unique identifier for the node
            role: Role of the node (LEADER or REPLICA)
            cap_mode: CAP theorem trade-off mode
            replication_delay_ms: Delay in milliseconds for replication
        """
        self.node_id: str = node_id
        self.role: Role = role
        self.cap_mode: CAP_Mode = cap_mode
        self.status: NodeStatus = NodeStatus.HEALTHY
        
        # Data storage
        self.data_store: Dict[str, Any] = {}
        self.log: List[LogEntry] = []
        
        # Replication state
        self.replicas: List[str] = []
        self.replication_delay_ms: int = replication_delay_ms
        self.pending_replications: Dict[str, Message] = {}
        
        # Consensus metadata
        self.version_vector: Dict[str, int] = {node_id: 0}
        self.last_heartbeat: float = time.time()
        self.is_available: bool = True
        
        # Leader state
        self.is_leader: bool = (role == Role.LEADER)
        self.leader_id: Optional[str] = node_id if self.is_leader else None
        
        logger.info(f"Node {node_id} initialized as {role.value} in {cap_mode.name} mode")

    def write(self, key: str, value: Any, operation_id: str) -> Tuple[bool, str]:
        """
        Write a key-value pair to the store.
        
        Args:
            key: Key to write
            value: Value to write
            operation_id: Unique operation identifier
            
        Returns:
            (success, message)
        """
        if not self.is_available:
            return False, "Node is unavailable"
        
        try:
            # Create log entry
            entry = LogEntry(
                key=key,
                value=value,
                timestamp=time.time(),
                operation_id=operation_id
            )
            self.log.append(entry)
            
            # Immediate write to store
            self.data_store[key] = value
            
            # Update version vector
            self.version_vector[self.node_id] += 1
            
            logger.info(f"Node {self.node_id} wrote {key}={value}")
            return True, f"Write successful"
            
        except Exception as e:
            logger.error(f"Write failed on node {self.node_id}: {str(e)}")
            return False, str(e)

    def read(self, key: str) -> Tuple[bool, Any]:
        """
        Read a value from the store.
        
        Args:
            key: Key to read
            
        Returns:
            (success, value)
        """
        if not self.is_available:
            return False, None
        
        try:
            value = self.data_store.get(key)
            if value is None:
                return False, None
            
            logger.info(f"Node {self.node_id} read {key}={value}")
            return True, value
            
        except Exception as e:
            logger.error(f"Read failed on node {self.node_id}: {str(e)}")
            return False, None

    def replicate_to_peer(self, key: str, value: Any, operation_id: str) -> bool:
        """
        Replicate data to replicas.
        
        Args:
            key: Key to replicate
            value: Value to replicate
            operation_id: Operation identifier
            
        Returns:
            True if replication message created
        """
        if not self.replicas:
            return True
        
        message = Message(
            message_type=MessageType.REPLICATE,
            sender_id=self.node_id,
            receiver_id="broadcast",
            timestamp=time.time(),
            data={"key": key, "value": value, "operation_id": operation_id}
        )
        
        self.pending_replications[operation_id] = message
        logger.info(f"Node {self.node_id} created replication message for {key}")
        return True

    def receive_replication(self, message: Message) -> bool:
        """
        Receive and apply replication from leader.
        
        Args:
            message: Replication message
            
        Returns:
            True if applied successfully
        """
        try:
            key = message.data.get("key")
            value = message.data.get("value")
            operation_id = message.data.get("operation_id")
            
            # Apply to local store
            self.data_store[key] = value
            
            # Update version vector
            if message.sender_id not in self.version_vector:
                self.version_vector[message.sender_id] = 0
            self.version_vector[message.sender_id] += 1
            
            # Log the replication
            entry = LogEntry(
                key=key,
                value=value,
                timestamp=message.timestamp,
                operation_id=operation_id,
                is_replicated=True
            )
            self.log.append(entry)
            
            logger.info(f"Node {self.node_id} replicated {key}={value}")
            return True
            
        except Exception as e:
            logger.error(f"Replication failed on node {self.node_id}: {str(e)}")
            return False

    def get_consistency_level(self) -> str:
        """Get the consistency level based on CAP mode."""
        consistency_map = {
            CAP_Mode.AP: "Eventual Consistency",
            CAP_Mode.CA: "Strong Consistency",
            CAP_Mode.CP: "Strong Consistency with Limited Availability"
        }
        return consistency_map.get(self.cap_mode, "Unknown")

    def set_available(self, available: bool) -> None:
        """Set node availability status."""
        self.is_available = available
        self.status = NodeStatus.HEALTHY if available else NodeStatus.UNHEALTHY
        logger.info(f"Node {self.node_id} set to {'available' if available else 'unavailable'}")

    def get_state(self) -> Dict[str, Any]:
        """Return the complete state of the node."""
        return {
            "node_id": self.node_id,
            "role": self.role.value,
            "status": self.status.name,
            "cap_mode": self.cap_mode.name,
            "is_available": self.is_available,
            "is_leader": self.is_leader,
            "data_store_size": len(self.data_store),
            "log_size": len(self.log),
            "version_vector": self.version_vector,
            "pending_replications": len(self.pending_replications)
        }

