import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Text, JSON, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.session import Base

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    clerk_id = Column(String(255), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False)
    plan = Column(String(50), default="free", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    creators = relationship("Creator", back_populates="user", cascade="all, delete-orphan")


class Creator(Base):
    __tablename__ = "creators"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    platform = Column(String(50), nullable=False)  # linkedin, twitter, newsletter, handle
    handle = Column(String(255), nullable=False)
    profile_url = Column(Text, nullable=True)
    status = Column(String(50), default="pending", nullable=False)  # pending, processing, completed, failed
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    user = relationship("User", back_populates="creators")
    posts = relationship("Post", back_populates="creator", cascade="all, delete-orphan")
    ingestion_jobs = relationship("IngestionJob", back_populates="creator", cascade="all, delete-orphan")
    analyses = relationship("CreatorAnalysis", back_populates="creator", cascade="all, delete-orphan")
    hooks = relationship("Hook", back_populates="creator", cascade="all, delete-orphan")
    frameworks = relationship("Framework", back_populates="creator", cascade="all, delete-orphan")


class Post(Base):
    __tablename__ = "posts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creator_id = Column(UUID(as_uuid=True), ForeignKey("creators.id", ondelete="CASCADE"), nullable=False)
    platform_post_id = Column(String(255), nullable=True)
    content_text = Column(Text, nullable=True)
    format_type = Column(String(50), nullable=False)  # text, image, video, carousel, thread, article, newsletter
    posted_at = Column(DateTime(timezone=True), nullable=False)
    likes = Column(Integer, default=0, nullable=False)
    comments = Column(Integer, default=0, nullable=False)
    shares = Column(Integer, default=0, nullable=False)
    views = Column(Integer, default=0, nullable=False)
    raw_metadata = Column(JSON, default={}, nullable=False)

    creator = relationship("Creator", back_populates="posts")


class IngestionJob(Base):
    __tablename__ = "ingestion_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creator_id = Column(UUID(as_uuid=True), ForeignKey("creators.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(50), default="pending", nullable=False)  # pending, running, completed, failed
    started_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)

    creator = relationship("Creator", back_populates="ingestion_jobs")


class CreatorAnalysis(Base):
    __tablename__ = "creator_analysis"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creator_id = Column(UUID(as_uuid=True), ForeignKey("creators.id", ondelete="CASCADE"), nullable=False)
    agent_type = Column(String(50), nullable=False)  # hook, writing_style, storytelling, psychology, audience, engagement
    result = Column(JSON, default={}, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    creator = relationship("Creator", back_populates="analyses")


class Hook(Base):
    __tablename__ = "hooks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creator_id = Column(UUID(as_uuid=True), ForeignKey("creators.id", ondelete="CASCADE"), nullable=False)
    hook_text = Column(Text, nullable=False)
    hook_type = Column(String(50), nullable=False)  # contrarian, story, data, authority, curiosity-loop, prediction
    post_id = Column(UUID(as_uuid=True), ForeignKey("posts.id", ondelete="SET NULL"), nullable=True)
    frequency_score = Column(Float, default=0.0, nullable=False)

    creator = relationship("Creator", back_populates="hooks")
    post = relationship("Post")


class Framework(Base):
    __tablename__ = "frameworks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    creator_id = Column(UUID(as_uuid=True), ForeignKey("creators.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    steps = Column(JSON, default=[], nullable=False)
    example_post_id = Column(UUID(as_uuid=True), ForeignKey("posts.id", ondelete="SET NULL"), nullable=True)

    creator = relationship("Creator", back_populates="frameworks")
    example_post = relationship("Post")

