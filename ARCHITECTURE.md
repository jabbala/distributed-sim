# CAP Theorem Simulator - Architecture & Design Guide

## System Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Distributed System Simulator                 │
│                    (DistributedSystemSimulator)                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                   Network Layer                          │  │
│  │  • Message Queue  • Latency Simulation                  │  │
│  │  • Partitions     • Message Delivery                    │  │
│  └────────┬─────────────┬──────────────────────┬──────────┘   │
│           │             │                      │               │
│  ┌────────▼────┐  ┌─────▼──────┐  ┌──────────▼──┐             │
│  │    Leader   │  │  Replica-1 │  │  Replica-N │             │
│  │  (Write)    │  │  (Read)    │  │  (Read)    │             │
│  ├─────────────┤  ├────────────┤  ├────────────┤             │
│  │ Data Store  │  │ Data Store │  │ Data Store │             │
│  │ Replication │  │ Replication│  │ Replication│             │
│  │ Log (DLog)  │  │ Log (DLog) │  │ Log (DLog) │             │
│  │ Ver. Vector │  │ Ver. Vector│  │ Ver. Vector│             │
│  └────────────┘  └────────────┘  └────────────┘             │
│           ▲              ▲              ▲                     │
│           │ Replicate   │              │                     │
│           └──────────────┴──────────────┘                     │
│                                                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    Clients                               │  │
│  │  • Client-1  • Client-2  • Client-N                     │  │
│  │    [Read/Write]                                          │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagrams

### Write Operation Flow (All Modes)

```
Client             Leader              Network             Replicas
  │                 │                    │                   │
  │─── Write(k,v)──→│                    │                   │
  │                 │                    │                   │
  │                 │──[AcceptWrite]────→│                   │
  │                 │                    │                   │
  │                 │                ┌───▼────┬──────┐       │
  │                 │                │ Queue  │ ...  │       │
  │                 │                └───┬────┴──────┘       │
  │                 │                    │                   │
  │                 │                    │─────[Deliver]────→├─ Replica-1
  │                 │                    │─────[Deliver]────→├─ Replica-2
  │                 │                    │─────[Deliver]────→└─ Replica-N
  │                 │◄─────────────────[ACK]────────────────┘
  │                 │                    │
  │◄──[Response]────│                    │
  │                 │                    │
```

### Read Operation Flow (AP Mode - Read from Replica)

```
Client             Leader              Network             Replica
  │                 │                    │                   │
  │─── Read(k)─────→│                    │                   │
  │                 │                    │                   │
  │          [Route to Replica anyway]   │                   │
  │─────────────────────────────────────────────[Read]──────→│
  │                                      │                   │
  │                                      │◄────[Return v]───┤
  │◄─────────────────────────────────────[Response]─────────┤
  │                 │                    │                   │
```

---

## CAP Mode Decision Trees

### Write Request Decision Tree

```
                    Write Request
                         │
                         ▼
                 Is Leader Available?
                    /            \
                  No             Yes
                  │               │
            Return Error     Check Current Mode
                │               /    |    \
                │         AP   CP   CA
                │         │    │    │
                │         │    │    │
                ▼         ▼    ▼    ▼
            [Default] Accept & Wait for  Wait for
                      Replicate Majority All Replicas
                      Async     Acks     Acks
                      │         │        │
                      Return    Return   Return
                      Immediately (200ms) (if all ok)
                          │         │        │
                          ▼         ▼        ▼
                    [Replication Happens In Background/Sync]
```

### Read Request Decision Tree

```
                    Read Request
                         │
                         ▼
                 Is Node Available?
                    /            \
                  No            Yes
                  │              │
            Return Null    Which Node?
                │          /    |    \
                │      Leader  Replica  (Config)
                │        │       │
                │        │       │
                ▼        ▼       ▼
            [Error] [Always   [Stale OK?]
                     Fresh]    /      \
                              AP Mode  Not AP
                              │        │
                              ▼        ▼
                            Return   Return if
                            Value    Fresh Enough
```

---

## CAP Mode Behavior Matrix

```
┌──────────────┬─────────────┬──────────────┬──────────────┐
│ Aspect       │ AP Mode     │ CP Mode      │ CA Mode      │
├──────────────┼─────────────┼──────────────┼──────────────┤
│ Write Accept │ Always      │ Majority ACK │ All ACK      │
│ Latency      │ Low (no ACK)│ Medium (wait)│ High (wait)  │
│ Reads        │ Stale OK    │ Always Fresh │ Always Fresh │
│ Partition    │ No Impact   │ Limited      │ Full Outage  │
│ Use Case     │ Social      │ Banking      │ RDBMS        │
└──────────────┴─────────────┴──────────────┴──────────────┘
```

