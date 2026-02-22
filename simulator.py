"""
Comprehensive CAP Theorem Distributed System Simulator.

Demonstrates different CAP trade-off scenarios (AP, CA, CP) with
network partitions, replication, and consensus.
"""
import logging
import time
from typing import Dict, List, Tuple
import json

from constants import CAP_Mode, MessageType, NodeStatus
from leader import Leader
from replica import Replica
from client import Client
from network import Network, NetworkConfig

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DistributedSystemSimulator:
    """
    Simulates a distributed system with CAP theorem trade-offs.
    
    Allows demonstration of different consistency, availability, and
    partition tolerance configurations.
    """

    def __init__(
        self,
        num_replicas: int = 2,
        cap_mode: CAP_Mode = CAP_Mode.AP,
        network_config: NetworkConfig = None
    ):
        """
        Initialize the simulator.
        
        Args:
            num_replicas: Number of replica nodes
            cap_mode: CAP theorem mode (AP, CA, or CP)
            network_config: Network configuration
        """
        self.num_replicas: int = num_replicas
        self.cap_mode: CAP_Mode = cap_mode
        self.network: Network = Network(network_config or NetworkConfig())
        
        # Initialize nodes
        self.leader: Leader = Leader("leader-1", cap_mode=cap_mode)
        self.replicas: List[Replica] = [
            Replica(f"replica-{i}", "leader-1", cap_mode=cap_mode)
            for i in range(1, num_replicas + 1)
        ]
        
        # Register all nodes with network
        self.network.register_node(self.leader)
        for replica in self.replicas:
            self.network.register_node(replica)
            self.leader.register_replica(replica.node_id)
        
        # Initialize clients
        self.clients: Dict[str, Client] = {}
        
        self.total_operations: int = 0
        self.successful_operations: int = 0
        
        logger.info(f"Simulator initialized in {cap_mode.name} mode with {num_replicas} replicas")

    def add_client(self, client_id: str, prefer_replicas: bool = False) -> Client:
        """
        Add a client to the system.
        
        Args:
            client_id: Unique client identifier
            prefer_replicas: Whether client prefers reading from replicas
            
        Returns:
            The created client
        """
        client = Client(
            client_id,
            self.leader,
            self.replicas,
            prefer_replicas=prefer_replicas
        )
        self.clients[client_id] = client
        return client

    def client_write(self, client_id: str, key: str, value: str) -> Tuple[bool, str]:
        """
        Simulate a client write operation.
        
        Args:
            client_id: ID of the client
            key: Key to write
            value: Value to write
            
        Returns:
            (success, message)
        """
        self.total_operations += 1
        
        if client_id not in self.clients:
            return False, "Client not found"
        
        client = self.clients[client_id]
        success, message, operation_id = client.write(key, value)
        
        if success:
            self.successful_operations += 1
            # Process replication messages
            self._process_replication(operation_id)
        
        return success, message

    def client_read(self, client_id: str, key: str) -> Tuple[bool, str]:
        """
        Simulate a client read operation.
        
        Args:
            client_id: ID of the client
            key: Key to read
            
        Returns:
            (success, value)
        """
        self.total_operations += 1
        
        if client_id not in self.clients:
            return False, None
        
        client = self.clients[client_id]
        success, value = client.read(key)
        
        if success:
            self.successful_operations += 1
        
        return success, value

    def simulate_write_and_read(self, key: str, value: str) -> None:
        """
        Simulate a complete write-then-read sequence.
        
        Demonstrates consistency guarantees based on CAP mode.
        
        Args:
            key: Key to operate on
            value: Value to write
        """
        print(f"\n{'='*60}")
        print(f"Demo: Write '{value}' to key '{key}' in {self.cap_mode.name} mode")
        print(f"{'='*60}")
        
        # Write
        client = self.add_client("demo-client", prefer_replicas=False)
        success, msg = self.client_write("demo-client", key, value)
        print(f"\n✓ Write Result: {msg}")
        
        # Process replication
        self._process_all_messages()
        
        # Read from leader
        time.sleep(0.1)
        success, read_value = self.client_read("demo-client", key)
        print(f"✓ Read from Leader: {read_value if success else 'FAILED'}")
        
        # Read from replicas
        for replica in self.replicas:
            replica_read = replica.data_store.get(key)
            sync_status = "✓ SYNCED" if replica_read == value else "✗ NOT SYNCED"
            print(f"✓ Read from {replica.node_id}: {replica_read} {sync_status}")

    def create_network_partition(self, node1_id: str, node2_id: str) -> None:
        """
        Create a network partition between two nodes.
        
        Args:
            node1_id: First node ID
            node2_id: Second node ID
        """
        print(f"\n⚠️  Creating partition between {node1_id} and {node2_id}")
        self.network.create_partition(node1_id, node2_id)

    def heal_network_partition(self, node1_id: str, node2_id: str) -> None:
        """
        Heal a network partition.
        
        Args:
            node1_id: First node ID
            node2_id: Second node ID
        """
        print(f"\n✓ Healing partition between {node1_id} and {node2_id}")
        self.network.heal_partition(node1_id, node2_id)

    def simulate_partition_scenario(self) -> None:
        """Demonstrate system behavior during network partition."""
        print(f"\n{'='*60}")
        print(f"Scenario: Network Partition in {self.cap_mode.name} mode")
        print(f"{'='*60}")
        
        client = self.add_client("partition-client", prefer_replicas=False)
        
        # Normal operation
        print("\n[Phase 1] Normal operation - writing data")
        self.client_write("partition-client", "status", "initial")
        self._process_all_messages()
        
        # Create partition
        self.create_network_partition("leader-1", "replica-1")
        
        # Try write during partition
        print("\n[Phase 2] During partition - attempting write")
        success, msg = self.client_write("partition-client", "status", "partitioned")
        print(f"Write result: {msg}")
        
        # Check which nodes have the data
        print("\n[Phase 3] Checking data consistency during partition:")
        leader_value = self.leader.data_store.get("status")
        print(f"  Leader: {leader_value}")
        for replica in self.replicas:
            value = replica.data_store.get("status")
            print(f"  {replica.node_id}: {value}")
        
        # Heal partition
        self.heal_network_partition("leader-1", "replica-1")
        self._process_all_messages()
        
        print("\n[Phase 4] After partition healing:")
        for replica in self.replicas:
            value = replica.data_store.get("status")
            print(f"  {replica.node_id}: {value}")

    def simulate_failure_scenario(self) -> None:
        """Demonstrate system behavior with node failure."""
        print(f"\n{'='*60}")
        print(f"Scenario: Node Failure in {self.cap_mode.name} mode")
        print(f"{'='*60}")
        
        client = self.add_client("failure-client", prefer_replicas=False)
        
        # Normal operation
        print("\n[Phase 1] Normal operation")
        self.client_write("failure-client", "data", "value1")
        self._process_all_messages()
        
        # Fail a replica
        replica = self.replicas[0]
        print(f"\n[Phase 2] Failing {replica.node_id}")
        replica.set_available(False)
        
        # Try writes during failure
        print("[Phase 3] Writing during replica failure")
        success, msg = self.client_write("failure-client", "data", "value2")
        print(f"Write result: {msg}")
        
        # Recover replica
        print(f"\n[Phase 4] Recovering {replica.node_id}")
        replica.set_available(True)
        self._process_all_messages()
        
        # Check sync
        print("[Phase 5] Checking replication after recovery")
        for replica in self.replicas:
            value = replica.data_store.get("data")
            print(f"  {replica.node_id}: {value}")

    def _process_replication(self, operation_id: str) -> None:
        """Process replication for a specific operation."""
        for replica in self.replicas:
            if operation_id in self.leader.pending_replications:
                replica.receive_replication(
                    self.leader.pending_replications[operation_id]
                )

    def _process_all_messages(self, iterations: int = 10) -> None:
        """Process all pending messages with simulation time."""
        for _ in range(iterations):
            self.network.process_messages()
            time.sleep(0.01)

    def print_system_state(self) -> None:
        """Print the complete state of the system."""
        print(f"\n{'='*60}")
        print("SYSTEM STATE")
        print(f"{'='*60}")
        
        print(f"\nCAP Mode: {self.cap_mode.name}")
        print(f"Consistency: {self.leader.get_consistency_level()}")
        
        print("\n[Leader]")
        leader_state = self.leader.get_leader_state()
        self._print_node_state(leader_state)
        
        print("\n[Replicas]")
        for replica in self.replicas:
            replica_state = replica.get_replica_state()
            self._print_node_state(replica_state)
        
        print("\n[Clients]")
        for client_id, client in self.clients.items():
            client.print_stats()
        
        print(f"\n[Overall Statistics]")
        success_rate = (
            self.successful_operations / self.total_operations * 100
            if self.total_operations > 0
            else 0
        )
        print(f"Total Operations: {self.total_operations}")
        print(f"Successful: {self.successful_operations}")
        print(f"Success Rate: {success_rate:.1f}%")
        
        print(f"\n[Network]")
        net_stats = self.network.get_network_stats()
        for key, value in net_stats.items():
            print(f"{key}: {value}")

    def _print_node_state(self, state: dict) -> None:
        """Print a node's state information."""
        for key, value in state.items():
            if key not in ['version_vector', 'replication_acks']:
                print(f"  {key}: {value}")

    def run_comprehensive_demo(self) -> None:
        """Run a comprehensive demonstration of all scenarios."""
        print(f"\n{'='*70}")
        print(f"CAP THEOREM DISTRIBUTED SYSTEM SIMULATOR - {self.cap_mode.name} Mode")
        print(f"{'='*70}")
        
        # Scenario 1: Basic write and read
        self.simulate_write_and_read("user:1:name", "Alice")
        
        # Scenario 2: Network partition
        time.sleep(1)
        self.simulate_partition_scenario()
        
        # Scenario 3: Node failure
        time.sleep(1)
        self.simulate_failure_scenario()
        
        # Final state
        self.print_system_state()


