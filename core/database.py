"""
The Third Eye OSINT: Unified Database Models
Database schema for all OSINT capabilities
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlalchemy import create_engine, Column, String, Integer, DateTime, Text, JSON, ForeignKey, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from core.config import config

# Create database engine
engine = create_engine(
    f"sqlite:///{config.database.db_path}",
    echo=config.database.echo,
    pool_size=config.database.pool_size,
    max_overflow=config.database.max_overflow,
    connect_args={"check_same_thread": False}
)

Base = declarative_base()
Session = sessionmaker(bind=engine)


class Investigation(Base):
    """Investigation record - unified model from both projects"""
    __tablename__ = "investigations"
    
    id = Column(String(36), primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Investigation details
    seed_value = Column(String(500), nullable=False, index=True)  # The target being investigated
    input_type = Column(String(50), nullable=False, index=True)  # username, email, phone, domain, ip, etc.
    status = Column(String(50), default="pending")  # pending, running, completed, failed
    
    # Metadata
    name = Column(String(255))
    description = Column(Text)
    tags = Column(JSON, default=list)
    
    # Results & Data
    results = Column(JSON, default=dict)  # All discovered entities and relationships
    confidence_scores = Column(JSON, default=dict)  # Confidence for each result
    
    # Performance metrics
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    duration_seconds = Column(Integer)
    
    # Module/Source tracking
    modules_executed = Column(JSON, default=list)  # Which modules/sources found data
    
    # Relations
    case_id = Column(String(36), ForeignKey("cases.id"))
    case = relationship("Case", back_populates="investigations")
    findings = relationship("Finding", back_populates="investigation", cascade="all, delete-orphan")
    entities = relationship("Entity", back_populates="investigation", cascade="all, delete-orphan")


class Finding(Base):
    """Investigation finding/result"""
    __tablename__ = "findings"
    
    id = Column(String(36), primary_key=True)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Finding details
    finding_type = Column(String(100), nullable=False)  # breach, darkweb, username, email, etc.
    source = Column(String(100), nullable=False)  # Which module found this (maigret, holehe, etc.)
    
    # Data
    title = Column(String(255))
    description = Column(Text)
    data = Column(JSON)  # Raw finding data
    
    # Quality metrics
    confidence = Column(Float, default=0.5)  # 0-1 confidence score
    severity = Column(String(50), default="info")  # info, low, medium, high, critical
    verified = Column(Boolean, default=False)
    
    # Relations
    investigation = relationship("Investigation", back_populates="findings")
    entities = relationship("Entity", secondary="finding_entity", back_populates="findings")


class Entity(Base):
    """Discovered entity (email, username, phone, etc.) - unified from both projects"""
    __tablename__ = "entities"
    
    id = Column(String(36), primary_key=True)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Entity classification
    entity_type = Column(String(50), nullable=False, index=True)  # email, username, phone, domain, ip, hash, etc.
    value = Column(String(500), nullable=False, index=True)  # The actual value
    
    # Additional properties
    properties = Column(JSON, default=dict)  # Type-specific properties
    
    # Metadata
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    seen_count = Column(Integer, default=1)
    
    # Relations
    investigation = relationship("Investigation", back_populates="entities")
    findings = relationship("Finding", secondary="finding_entity", back_populates="entities")
    relationships = relationship("EntityRelationship", 
                                 foreign_keys="EntityRelationship.source_entity_id",
                                 back_populates="source_entity")


class EntityRelationship(Base):
    """Relationship between entities - for graph construction"""
    __tablename__ = "entity_relationships"
    
    id = Column(String(36), primary_key=True)
    source_entity_id = Column(String(36), ForeignKey("entities.id"), nullable=False)
    target_entity_id = Column(String(36), ForeignKey("entities.id"), nullable=False)
    
    # Relationship type
    relationship_type = Column(String(100), nullable=False)  # related_to, owns, located_at, etc.
    confidence = Column(Float, default=0.5)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    source_module = Column(String(100))  # Which module discovered this relationship
    
    source_entity = relationship("Entity", foreign_keys=[source_entity_id], back_populates="relationships")


class Case(Base):
    """Case/Investigation grouping"""
    __tablename__ = "cases"
    
    id = Column(String(36), primary_key=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Case details
    name = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(String(50), default="open")  # open, closed, archived
    
    # Organization
    tags = Column(JSON, default=list)
    priority = Column(String(50), default="medium")  # low, medium, high, critical
    
    # Timeline
    notes = Column(Text)
    
    # Relations
    investigations = relationship("Investigation", back_populates="case", cascade="all, delete-orphan")


class Breach(Base):
    """Breach data findings"""
    __tablename__ = "breaches"
    
    id = Column(String(36), primary_key=True)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Breach info
    breach_name = Column(String(255), nullable=False)
    breach_date = Column(DateTime)
    breach_source = Column(String(255))
    
    # Data found
    target_value = Column(String(500))  # email, username, etc.
    compromised_data = Column(JSON)  # Passwords, other exposed info
    
    # Classification
    severity = Column(String(50), default="high")
    verified = Column(Boolean, default=False)


class DarkwebHit(Base):
    """Dark web findings"""
    __tablename__ = "darkweb_hits"
    
    id = Column(String(36), primary_key=True)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Content
    url = Column(String(500), nullable=False)
    title = Column(String(255))
    content = Column(Text)
    
    # Context
    marketplace = Column(String(100))
    category = Column(String(100))
    last_seen = Column(DateTime)


class PublicHit(Base):
    """Public search results"""
    __tablename__ = "public_hits"
    
    id = Column(String(36), primary_key=True)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Result data
    title = Column(String(255), nullable=False)
    url = Column(String(500))
    snippet = Column(Text)
    
    # Scoring
    relevance_score = Column(Float, default=0.5)
    source = Column(String(100))  # Google, Bing, DuckDuckGo, etc.


class Profile(Base):
    """User profile with embeddings"""
    __tablename__ = "profiles"
    
    id = Column(String(36), primary_key=True)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Profile identification
    primary_identifier = Column(String(255), nullable=False)  # Main username/email
    aliases = Column(JSON, default=list)  # Other identifiers for same person
    
    # Analysis
    profile_data = Column(JSON)  # Aggregated profile info
    embedding = Column(JSON)  # Semantic embedding vector
    
    # Clustering
    cluster_id = Column(String(36), index=True)  # Groups similar profiles
    similarity_score = Column(Float)  # To other profiles


class Report(Base):
    """Generated report"""
    __tablename__ = "reports"
    
    id = Column(String(36), primary_key=True)
    investigation_id = Column(String(36), ForeignKey("investigations.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Report details
    name = Column(String(255), nullable=False)
    format = Column(String(50))  # json, html, pdf, csv
    
    # File reference
    file_path = Column(String(500))
    file_size = Column(Integer)
    
    # Content
    content = Column(Text)
    summary = Column(Text)


class CacheEntry(Base):
    """Cache for API responses"""
    __tablename__ = "cache"
    
    id = Column(String(36), primary_key=True)
    cache_key = Column(String(500), unique=True, nullable=False, index=True)
    
    # Cache content
    data = Column(JSON, nullable=False)
    
    # Expiry
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    
    # Metadata
    module_name = Column(String(100))
    hit_count = Column(Integer, default=0)


class Module(Base):
    """Module/plugin metadata"""
    __tablename__ = "modules"
    
    id = Column(String(36), primary_key=True)
    name = Column(String(255), unique=True, nullable=False)
    
    # Module details
    version = Column(String(50))
    description = Column(Text)
    author = Column(String(255))
    
    # Status
    enabled = Column(Boolean, default=True)
    is_plugin = Column(Boolean, default=False)  # True for plugins, False for built-in modules
    
    # Configuration
    config = Column(JSON, default=dict)
    
    # Stats
    execution_count = Column(Integer, default=0)
    last_execution = Column(DateTime)
    average_duration_ms = Column(Float, default=0.0)


class AuditLog(Base):
    """Audit trail for compliance"""
    __tablename__ = "audit_logs"
    
    id = Column(String(36), primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Action details
    action = Column(String(100), nullable=False)
    entity_type = Column(String(100))
    entity_id = Column(String(36))
    
    # User info (for multi-user scenarios)
    user = Column(String(255))
    ip_address = Column(String(50))
    
    # Details
    details = Column(JSON, default=dict)


# Association table for Finding-Entity many-to-many
from sqlalchemy import Table
finding_entity = Table(
    'finding_entity',
    Base.metadata,
    Column('finding_id', String(36), ForeignKey('findings.id')),
    Column('entity_id', String(36), ForeignKey('entities.id'))
)


def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(engine)
    print("✓ Database initialized successfully")


def drop_db():
    """Drop all tables (WARNING: destructive)"""
    Base.metadata.drop_all(engine)
    print("✓ Database dropped")


def get_session():
    """Get a new database session"""
    return Session()


__all__ = [
    "engine", "Base", "Session", "get_session", "init_db", "drop_db",
    "Investigation", "Finding", "Entity", "EntityRelationship", "Case",
    "Breach", "DarkwebHit", "PublicHit", "Profile", "Report", "CacheEntry",
    "Module", "AuditLog"
]