---

## Message Type Flow

```
Message Types and Routing:

┌─────────────────┐
│   Message Type  │
└────────┬────────┘
         │
         ├──[WRITE]────────────────→ Leader.receive_write_request()
         │
         ├──[READ]─────────────────→ Leader/Replica.receive_read_request()
         │
         ├──[REPLICATE]────────────→ Replica.receive_replication()
         │
         ├──[ACK]──────────────────→ Leader.mark_replica_acked()
         │
         ├──[HEARTBEAT]────────────→ Replica.detect_leader_failure()
         │
         ├──[PARTITION_DETECTED]───→ Network.create_partition()
         │
         └──[PARTITION_HEALED]─────→ Network.heal_partition()
```

---

## Replication Process Detail

### Synchronous Replication (CA Mode)

```
Timeline:
T0:  Client sends write
T1:  Leader accepts write locally + creates log entry
T2:  Leader sends REPLICATE message to all replicas
T3:  Network delivers message (latency: configurable ms)
T4:  Replica-1 applies, sends ACK
T5:  Replica-2 applies, sends ACK
T6:  Network delivers ACKs
T7:  Leader receives all ACKs
T8:  Leader responds "Success" to client

Total Time = write_local + network_delay*2 + replicate_apply*n
```

### Asynchronous Replication (AP Mode)

```
Timeline:
T0:  Client sends write
T1:  Leader accepts write locally + creates log entry
T2:  Leader responds "Accepted" to client
     (Replication happens in background)
T3:  Background: Send REPLICATE to replicas
T4:  Network delivers (latency: configurable)
T5:  Replicas apply, eventual consistency reached

Total Time = write_local only
Background replication may take seconds/minutes
```

### Quorum Replication (CP Mode)

```
Timeline:
T0:  Client sends write (n=3 replicas, need 2 ACKs)
T1:  Leader accepts locally
T2:  Leader sends REPLICATE to Replica-1, Replica-2
T3:  Network delivers to 1 of them
T4a: Replica-1 gets message, applies, sends ACK
T4b: Replica-2 may be partitioned (no message)
T5:  Leader gets 1 ACK, needs 1 more
T6:  Network delivers to Replica-2
T7:  Replica-2 applies, sends ACK
T8:  Leader receives 2nd ACK (quorum reached!)
T9:  Leader responds "Success"

Total Time = varies (may timeout if quorum unreachable)
```

---

## Version Vector Mechanics

```
Example Scenario: 3 nodes, tracking causality

Initial State:
Node:    Leader    Replica-1  Replica-2
Vector:  [1:0]     [1:0]      [1:0]

After Leader writes key1=value1:
Node:    Leader    Replica-1  Replica-2
Vector:  [1:1]     [1:1]      [1:1]     (all sync)

After Partition + Leader writes key2=value2:
Node:    Leader    Replica-1  Replica-2
Vector:  [1:2]     [1:1]      [1:1]     (diverged!)

Key Insight:
- Vector [1:2] > [1:1] = Leader ahead
- Can detect: Leader made progress, replicas are stale
- Can detect: Causality relationships between operations
```

---

## Network Partition Behavior

### Before Partition
```
   Leader ←→ Network ←→ Replica-1
                    ←→ Replica-2

All nodes communicate freely
All writes replicate successfully
```

### During Partition
```
   Leader       Network       Replica-1
   (Partition!) =========     Replica-2
   Can reach: None            Can reach: Each other
   
   APMode:  Leader still accepts writes (divergence)
   CPMode:  Leader loses quorum, blocks (unavailable)
   CAMode:  Full outage
```

### After Partition Heals
```
   Leader ←→ Network ←→ Replica-1
                    ←→ Replica-2
   
   AP:  Replicas catch up (eventually consistent)
   CP:  Writes resume when quorum reachable
   CA:  System resumes normal operation
```

---

## Consistency Models Explained

```
                Consistency
                    │
         ┌──────────┼──────────┐
         │          │          │
      Strong     Eventual    Weak
      Consistency Consistency Consistency
         │          │          │
         │    ┌─────┴─────┐    │
         │    │           │    │
      CA,CP   AP Mode    Weak  No
      Mode   (Eventua)   Guar. Guar.
         
    What it      All    Eventually   After   None
    means:    consistent within SLA  delay


Example Timeline:
Write to Leader at T=0:

                Absolute   Version   Partial
                Time       C1    C2      RYW
                │          │     │       │
                │          ▼     │       │
        0ms:    └────W────[L]    │       ▼─[L]
                           │     │
                          │     │
        10ms:            │     │    ┌──[R1]
                         │     │    │
                         │     │    │
        50ms:           │     ▼──[R]──▼──[R2]
                         │          │
                         │          │
        100ms:          │          ▼─[All]
                        │
        ∞:             ▼─[All Consistent]

CP/CA: Writes block until [All] consistent
AP:    Writes return at T=0 (before [R1])
WC:    Writes return immediately, no guarantees
```

