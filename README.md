# CAP Theorem Distributed System Simulator

A comprehensive, production-quality implementation of a distributed system simulator demonstrating the CAP (Consistency, Availability, Partition Tolerance) theorem with multiple trade-off scenarios.

## Overview

This simulator implements a leader-replica distributed system with support for three CAP theorem modes:
- **AP Mode**: Availability + Partition Tolerance (Eventual Consistency)
- **CP Mode**: Consistency + Partition Tolerance (Limited Availability)
- **CA Mode**: Consistency + Availability (No Partition Tolerance)

## Architecture

### Components

#### 1. **constants.py**
Defines all enumerations and constant values:
- `Role`: Node roles (LEADER, REPLICA)
- `ConsistencyMode`: Consistency levels (STRONG, EVENTUAL, WEAK)
- `AvailabilityMode`: Availability configurations
- `CAP_Mode`: CAP trade-off modes (AP, CP, CA)
- `MessageType`: Message types in the system
- `NodeStatus`: Node health status

#### 2. **node.py**
Base node abstraction with core functionality:
```python
class Node:
    # Core operations
    write(key, value, operation_id)      # Write data
    read(key)                             # Read data
    replicate_to_peer()                   # Initiate replication
    receive_replication()                 # Apply replicated data
    get_consistency_level()               # Query consistency guarantees
```

**Key Features:**
- Thread-safe data store operations
- Version vectors for tracking state
- Distributed logging
- Replication status tracking

#### 3. **leader.py**
Leader node implementation with write coordination:
```python
class Leader(Node):
    receive_write_request(key, value)     # Accept writes
    receive_read_request(key)             # Serve reads
    replicate_write()                     # Broadcast to replicas
    mark_replica_acked()                  # Track replication ACKs
```

**Replication Strategies by CAP Mode:**
- **AP**: Return success immediately, replicate asynchronously
- **CA**: Wait for all replicas to acknowledge
- **CP**: Wait for majority quorum

#### 4. **replica.py**
Replica node implementation with read capability:
```python
class Replica(Node):
    receive_read_request(key)             # Serve reads
    receive_replication(message)          # Apply replication
    detect_leader_failure()               # Monitor leader health
```

**Features:**
- Replication lag tracking
- Read-your-writes consistency checking
- Leader failure detection
- Automatic state synchronization

#### 5. **network.py**
Network communication layer:
```python
class Network:
    send_message(message)                 # Send message with latency
    broadcast_message(message)            # Broadcast to all nodes
    process_messages()                    # Deliver ready messages
    create_partition()                    # Simulate network partition
    heal_partition()                      # Restore connectivity
```

**Network Simulation Features:**
- Configurable message latency
- Message drop simulation
- Network partition support
- Message queue with timed delivery

#### 6. **client.py**
Client interface for system interaction:
```python
class Client:
    write(key, value)                     # Perform write
    read(key)                             # Perform read
    batch_write(operations)               # Multiple writes
    batch_read(keys)                      # Multiple reads
```

#### 7. **simulator.py**
Main simulation engine with scenario demonstrations:
```python
class DistributedSystemSimulator:
    simulate_write_and_read()             # Basic scenario
    simulate_partition_scenario()         # Partition handling
    simulate_failure_scenario()           # Node failure
    run_comprehensive_demo()              # Full demonstration
```

## Usage

### Basic Setup

```python
from simulator import DistributedSystemSimulator
from constants import CAP_Mode
from network import NetworkConfig

# Create simulator in AP mode
network_cfg = NetworkConfig(
    latency_ms=20,
    drop_rate=0.0,
    partition_probability=0.0
)

simulator = DistributedSystemSimulator(
    num_replicas=2,
    cap_mode=CAP_Mode.AP,
    network_config=network_cfg
)
```

### Write and Read Operations

