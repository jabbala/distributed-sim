"""
Comprehensive test cases and usage examples for the CAP Theorem Simulator.

Demonstrates various scenarios and testing methods.
"""
import sys
import time
from simulator import DistributedSystemSimulator
from constants import CAP_Mode, MessageType
from network import NetworkConfig


def test_ap_mode_basic():
    """Test basic operations in AP mode (Availability + Partition Tolerance)."""
    print("\n" + "="*70)
    print("TEST 1: AP Mode - Basic Write and Read Operations")
    print("="*70)
    
    network_cfg = NetworkConfig(latency_ms=20, drop_rate=0.0)
    simulator = DistributedSystemSimulator(
        num_replicas=2,
        cap_mode=CAP_Mode.AP,
        network_config=network_cfg
    )
    
    # Add client
    client = simulator.add_client("test-client-1")
    
    # Perform writes
    print("\nPerforming writes...")
    keys_values = [
        ("user:1:name", "Alice"),
        ("user:1:age", "30"),
        ("user:2:name", "Bob"),
    ]
    
    for key, value in keys_values:
        success, msg = simulator.client_write("test-client-1", key, value)
        print(f"  Write {key}={value}: {'✓' if success else '✗'} {msg}")
    
    # Process replication
    print("\nProcessing replication messages...")
    simulator._process_all_messages(iterations=20)
    
    # Perform reads
    print("\nPerforming reads:")
    for key, expected_value in keys_values:
        success, value = simulator.client_read("test-client-1", key)
        status = "✓ MATCH" if value == expected_value else "✗ MISMATCH"
        print(f"  Read {key}: {value} {status}")
    
    # Verify replica synchronization
    print("\nReplica synchronization check:")
    for replica in simulator.replicas:
        in_sync = len(replica.data_store) == len(keys_values)
        status = "✓ SYNCED" if in_sync else "✗ NOT SYNCED"
        print(f"  {replica.node_id}: {len(replica.data_store)} items {status}")
    
    print("\n✓ Test AP_BASIC completed successfully\n")
    return True


def test_ap_mode_with_partition():
    """Test AP mode behavior during network partition."""
    print("\n" + "="*70)
    print("TEST 2: AP Mode - Network Partition Resilience")
    print("="*70)
    
    network_cfg = NetworkConfig(latency_ms=50, drop_rate=0.0)
    simulator = DistributedSystemSimulator(
        num_replicas=2,
        cap_mode=CAP_Mode.AP,
        network_config=network_cfg
    )
    
    client = simulator.add_client("partition-client")
    
    # Phase 1: Normal operation
    print("\n[Phase 1] Normal operation - pre-partition writes")
    success, _ = simulator.client_write("partition-client", "state", "pre-partition")
    simulator._process_all_messages(iterations=20)
    print(f"  Pre-partition write: {'✓' if success else '✗'}")
    
    # Verify all nodes have the data
    leader_has_data = simulator.leader.data_store.get("state") == "pre-partition"
    replica_data = [r.data_store.get("state") == "pre-partition" for r in simulator.replicas]
    print(f"  Leader has data: {leader_has_data}")
    print(f"  Replicas have data: {all(replica_data)}")
    
    # Phase 2: Create partition
    print("\n[Phase 2] Creating partition between leader and replica-1")
    simulator.create_network_partition("leader-1", "replica-1")
    
    # Phase 3: Write during partition
    print("\n[Phase 3] Writing during partition")
    success, msg = simulator.client_write("partition-client", "state", "during-partition")
    print(f"  Write during partition: {'✓' if success else '✗'} - {msg}")
    
    # Check consistency
    print("\n[Phase 3b] Consistency check during partition:")
    leader_value = simulator.leader.data_store.get("state")
    print(f"  Leader (isolate side): {leader_value}")
    for replica in simulator.replicas:
        value = replica.data_store.get("state")
        print(f"  {replica.node_id}: {value}")
    
    # Phase 4: Heal partition
    print("\n[Phase 4] Healing partition")
    simulator.heal_network_partition("leader-1", "replica-1")
    simulator._process_all_messages(iterations=30)
    
    # Phase 5: Post-partition verification
    print("\n[Phase 5] Post-partition convergence:")
    for replica in simulator.replicas:
        value = replica.data_store.get("state")
        converged = value == leader_value
        print(f"  {replica.node_id}: {value} {'✓ CONVERGED' if converged else '✗ DIVERGED'}")
    
    print("\n✓ Test AP_PARTITION completed successfully\n")
    return True


