"""
Constants and enumerations for the CAP Theorem simulator.

Defines roles, consistency modes, and CAP trade-off configurations.
"""
from enum import Enum, auto


class Role(Enum):
    """Node roles in the distributed system."""
    LEADER = 'leader'
    REPLICA = 'replica'


class ConsistencyMode(Enum):
    """Consistency levels for the distributed system."""
    STRONG = auto()      # Immediate consistency across all replicas
    EVENTUAL = auto()    # Eventually consistent (replicas sync over time)
    WEAK = auto()        # Weakly consistent (minimal guarantees)


class AvailabilityMode(Enum):
    """Availability configurations."""
    HIGHLY_AVAILABLE = auto()   # Always respond, may return stale data
    LIMITED = auto()            # May reject requests during failures
    UNAVAILABLE = auto()        # Service offline


class PartitionTolerance(Enum):
    """Partition tolerance behavior."""
    TOLERANT = auto()   # System works despite network partitions
    INTOLERANT = auto() # System fails on partitions


class CAP_Mode(Enum):
    """CAP Theorem trade-off modes."""
    AP = auto()  # Availability + Partition Tolerance (eventual consistency)
    CA = auto()  # Consistency + Availability (no partition handling)
    CP = auto()  # Consistency + Partition Tolerance (limited availability)


class MessageType(Enum):
    """Types of messages in the distributed system."""
    WRITE = auto()
    READ = auto()
    HEARTBEAT = auto()
    REPLICATE = auto()
    ACK = auto()
    NACK = auto()
    LEADER_ELECTION = auto()
    PARTITION_DETECTED = auto()
    PARTITION_HEALED = auto()


class NodeStatus(Enum):
    """Status of a node."""
    HEALTHY = auto()
    UNHEALTHY = auto()
    PARTITIONED = auto()
    DEAD = auto()