```python
# Add a client
client = simulator.add_client("client-1")

# Write data
success, message = simulator.client_write("client-1", "user:1:name", "Alice")

# Read data
success, value = simulator.client_read("client-1", "user:1:name")
```

### Network Partitions

```python
# Create partition between leader and replica-1
simulator.create_network_partition("leader-1", "replica-1")

# Perform operations during partition
simulator.client_write("client-1", "status", "partitioned")

# Heal partition
simulator.heal_network_partition("leader-1", "replica-1")
```

### Run Complete Demo

```python
simulator.run_comprehensive_demo()
simulator.print_system_state()
```

## CAP Theorem Trade-offs

### AP Mode (Availability + Partition Tolerance)
**Consistency**: Eventual

**Use Cases:** Social media, caching, real-time analytics

**Behavior:**
- Writes always succeed (high availability)
- Replicas eventually converge (eventual consistency)
- Handles network partitions gracefully
- Client may read stale data

**Example:**
```python
simulator_ap = DistributedSystemSimulator(
    num_replicas=2,
    cap_mode=CAP_Mode.AP
)
# Write returns immediately
success, msg = simulator_ap.client_write("c1", "key", "value")  # Returns True
# Replication happens asynchronously
```

### CP Mode (Consistency + Partition Tolerance)
**Consistency**: Strong

**Use Cases:** Banking, financial systems, inventory management

**Behavior:**
- Requires majority quorum for writes
- Strong consistency maintained
- Limited availability during partitions
- Never serves stale data on reads

**Example:**
```python
simulator_cp = DistributedSystemSimulator(
    num_replicas=2,
    cap_mode=CAP_Mode.CP
)
# Write waits for majority acknowledgment
success, msg = simulator_cp.client_write("c1", "key", "value")  # Waits for acks
# Partition may cause timeout
```

### CA Mode (Consistency + Availability)
**Consistency**: Strong

**Use Cases:** Traditional databases, local systems, LAN applications

**Behavior:**
- Requires all replicas to acknowledge
- Strong consistency
- Cannot tolerate network partitions
- Network failure = system unavailable

**Example:**
```python
simulator_ca = DistributedSystemSimulator(
    num_replicas=2,
    cap_mode=CAP_Mode.CA
)
# Write waits for all replicas
success, msg = simulator_ca.client_write("c1", "key", "value")
# Network partition causes unavailability
```

## Configuration (config.yaml)

```yaml
network:
  latency_ms: 20              # Message latency
  drop_rate: 0.0              # Message drop percentage
  partition_probability: 0.05 # Partition likelihood
  partition_duration_ms: 5000 # Partition duration

nodes:
  replicas:
    count: 2                  # Number of replicas
    replication_delay_ms: 100 # Replication delay

replication:
  mode: async                 # async or sync
  ack_timeout_ms: 5000        # Acknowledgment timeout
  enable_retry: true          # Retry failed replications
```

## Performance Characteristics

### Message Complexity
- **Write**: O(n) where n = number of replicas
- **Read**: O(1)
- **Replication**: O(1) per node

### Consistency Latency
- **AP Mode**: 100-200ms (eventual)
- **CP Mode**: Wait time = max(replica_delay, ack_timeout)
- **CA Mode**: Wait time = max(all replica_delays)

### Availability During Partitions
- **AP Mode**: 100% available
- **CP Mode**: Available if quorum reachable
- **CA Mode**: 0% available (full outage)

## Test Scenarios

### Scenario 1: Normal Operation
```python
# Write, process messages, read
simulator.client_write("c1", "data", "value")
simulator._process_all_messages()
success, value = simulator.client_read("c1", "data")
```

### Scenario 2: Network Partition
```python
# Write before partition
simulator.client_write("c1", "key1", "value1")

# Partition occurs
simulator.create_network_partition("leader-1", "replica-1")

# Write during partition
simulator.client_write("c1", "key2", "value2")

# Partition heals
simulator.heal_network_partition("leader-1", "replica-1")
```

