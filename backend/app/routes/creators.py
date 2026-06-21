from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status, Query
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Optional
import math

from app.db.session import get_db
from app.models.models import Creator, IngestionJob, Post, User
from app.models.schemas import CreatorCreate, CreatorResponse, CreatorDetailResponse, PaginatedPostResponse
from app.utils.auth import get_current_user
from app.utils.validation import parse_creator_input
from app.services.ingestion import run_ingestion_job

router = APIRouter(prefix="/api/creators", tags=["creators"])

@router.post("", response_model=CreatorResponse, status_code=status.HTTP_201_CREATED)
def submit_creator(
    payload: CreatorCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Submits a new creator profile URL or handle for analysis.
    Fires off a background job to ingest posts.
    """
    try:
        platform, handle, profile_url = parse_creator_input(payload.profile_url_or_handle)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    # Check if this creator is already analyzed by this user
    existing_creator = db.query(Creator).filter(
        Creator.user_id == current_user.id,
        Creator.platform == platform,
        Creator.handle == handle
    ).first()

    if existing_creator:
        creator = existing_creator
        creator.status = "pending"
        creator.profile_url = profile_url
    else:
        creator = Creator(
            user_id=current_user.id,
            platform=platform,
            handle=handle,
            profile_url=profile_url,
            status="pending"
        )
        db.add(creator)
    
    db.commit()
    db.refresh(creator)

    # Create ingestion job record
    job = IngestionJob(
        creator_id=creator.id,
        status="pending"
    )
    db.add(job)
    db.commit()
    db.refresh(job)

    # Queue background task
    background_tasks.add_task(run_ingestion_job, db, creator.id, job.id)

    return creator


@router.get("", response_model=List[CreatorResponse])
def list_creators(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Lists all creators submitted by the current authenticated user.
    """
    return db.query(Creator).filter(Creator.user_id == current_user.id).order_by(Creator.created_at.desc()).all()


@router.get("/{creator_id}", response_model=CreatorDetailResponse)
def get_creator(
    creator_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Gets the creator details along with the latest ingestion job status.
    """
    creator = db.query(Creator).filter(
        Creator.id == creator_id,
        Creator.user_id == current_user.id
    ).first()

    if not creator:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Creator not found")

    latest_job = db.query(IngestionJob).filter(
        IngestionJob.creator_id == creator.id
    ).order_by(IngestionJob.started_at.desc()).first()

    return CreatorDetailResponse(creator=creator, job=latest_job)


@router.get("/{creator_id}/posts", response_model=PaginatedPostResponse)
def get_creator_posts(
    creator_id: UUID,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Retrieves paginated list of posts for the specified creator.
    """
    # Verify ownership
    creator = db.query(Creator).filter(
        Creator.id == creator_id,
        Creator.user_id == current_user.id
    ).first()

    if not creator:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Creator not found")

    query = db.query(Post).filter(Post.creator_id == creator_id)
    total = query.count()
    
    offset = (page - 1) * size
    posts = query.order_by(Post.posted_at.desc()).offset(offset).limit(size).all()
    
    pages = math.ceil(total / size) if total > 0 else 0

    return PaginatedPostResponse(
        posts=posts,
        total=total,
        page=page,
        size=size,
        pages=pages
    )