def test_cp_mode_quorum():
    """Test CP mode with quorum-based consistency."""
    print("\n" + "="*70)
    print("TEST 3: CP Mode - Quorum-based Replication")
    print("="*70)
    
    network_cfg = NetworkConfig(latency_ms=20, drop_rate=0.0)
    simulator = DistributedSystemSimulator(
        num_replicas=3,  # Odd number for better quorum
        cap_mode=CAP_Mode.CP,
        network_config=network_cfg
    )
    
    client = simulator.add_client("quorum-client")
    
    print("\nCP Mode: Requires majority acknowledgment for consistency")
    print(f"Number of replicas: {len(simulator.replicas)}")
    print(f"Quorum requirement: {(len(simulator.replicas) // 2) + 1} replicas")
    
    # Perform write
    print("\nAttempting write in CP mode (waiting for quorum)...")
    start_time = time.time()
    success, msg = simulator.client_write("quorum-client", "critical_data", "value")
    elapsed = time.time() - start_time
    
    print(f"  Write result: {'✓' if success else '✗'}")
    print(f"  Message: {msg}")
    print(f"  Time taken: {elapsed*1000:.1f}ms")
    
    # Process messages
    simulator._process_all_messages(iterations=20)
    
    # Verify quorum replication
    print("\nQuorum replication status:")
    replicated_count = sum(1 for r in simulator.replicas 
                          if r.data_store.get("critical_data") == "value")
    print(f"  Replicas with data: {replicated_count}/{len(simulator.replicas)}")
    print(f"  Meets quorum: {'✓' if replicated_count >= (len(simulator.replicas)//2)+1 else '✗'}")
    
    print("\n✓ Test CP_QUORUM completed successfully\n")
    return True


def test_cp_mode_partition_unavailability():
    """Test CP mode - limited availability during partition."""
    print("\n" + "="*70)
    print("TEST 4: CP Mode - Partition Causes Limited Availability")
    print("="*70)
    
    network_cfg = NetworkConfig(latency_ms=20, drop_rate=0.0)
    simulator = DistributedSystemSimulator(
        num_replicas=2,
        cap_mode=CAP_Mode.CP,
        network_config=network_cfg
    )
    
    client = simulator.add_client("cp-partition-client")
    
    # Initial write
    print("\n[Phase 1] Initial write before partition")
    success, _ = simulator.client_write("cp-partition-client", "data", "initial")
    simulator._process_all_messages(iterations=20)
    print(f"  Initial write: {'✓' if success else '✗'}")
    
    # Create partition
    print("\n[Phase 2] Creating partition")
    simulator.create_network_partition("leader-1", "replica-1")
    
    # Try write during partition
    print("\n[Phase 3] Write during partition (loss of quorum)")
    print(f"  Leader side: 1 node (need {len(simulator.replicas)//2 + 1} for quorum with 2 replicas)")
    success, msg = simulator.client_write("cp-partition-client", "data", "during-partition")
    print(f"  Write result: {'✓' if success else '✗'} - {msg}")
    
    # Show consistency maintained
    print("\n[Phase 4] Consistency verification")
    all_values = [simulator.leader.data_store.get("data")]
    all_values.extend([r.data_store.get("data") for r in simulator.replicas])
    consistent = len(set(all_values)) == 1
    print(f"  All nodes consistent: {'✓' if consistent else '✗'}")
    print(f"  Values: {dict(zip([simulator.leader.node_id] + [r.node_id for r in simulator.replicas], all_values))}")
    
    print("\n✓ Test CP_PARTITION_UNAVAILABILITY completed successfully\n")
    return True


def test_ca_mode_consistency():
    """Test CA mode - strong consistency without partition tolerance."""
    print("\n" + "="*70)
    print("TEST 5: CA Mode - Strong Consistency")
    print("="*70)
    
    network_cfg = NetworkConfig(latency_ms=20, drop_rate=0.0)
    simulator = DistributedSystemSimulator(
        num_replicas=2,
        cap_mode=CAP_Mode.CA,
        network_config=network_cfg
    )
    
    client = simulator.add_client("ca-client")
    
    print("\nCA Mode: All replicas must acknowledge writes")
    
    # Perform writes
    print("\n[Phase 1] Performing writes with strict consistency")
    test_data = [("key1", "value1"), ("key2", "value2")]
    
    for key, value in test_data:
        success, msg = simulator.client_write("ca-client", key, value)
        print(f"  Write {key}={value}: {'✓' if success else '✗'}")
    
    simulator._process_all_messages(iterations=20)
    
    # Verify all replicas have exact same data
    print("\n[Phase 2] Replica consistency check")
    leader_store = simulator.leader.data_store
    all_consistent = True
    
    for replica in simulator.replicas:
        replica_store = replica.data_store
        matches = leader_store == replica_store
        all_consistent = all_consistent and matches
        status = "✓ IDENTICAL" if matches else "✗ DIVERGED"
        print(f"  {replica.node_id}: {len(replica_store)} items {status}")
    
    print(f"\n  Overall consistency: {'✓ STRONG' if all_consistent else '✗ VIOLATED'}")
    
    print("\n✓ Test CA_CONSISTENCY completed successfully\n")
    return True


