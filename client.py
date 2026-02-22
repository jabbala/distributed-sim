"""
Client implementation for interacting with the distributed system.

Provides a simple interface for reads and writes to the system.
"""
from typing import Tuple, Any, Optional, List
import logging
import uuid
import time

from constants import CAP_Mode

logger = logging.getLogger(__name__)


class Client:
    """
    Client that communicates with the distributed system.
    
    Handles read and write operations with configurable consistency preferences.
    """

    def __init__(
        self,
        client_id: str,
        leader_node,
        replica_nodes: List = None,
        prefer_replicas: bool = False
    ):
        """
        Initialize a client.
        
        Args:
            client_id: Unique identifier for the client
            leader_node: Reference to the leader node
            replica_nodes: List of replica nodes
            prefer_replicas: If True, prefer reading from replicas
        """
        self.client_id: str = client_id
        self.leader_node = leader_node
        self.replica_nodes: List = replica_nodes or []
        self.prefer_replicas: bool = prefer_replicas
        
        self.request_count: int = 0
        self.successful_requests: int = 0
        self.failed_requests: int = 0
        
        logger.info(f"Client {client_id} initialized")

    def write(self, key: str, value: Any) -> Tuple[bool, str, str]:
        """
        Write a key-value pair through the leader.
        
        Args:
            key: Key to write
            value: Value to write
            
        Returns:
            (success, message, operation_id)
        """
        self.request_count += 1
        
        try:
            if not self.leader_node.is_available:
                self.failed_requests += 1
                return False, "Leader unavailable", ""
            
            success, message, operation_id = self.leader_node.receive_write_request(key, value)
            
            if success:
                self.successful_requests += 1
                logger.info(f"Client {self.client_id} write {key}={value} successful")
            else:
                self.failed_requests += 1
                logger.warning(f"Client {self.client_id} write failed: {message}")
            
            return success, message, operation_id
        
        except Exception as e:
            self.failed_requests += 1
            logger.error(f"Write error: {str(e)}")
            return False, str(e), ""

    def read(self, key: str) -> Tuple[bool, Any]:
        """
        Read a value from the system.
        
        Uses leader for strong consistency, or replicas for eventual consistency.
        
        Args:
            key: Key to read
            
        Returns:
            (success, value)
        """
        self.request_count += 1
        
        try:
            # Determine where to read from
            read_source = self._get_read_source()
            
            if not read_source.is_available:
                self.failed_requests += 1
                return False, None
            
            success, value = read_source.receive_read_request(key)
            
            if success:
                self.successful_requests += 1
                logger.info(f"Client {self.client_id} read {key}={value}")
            else:
                self.failed_requests += 1
            
            return success, value
        
        except Exception as e:
            self.failed_requests += 1
            logger.error(f"Read error: {str(e)}")
            return False, None

    def batch_write(self, operations: List[Tuple[str, Any]]) -> Tuple[int, int]:
        """
        Perform multiple writes.
        
        Args:
            operations: List of (key, value) tuples
            
        Returns:
            (successful_count, failed_count)
        """
        successful = 0
        failed = 0
        
        for key, value in operations:
            success, _, _ = self.write(key, value)
            if success:
                successful += 1
            else:
                failed += 1
            
            # Small delay between writes
            time.sleep(0.01)
        
        logger.info(f"Batch write: {successful} successful, {failed} failed")
        return successful, failed

    def batch_read(self, keys: List[str]) -> Tuple[Dict[str, Any], int]:
        """
        Perform multiple reads.
        
        Args:
            keys: List of keys to read
            
        Returns:
            (results_dict, successful_count)
        """
        results = {}
        successful = 0
        
        for key in keys:
            success, value = self.read(key)
            if success:
                results[key] = value
                successful += 1
        
        logger.info(f"Batch read: {successful}/{len(keys)} successful")
        return results, successful

    def _get_read_source(self):
        """
        Determine which node to read from.
        
        Returns:
            Node to read from
        """
        # In AP mode with prefer_replicas, read from replicas
        # Otherwise read from leader for consistency
        
        if self.prefer_replicas and self.replica_nodes:
            # Find first available replica
            for replica in self.replica_nodes:
                if replica.is_available:
                    return replica
        
        return self.leader_node

    def get_stats(self) -> dict:
        """Get client statistics."""
        success_rate = (
            self.successful_requests / self.request_count * 100
            if self.request_count > 0
            else 0
        )
        
        return {
            "client_id": self.client_id,
            "total_requests": self.request_count,
            "successful_requests": self.successful_requests,
            "failed_requests": self.failed_requests,
            "success_rate": f"{success_rate:.1f}%"
        }

    def print_stats(self) -> None:
        """Print client statistics."""
        stats = self.get_stats()
        print(f"\n=== Client Stats: {stats['client_id']} ===")
        print(f"Total Requests: {stats['total_requests']}")
        print(f"Successful: {stats['successful_requests']}")
        print(f"Failed: {stats['failed_requests']}")
        print(f"Success Rate: {stats['success_rate']}")
