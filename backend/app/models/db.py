from datetime import datetime, timezone
from typing import Optional
from sqlalchemy import String, Float, Integer, Boolean, DateTime, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import enum
import uuid


def utcnow():
    return datetime.now(timezone.utc)


def new_uuid():
    return str(uuid.uuid4())


class Base(DeclarativeBase):
    pass


class NodeType(str, enum.Enum):
    LEO_SATELLITE = "leo_satellite"
    GROUND_STATION = "ground_station"
    EDGE_GATEWAY = "edge_gateway"
    CLOUD_NODE = "cloud_node"


class NodeStatus(str, enum.Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    DEGRADED = "degraded"
    FAILED = "failed"
    MAINTENANCE = "maintenance"


class WorkloadStatus(str, enum.Enum):
    QUEUED = "queued"
    SCHEDULED = "scheduled"
    DEPLOYING = "deploying"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"
    SUSPENDED = "suspended"


class SchedulingPolicy(str, enum.Enum):
    ROUND_ROBIN = "round_robin"
    LEAST_LOADED = "least_loaded"
    RESOURCE_AWARE = "resource_aware"
    LATENCY_AWARE = "latency_aware"
    NETWORK_AWARE = "network_aware"
    DEADLINE_AWARE = "deadline_aware"
    SEMANTIC_AWARE = "semantic_aware"


class SimulationStatus(str, enum.Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    OPERATOR = "operator"
    OBSERVER = "observer"


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(128), unique=True)
    hashed_password: Mapped[str] = mapped_column(String)
    role: Mapped[UserRole] = mapped_column(SAEnum(UserRole), default=UserRole.OBSERVER)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Operator(Base):
    __tablename__ = "operators"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(128), unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    nodes: Mapped[list["Node"]] = relationship("Node", back_populates="operator")


class Node(Base):
    __tablename__ = "nodes"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(128), unique=True)
    node_type: Mapped[NodeType] = mapped_column(SAEnum(NodeType))
    operator_id: Mapped[Optional[str]] = mapped_column(ForeignKey("operators.id"), nullable=True)
    operator: Mapped[Optional[Operator]] = relationship("Operator", back_populates="nodes")

    # Resources
    cpu_capacity: Mapped[float] = mapped_column(Float, default=4.0)   # cores
    cpu_available: Mapped[float] = mapped_column(Float, default=4.0)
    memory_capacity: Mapped[float] = mapped_column(Float, default=8192.0)  # MB
    memory_available: Mapped[float] = mapped_column(Float, default=8192.0)
    storage_capacity: Mapped[float] = mapped_column(Float, default=51200.0)  # MB
    storage_available: Mapped[float] = mapped_column(Float, default=51200.0)
    power_budget: Mapped[float] = mapped_column(Float, default=100.0)  # watts
    battery_level: Mapped[float] = mapped_column(Float, default=100.0)  # percent

    # State
    status: Mapped[NodeStatus] = mapped_column(SAEnum(NodeStatus), default=NodeStatus.OFFLINE)
    health_score: Mapped[float] = mapped_column(Float, default=1.0)
    temperature: Mapped[float] = mapped_column(Float, default=20.0)  # celsius

    # Orbital / geographic
    latitude: Mapped[float] = mapped_column(Float, default=0.0)
    longitude: Mapped[float] = mapped_column(Float, default=0.0)
    altitude_km: Mapped[float] = mapped_column(Float, default=0.0)
    orbital_phase: Mapped[float] = mapped_column(Float, default=0.0)  # 0-360 degrees

    last_heartbeat: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    workloads: Mapped[list["WorkloadDeployment"]] = relationship("WorkloadDeployment", back_populates="node")