### Scenario 3: Replica Failure
```python
# Fail replica
simulator.replicas[0].set_available(False)

# Attempt writes
simulator.client_write("c1", "key", "value")

# Recover replica
simulator.replicas[0].set_available(True)
simulator._process_all_messages()
```

### Scenario 4: Cascading Failures
```python
# Fail multiple replicas
for replica in simulator.replicas[:1]:
    replica.set_available(False)

# CAP mode determines behavior
# AP: Still available
# CP: Depends on quorum
# CA: Completely unavailable
```

## Advanced Features

### Version Vectors
Track causality relationships between operations:
```python
node.version_vector[node_id] += 1
```

### Message Routing
Automatic message delivery based on type:
```python
if message.message_type == MessageType.REPLICATE:
    receiver.receive_replication(message)
elif message.message_type == MessageType.ACK:
    sender.mark_replica_acked()
```

### Metrics Collection
```python
stats = simulator.leader.get_leader_state()
replica_stats = simulator.replicas[0].get_replica_state()
network_stats = simulator.network.get_network_stats()
client_stats = simulator.clients["c1"].get_stats()
```

## Best Practices Implemented

✅ **Type Hints**: Full type annotations for IDE support and correctness
✅ **Error Handling**: Try-catch blocks with appropriate logging
✅ **Logging**: Comprehensive logging at all levels
✅ **Documentation**: Docstrings for all classes and methods
✅ **Thread Safety**: Lock-based synchronization in network layer
✅ **Configuration**: YAML-based configuration management
✅ **Separation of Concerns**: Clear module responsibilities
✅ **Extensibility**: Easy to add new message types and behaviors
✅ **Testing**: Comprehensive scenario demonstrations

## Installation & Run

### Requirements
- Python 3.8+
- PyYAML (optional, for config parsing)
- dataclasses (built-in for Python 3.7+)

### Run Simulator
```bash
python simulator.py
```

### Run Specific Scenario
```python
from simulator import DistributedSystemSimulator
from constants import CAP_Mode

simulator = DistributedSystemSimulator(
    num_replicas=3,
    cap_mode=CAP_Mode.AP
)
simulator.simulate_partition_scenario()
simulator.print_system_state()
```

## Output Example

```
============================================================
Demo: Write 'value' to key 'user:data' in AP mode
============================================================

✓ Write Result: Write accepted (will be replicated)
✓ Read from Leader: value ✓ SYNCED
✓ Read from replica-1: value ✓ SYNCED
✓ Read from replica-2: value ✓ SYNCED

============================================================
SYSTEM STATE
============================================================

CAP Mode: AP
Consistency: Eventual Consistency

[Leader]
  role: leader
  status: HEALTHY
  is_available: True
  data_store_size: 1
  log_size: 1
```

## Common Issues & Solutions

### Q: Write timeout in CP mode?
**A:** The system waits for majority acks. Check if replicas are available.

### Q: Stale reads in AP mode?
**A:** This is expected - replicas may not have latest data yet. Use leader for fresh reads.

### Q: Partition not affecting system?
**A:** Ensure replicas are on different sides of partition and network messages are being processed.

## Extension Ideas

1. **Consensus Algorithms**: Add Raft or Paxos
2. **Quorum Reads**: Implement read quorum with timestamps
3. **Vector Clocks**: Full vector clock implementation
4. **Conflict Resolution**: Last-write-wins, vector clock comparison
5. **Snapshotting**: State snapshots for recovery
6. **Monitoring**: Prometheus metrics export
7. **Async Replication**: Message batching and pipelining
8. **Read Zones**: Consistent read replicas

## References

- Brewer, E.A. (2000). "Towards Robust Distributed Systems"
- Gilbert, S., Lynch, N. (2002). "Brewer's CAP Theorem"
- Tanenbaum & Steen: "Distributed Systems: Principles and Paradigms"

## License

Created for educational and demonstration purposes
