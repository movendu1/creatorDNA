from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import List, Optional, Any, Dict

# User schemas
class UserBase(BaseModel):
    email: str
    plan: str = "free"

class UserCreate(UserBase):
    clerk_id: str

class UserResponse(UserBase):
    id: UUID
    clerk_id: str
    created_at: datetime

    class Config:
        from_attributes = True

# Creator schemas
class CreatorCreate(BaseModel):
    profile_url_or_handle: str

class CreatorResponse(BaseModel):
    id: UUID
    user_id: UUID
    platform: str
    handle: str
    profile_url: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

# Post schemas
class PostResponse(BaseModel):
    id: UUID
    creator_id: UUID
    platform_post_id: Optional[str] = None
    content_text: Optional[str] = None
    format_type: str
    posted_at: datetime
    likes: int
    comments: int
    shares: int
    views: int
    raw_metadata: Dict[str, Any]

    class Config:
        from_attributes = True

class PaginatedPostResponse(BaseModel):
    posts: List[PostResponse]
    total: int
    page: int
    size: int
    pages: int

# IngestionJob schemas
class IngestionJobResponse(BaseModel):
    id: UUID
    creator_id: UUID
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True

class CreatorDetailResponse(BaseModel):
    creator: CreatorResponse
    job: Optional[IngestionJobResponse] = None


# CreatorAnalysis, Hook, & Framework schemas
class CreatorAnalysisResponse(BaseModel):
    id: UUID
    creator_id: UUID
    agent_type: str
    result: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class HookPostResponse(BaseModel):
    likes: int
    comments: int
    shares: int
    views: int
    posted_at: datetime
    format_type: str

    class Config:
        from_attributes = True


class HookResponse(BaseModel):
    id: UUID
    creator_id: UUID
    hook_text: str
    hook_type: str
    post_id: Optional[UUID] = None
    frequency_score: float
    post: Optional[HookPostResponse] = None

    class Config:
        from_attributes = True


class PaginatedHookResponse(BaseModel):
    hooks: List[HookResponse]
    total: int
    page: int
    size: int
    pages: int


class FrameworkResponse(BaseModel):
    id: UUID
    creator_id: UUID
    name: str
    steps: List[str]
    example_post_id: Optional[UUID] = None

    class Config:
        from_attributes = True