---

## Failure Scenarios

### Scenario 1: Replica Crash During Replication

```
Timeline with 3 nodes:

T0:  Write request arrives
T1:  Leader writes locally ✓
T2:  Replica-1 crashes ✗
T3:  Replica-2 applies ✓
T4:
     AP Mode:  Return success to client (Replica-1 will catch up later)
     CP Mode:  Have 2/3, quorum = 2. Return success! ✓
     CA Mode:  Need 3/3. Timeout! Return failure ✗

T5:  Replica-1 recovers
T6:  Gets log from leader, catches up
T7:  All nodes synchronized again
```

### Scenario 2: Leader Crashes During Write

```
Timeline:

T0:  Client sends write
T1:  Leader receives, internally writes
T2:  Leader starts replication
T3:  Leader crashes ✗ before replicas apply
T4:
     AP Mode:  Client got "queued", data lost (lose 1 write)
     CP Mode:  Client got failure, no ack, safe
     CA Mode:  Depends on when crash occurred

T5:  New leader election (not shown in this simple simulator)
T6:  System recovers
```

### Scenario 3: Network Partition (Replica Side)

```
Timeline with Leader on one side, Replicas on other:

T0:  Network partitions
T1:  Leader receives write, accepts it locally
T2:  Leader tries to replicate, messages queue
T3:  Network blocked, replicas don't get updates
T4:
     AP Mode:  Client got success, data will catch up
     CP Mode:  Wait for quorum, timeout (unavailable)
     CA Mode:  Full outage
     
T5:  Network heals
T6:  Messages delivered, replication happens
T7:  Convergence (AP mode) or resumption (CP/CA mode)
```

---

## Class Relationships

```
                    Node (abstract)
                    /            \
                   /              \
              Leader            Replica
               (writes)           (reads)
                 │                  │
                 │    use          │
                 │    Network───────┤
                 │                  │
                 │    gets          │
                 └────Client────────┘
                    (interface)

                    Network
                    /     \
                Message  NetworkConfig
                  │
          ┌───────┼───────┐
          │       │       │
       WRITE   REPLICATE  ACK
       (etc)   MessageType
```

---

## State Transition Diagram (Per Node)

```
┌─────────────────────────────────────────────┐
│        Node Lifecycle State Machine          │
└─────────────────────────────────────────────┘

         HEALTHY
            │ (start)
            ▼
     [Accepting operations]
        /          \
    Read           Write
    │              │
    │         [Network msg]
    │              │
    ▼              ▼
  [Return]    [Process in background]
  (success)        │
                   ▼
             [PARTITIONED]
            ◄─────┴──────►
        (partition     (partition
         created)      healed)
           │              ▲
           │              │
           ▼              │
    [Blocked by           │
     partition]           │
           │              │
           └──────────────┘

  [UNHEALTHY] ←──── (set_available(False))
       │
       ▼
  [Cannot respond]
       │
       └────→ (set_available(True)) → [HEALTHY]
```

---

## Performance Profile

```
                    Time Complexity
                    /              \
            Best Case          Worst Case
            
Write:        leader_process     leader_process
              + ack_wait         + ack_wait
              = O(1)             + retries
                                 = O(log n)

Read:         data_lookup        data_lookup
              = O(1)             = O(1)
              
Replication:  broadcast_all      broadcast_all
              = O(n)             = O(n)
              
Network:      queue_ops          queue_scan
              = O(1)             = O(m) messages

Node State:   vector_clock_update
              = O(k) where k=nodes
```

---

## Extension Points

```
To extend this simulator:

1. Add Consensus Algorithm
   └─ Extend Node class
      └─ Override receive_write_request()

2. Add Message Type
   └─ MessageType enum
      └─ Update Network._deliver_message()

3. Add CAP Mode
   └─ CAP_Mode enum
      └─ Update Leader replication logic

4. Add Failure Mode
   └─ NodeStatus enum
      └─ Check status before operations

5. Add Metrics
   └─ New method collect_metrics()
      └─ Update print_system_state()

6. Add Persistence
   └─ Override write() in Node
      └─ Add file/db operations
```

---

This comprehensive visual guide should help you understand every aspect of the distributed systems simulator architecture!