class NetworkLink(Base):
    __tablename__ = "network_links"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    source_node_id: Mapped[str] = mapped_column(ForeignKey("nodes.id"))
    target_node_id: Mapped[str] = mapped_column(ForeignKey("nodes.id"))
    latency_ms: Mapped[float] = mapped_column(Float, default=50.0)
    bandwidth_mbps: Mapped[float] = mapped_column(Float, default=100.0)
    jitter_ms: Mapped[float] = mapped_column(Float, default=2.0)
    packet_loss: Mapped[float] = mapped_column(Float, default=0.0)  # 0-1
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class Workload(Base):
    __tablename__ = "workloads"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(128))
    workload_type: Mapped[str] = mapped_column(String(64))
    cpu_required: Mapped[float] = mapped_column(Float, default=0.5)
    memory_required: Mapped[float] = mapped_column(Float, default=256.0)
    storage_required: Mapped[float] = mapped_column(Float, default=512.0)
    priority: Mapped[int] = mapped_column(Integer, default=5)
    deadline_seconds: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    expected_duration_seconds: Mapped[float] = mapped_column(Float, default=30.0)
    retry_limit: Mapped[int] = mapped_column(Integer, default=3)
    semantic_importance: Mapped[float] = mapped_column(Float, default=0.5)  # 0-1
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    deployments: Mapped[list["WorkloadDeployment"]] = relationship("WorkloadDeployment", back_populates="workload")


class WorkloadDeployment(Base):
    __tablename__ = "workload_deployments"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    workload_id: Mapped[str] = mapped_column(ForeignKey("workloads.id"))
    node_id: Mapped[Optional[str]] = mapped_column(ForeignKey("nodes.id"), nullable=True)
    status: Mapped[WorkloadStatus] = mapped_column(SAEnum(WorkloadStatus), default=WorkloadStatus.QUEUED)
    scheduling_policy: Mapped[SchedulingPolicy] = mapped_column(SAEnum(SchedulingPolicy), default=SchedulingPolicy.RESOURCE_AWARE)
    scheduling_rationale: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    queued_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    execution_duration_seconds: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    workload: Mapped[Workload] = relationship("Workload", back_populates="deployments")
    node: Mapped[Optional[Node]] = relationship("Node", back_populates="workloads")


class InferenceResult(Base):
    __tablename__ = "inference_results"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    node_id: Mapped[str] = mapped_column(ForeignKey("nodes.id"))
    model_version: Mapped[str] = mapped_column(String(64))
    input_features: Mapped[str] = mapped_column(Text)  # JSON
    predicted_class: Mapped[str] = mapped_column(String(64))
    confidence: Mapped[float] = mapped_column(Float)
    inference_latency_ms: Mapped[float] = mapped_column(Float)
    semantic_importance: Mapped[float] = mapped_column(Float, default=0.5)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class SimulationState(Base):
    __tablename__ = "simulation_state"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    status: Mapped[SimulationStatus] = mapped_column(SAEnum(SimulationStatus), default=SimulationStatus.IDLE)
    tick: Mapped[int] = mapped_column(Integer, default=0)
    sim_time_seconds: Mapped[float] = mapped_column(Float, default=0.0)
    speed_multiplier: Mapped[float] = mapped_column(Float, default=1.0)
    scenario: Mapped[str] = mapped_column(String(128), default="SCENARIO_A")
    random_seed: Mapped[int] = mapped_column(Integer, default=42)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class AuditEvent(Base):
    __tablename__ = "audit_events"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    event_type: Mapped[str] = mapped_column(String(64), index=True)
    actor: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    resource_type: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    resource_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    detail: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Experiment(Base):
    __tablename__ = "experiments"
    id: Mapped[str] = mapped_column(String, primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(128))
    scenario: Mapped[str] = mapped_column(String(128))
    scheduling_policy: Mapped[SchedulingPolicy] = mapped_column(SAEnum(SchedulingPolicy))
    random_seed: Mapped[int] = mapped_column(Integer, default=42)
    config_json: Mapped[str] = mapped_column(Text, default="{}")
    results_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
