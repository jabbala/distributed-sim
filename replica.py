"""
Replica node implementation for the distributed system.

Handles read operations and replication from the leader.
"""
from typing import Tuple, Any, Optional, Dict
import logging
import time

from node import Node, Message
from constants import Role, MessageType, CAP_Mode

logger = logging.getLogger(__name__)


class Replica(Node):
    """
    Replica node that receives replicated data from the leader.
    
    Extends the base Node class with replica-specific functionality.
    """

    def __init__(
        self,
        node_id: str,
        leader_id: str,
        cap_mode: CAP_Mode = CAP_Mode.AP,
        replication_delay_ms: int = 100
    ):
        """
        Initialize a replica node.
        
        Args:
            node_id: Unique identifier for the replica
            leader_id: ID of the leader node
            cap_mode: CAP theorem trade-off mode
            replication_delay_ms: Delay for replication
        """
        super().__init__(node_id, role=Role.REPLICA, cap_mode=cap_mode, 
                        replication_delay_ms=replication_delay_ms)
        
        self.leader_id: str = leader_id
        self.last_replication_time: float = time.time()
        self.replication_lag_ms: int = 0
        self.replicated_operations: Dict[str, float] = {}  # operation_id -> timestamp
        
        logger.info(f"Replica {node_id} initialized with leader {leader_id}")

    def receive_write_request(self, key: str, value: Any) -> Tuple[bool, str]:
        """
        Receive a write request on a replica.
        
        Replicas cannot accept writes directly in the primary model.
        
        Args:
            key: Key to write
            value: Value to write
            
        Returns:
            (success, message)
        """
        return False, "Replicas cannot accept writes. Please contact the leader."

    def receive_read_request(self, key: str) -> Tuple[bool, Any]:
        """
        Receive and process a read request on the replica.
        
        Args:
            key: Key to read
            
        Returns:
            (success, value)
        """
        if not self.is_available:
            return False, None
        
        # In AP mode, return potentially stale data
        # In CP mode, might need to check leader
        success, value = self.read(key)
        
        if success:
            logger.info(f"Replica {self.node_id} served read of {key}")
        
        return success, value

    def receive_replication(self, message: Message) -> bool:
        """
        Receive replication message from leader.
        
        Args:
            message: Replication message from leader
            
        Returns:
            True if applied successfully
        """
        if message.sender_id != self.leader_id:
            logger.warning(f"Replication from non-leader {message.sender_id}")
            return False
        
        try:
            key = message.data.get("key")
            value = message.data.get("value")
            operation_id = message.data.get("operation_id")
            
            # Simulate replication delay
            if self.replication_delay_ms > 0:
                time.sleep(self.replication_delay_ms / 1000.0)
            
            # Apply to local store
            self.data_store[key] = value
            
            # Update version vector
            if self.leader_id not in self.version_vector:
                self.version_vector[self.leader_id] = 0
            self.version_vector[self.leader_id] += 1
            
            # Track replicated operation
            self.replicated_operations[operation_id] = time.time()
            
            # Update replication lag
            lag = (time.time() - message.timestamp) * 1000  # Convert to ms
            self.replication_lag_ms = int(lag)
            self.last_replication_time = time.time()
            
            logger.info(f"Replica {self.node_id} replicated {key}={value} "
                       f"(lag: {self.replication_lag_ms}ms)")
            
            return True
        
        except Exception as e:
            logger.error(f"Replication failed on replica {self.node_id}: {str(e)}")
            return False

    def acknowledge_replication(self, operation_id: str) -> Message:
        """
        Create an acknowledgment message for a replication.
        
        Args:
            operation_id: Operation to acknowledge
            
        Returns:
            ACK message to send to leader
        """
        message = Message(
            message_type=MessageType.ACK,
            sender_id=self.node_id,
            receiver_id=self.leader_id,
            timestamp=time.time(),
            data={"operation_id": operation_id}
        )
        return message

    def get_replication_status(self) -> Dict[str, Any]:
        """Get replication status information."""
        return {
            "node_id": self.node_id,
            "leader_id": self.leader_id,
            "last_replication_time": self.last_replication_time,
            "replication_lag_ms": self.replication_lag_ms,
            "total_replications": len(self.replicated_operations),
            "data_store_size": len(self.data_store)
        }

    def detect_leader_failure(self, heartbeat_timeout_ms: int = 5000) -> bool:
        """
        Detect if the leader has failed.
        
        Args:
            heartbeat_timeout_ms: Timeout for heartbeat
            
        Returns:
            True if leader appears to be down
        """
        time_since_replication = (time.time() - self.last_replication_time) * 1000
        
        if time_since_replication > heartbeat_timeout_ms:
            logger.warning(f"Replica {self.node_id} detected leader failure")
            return True
        
        return False

    def get_replica_state(self) -> Dict[str, Any]:
        """Get replica-specific state information."""
        base_state = self.get_state()
        base_state.update({
            "leader_id": self.leader_id,
            "replication_lag_ms": self.replication_lag_ms,
            "total_replications": len(self.replicated_operations),
            "last_replication_time": self.last_replication_time,
            "is_in_sync": self.replication_lag_ms < self.replication_delay_ms * 2
        })
        return base_state