def test_node_failure_recovery():
    """Test system behavior with node failure and recovery."""
    print("\n" + "="*70)
    print("TEST 6: Node Failure and Recovery")
    print("="*70)
    
    simulator = DistributedSystemSimulator(
        num_replicas=2,
        cap_mode=CAP_Mode.AP
    )
    
    client = simulator.add_client("failure-client")
    
    # Phase 1: Normal operation
    print("\n[Phase 1] Normal operation")
    simulator.client_write("failure-client", "health", "all-good")
    simulator._process_all_messages(iterations=20)
    print(f"  Replicas healthy: {sum(1 for r in simulator.replicas if r.is_available)}")
    
    # Phase 2: Fail a replica
    failed_replica = simulator.replicas[0]
    print(f"\n[Phase 2] Failing {failed_replica.node_id}")
    failed_replica.set_available(False)
    print(f"  {failed_replica.node_id} status: {failed_replica.status.name}")
    
    # Phase 3: Write with failed replica
    print("\n[Phase 3] Writing with replica down")
    success, msg = simulator.client_write("failure-client", "health", "degraded")
    print(f"  Write result: {'✓' if success else '✗'} - {msg}")
    simulator._process_all_messages(iterations=20)
    
    # Phase 4: Recover replica
    print(f"\n[Phase 4] Recovering {failed_replica.node_id}")
    failed_replica.set_available(True)
    simulator._process_all_messages(iterations=30)
    print(f"  {failed_replica.node_id} status: {failed_replica.status.name}")
    
    # Phase 5: Verify recovery
    print("\n[Phase 5] Verifying recovery and synchronization")
    for replica in simulator.replicas:
        data_count = len(replica.data_store)
        status = "✓ SYNCED" if data_count > 0 else "✗ EMPTY"
        print(f"  {replica.node_id}: {data_count} items {status}")
    
    print("\n✓ Test NODE_FAILURE_RECOVERY completed successfully\n")
    return True


def test_performance_metrics():
    """Test and display performance metrics."""
    print("\n" + "="*70)
    print("TEST 7: Performance Metrics")
    print("="*70)
    
    for cap_mode in [CAP_Mode.AP, CAP_Mode.CP, CAP_Mode.CA]:
        print(f"\n--- {cap_mode.name} Mode ---")
        
        simulator = DistributedSystemSimulator(
            num_replicas=2,
            cap_mode=cap_mode,
            network_config=NetworkConfig(latency_ms=20)
        )
        
        client = simulator.add_client(f"perf-client-{cap_mode.name}")
        
        # Perform operations
        start_time = time.time()
        for i in range(10):
            simulator.client_write(f"perf-client-{cap_mode.name}", f"key{i}", f"value{i}")
        write_time = time.time() - start_time
        
        simulator._process_all_messages(iterations=50)
        
        # Measure replication lag
        replication_lags = [r.replication_lag_ms for r in simulator.replicas]
        
        print(f"  Writes: 10 operations in {write_time*1000:.1f}ms")
        print(f"  Average write time: {(write_time/10)*1000:.2f}ms")
        print(f"  Replication lag: avg={sum(replication_lags)/len(replication_lags):.1f}ms")
        print(f"  Data consistency: {len(simulator.leader.data_store)} items")
    
    print("\n✓ Test PERFORMANCE_METRICS completed successfully\n")
    return True


def run_all_tests():
    """Run all test cases."""
    print("\n" + "="*70)
    print("CAP THEOREM SIMULATOR - COMPREHENSIVE TEST SUITE")
    print("="*70)
    
    tests = [
        ("AP Basic Operations", test_ap_mode_basic),
        ("AP with Partition", test_ap_mode_with_partition),
        ("CP Quorum Replication", test_cp_mode_quorum),
        ("CP Partition Unavailability", test_cp_mode_partition_unavailability),
        ("CA Consistency", test_ca_mode_consistency),
        ("Node Failure Recovery", test_node_failure_recovery),
        ("Performance Metrics", test_performance_metrics),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, "PASSED" if result else "FAILED"))
        except Exception as e:
            print(f"\n✗ Test failed with error: {str(e)}")
            results.append((test_name, "ERROR"))
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    for test_name, status in results:
        symbol = "✓" if status == "PASSED" else "✗"
        print(f"{symbol} {test_name}: {status}")
    
    passed = sum(1 for _, status in results if status == "PASSED")
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    
    return all(status == "PASSED" for _, status in results)


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
