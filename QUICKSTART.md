# CAP Theorem Simulator - Quick Start Guide

## Installation

### Prerequisites
```bash
# Python 3.8 or higher
python --version

# Install dependencies
pip install -r requirements.txt
```

## Quick Start (5 minutes)

### 1. Run the Complete Simulator

```bash
python simulator.py
```

This runs comprehensive demonstrations of all three CAP modes with scenarios including:
- Basic write and read operations
- Network partitions
- Node failures

### 2. Run Test Suite

```bash
python test_scenarios.py
```

Executes 7 comprehensive test cases covering:
- AP mode basic operations
- AP mode with network partitions
- CP mode quorum replication
- CP mode partition unavailability
- CA mode strong consistency
- Node failure and recovery
- Performance metrics

### 3. Interactive Usage

Create a simple script to interact with the simulator:

```python
from simulator import DistributedSystemSimulator
from constants import CAP_Mode
from network import NetworkConfig

# Create simulator in AP mode
config = NetworkConfig(latency_ms=20, drop_rate=0.0)
simulator = DistributedSystemSimulator(
    num_replicas=2,
    cap_mode=CAP_Mode.AP,
    network_config=config
)

# Add client
client = simulator.add_client("my-client")

# Write data
success, msg = simulator.client_write("my-client", "user:1:name", "Alice")
print(f"Write: {msg}")

# Wait for replication
simulator._process_all_messages(iterations=20)

# Read data
success, value = simulator.client_read("my-client", "user:1:name")
print(f"Read: {value}")

# Display state
simulator.print_system_state()
```

## Common Commands

### Simulate Different CAP Modes

```python
# AP Mode - High Availability
ap_sim = DistributedSystemSimulator(
    num_replicas=2, 
    cap_mode=CAP_Mode.AP
)

# CP Mode - Consistency
cp_sim = DistributedSystemSimulator(
    num_replicas=2, 
    cap_mode=CAP_Mode.CP
)

# CA Mode - No Partition Tolerance
ca_sim = DistributedSystemSimulator(
    num_replicas=2, 
    cap_mode=CAP_Mode.CA
)
```

### Network Simulation

```python
# Create partition
simulator.create_network_partition("leader-1", "replica-1")

# Heal partition
simulator.heal_network_partition("leader-1", "replica-1")

# Simulate message loss
config = NetworkConfig(drop_rate=0.2)  # 20% drop rate

# Simulate high latency
config = NetworkConfig(latency_ms=500)  # 500ms latency
```

### Node Failure Simulation

```python
# Fail a replica
simulator.replicas[0].set_available(False)

# Recover replica
simulator.replicas[0].set_available(True)

# Monitor status
status = simulator.replicas[0].status.name
```

### Client Operations

```python
# Single write
success, msg, op_id = client.write("key", "value")

# Single read
success, value = client.read("key")

# Batch writes
success_count, fail_count = client.batch_write([
    ("key1", "value1"),
    ("key2", "value2"),
])

# Batch reads
results, success_count = client.batch_read(["key1", "key2"])
```

### Monitoring & Metrics

```python
# Node state
leader_state = simulator.leader.get_leader_state()
replica_state = simulator.replicas[0].get_replica_state()

# Network state
network_stats = simulator.network.get_network_stats()

# Client stats
client_stats = simulator.clients["my-client"].get_stats()

# Display all
simulator.print_system_state()
```

## Understanding the Output

### Write Operation Output
```
✓ Write successful (will be replicated)
  - Message was accepted by leader
  - Will be replicated asynchronously in AP mode
```

### Network Partition Output
```
⚠️  Creating partition between leader-1 and replica-1
  - Messages cannot flow between these nodes
  - System will behave differently based on CAP mode
```

### Node Status
```
Leader: HEALTHY        → Available and responding
Replica: PARTITIONED   → Isolated from network
Node: UNHEALTHY        → Failed/unavailable
```

### Consistency Levels
```
Strong Consistency     → All nodes identical (CA, CP modes)
Eventual Consistency   → Will converge over time (AP mode)
Weak Consistency       → No guarantees
```

## Troubleshooting

### Issue: Writes timeout in CP mode
**Solution**: Ensure you have enough replicas for quorum (n=2 needs 2 acks, n=3 needs 2 acks)

### Issue: Data not replicating
**Solution**: Call `simulator._process_all_messages()` after writes

### Issue: Partition doesn't affect behavior
**Solution**: Create partition AFTER initial replication, then process messages

### Issue: Reading stale data in AP mode
**Solution**: This is expected! AP mode prioritizes availability over consistency

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                   Simulator                         │
├─────────────────────────────────────────────────────┤
│ • DistributedSystemSimulator                       │
│ • Manages nodes, clients, network                  │
│ • Orchestrates scenarios                           │
└──────────────┬──────────────────────┬──────────────┘
               │                      │
        ┌──────▼──────────────────────▼──────────┐
        │           Network Layer                │
        ├──────────────────────────────────────┤
        │ • Message delivery with latency      │
        │ • Partition simulation               │
        │ • Message routing                    │
        └───┬─────────────────────┬────────┬───┘
            │                     │        │
        ┌───▼──────┐      ┌──────▼──┐  ┌──▼─────┐
        │  Leader   │      │Replica-1│  │Replica-2
        └───┬──────┘      └──────┬──┘  └──┬─────┘
            │                    │        │
        ┌───▼────────────────────▼────────▼──────┐
        │          Data Storage Layer             │
        ├────────────────────────────────────────┤
        │ • Local data store (dict)              │
        │ • Distributed log (vector clock)       │
        │ • Replication tracking                 │
        └────────────────────────────────────────┘
```

## CAP Trade-offs at a Glance

| Aspect | AP Mode | CP Mode | CA Mode |
|--------|---------|---------|---------|
| Reads | Sometimes stale | Always current | Always current |
| Writes | Always succeed | May fail | May fail |
| Partition | No impact | Limited availability | Full outage |
| Latency | Low | Higher | Higher |
| Use case | Social media | Banking | Local networks |

## Next Steps

1. **Explore scenarios**: Run test_scenarios.py to see all test cases
2. **Modify parameters**: Change network config to see impact
3. **Add complexity**: Increase replica count, add message loss
4. **Study code**: Review each module to understand implementation
5. **Extend**: Add consensus algorithms (Raft, Paxos)

## File Structure

```
cap_theorem/
├── constants.py           # Enumerations and constants
├── node.py               # Base node class
├── leader.py             # Leader node implementation
├── replica.py            # Replica node implementation
├── network.py            # Network communication layer
├── client.py             # Client interface
├── simulator.py          # Main simulator
├── test_scenarios.py     # Comprehensive test suite
├── config.yaml           # Configuration
├── requirements.txt      # Python dependencies
├── README.md             # Full documentation
└── QUICKSTART.md         # This file
```

## Further Reading

### CAP Theorem Fundamentals
- Brewer, E. (2000): "Towards Robust Distributed Systems"
- Gilbert, & Lynch (2002): "Brewer's CAP Theorem"

### Distributed Systems Concepts
- Lamport, L. (1978): "Time, Clocks, and the Ordering of Events"
- Tanenbaum, & Steen: "Distributed Systems: Principles and Paradigms"

### Implementation References
- Redis (AP mode implementation)
- HBase (CP mode implementation)
- PostgreSQL (CA mode implementation)

## Support & Questions

For issues or questions:
1. Check the main README.md for detailed documentation
2. Review test_scenarios.py for usage examples
3. Examine specific module code for implementation details
4. Run with logging enabled for detailed diagnostics

Happy simulating! 🚀