def main():
    """Run demonstrations of different CAP modes."""
    
    # Network configuration
    network_cfg = NetworkConfig(
        latency_ms=20,
        drop_rate=0.0,  # No message drops for clarity
        partition_probability=0.0
    )
    
    # Demo 1: AP Mode (Availability + Partition Tolerance)
    print("\n\n" + "="*70)
    print("DEMO 1: AP MODE (Availability + Partition Tolerance)")
    print("="*70)
    ap_simulator = DistributedSystemSimulator(
        num_replicas=2,
        cap_mode=CAP_Mode.AP,
        network_config=network_cfg
    )
    ap_simulator.run_comprehensive_demo()
    
    # Demo 2: CP Mode (Consistency + Partition Tolerance)
    print("\n\n" + "="*70)
    print("DEMO 2: CP MODE (Consistency + Partition Tolerance)")
    print("="*70)
    cp_simulator = DistributedSystemSimulator(
        num_replicas=2,
        cap_mode=CAP_Mode.CP,
        network_config=network_cfg
    )
    cp_simulator.run_comprehensive_demo()
    
    # Demo 3: CA Mode (Consistency + Availability)
    print("\n\n" + "="*70)
    print("DEMO 3: CA MODE (Consistency + Availability)")
    print("="*70)
    ca_simulator = DistributedSystemSimulator(
        num_replicas=2,
        cap_mode=CAP_Mode.CA,
        network_config=network_cfg
    )
    ca_simulator.run_comprehensive_demo()


if __name__ == "__main__":
    main()
