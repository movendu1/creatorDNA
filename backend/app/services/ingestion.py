import logging
from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy.orm import Session

from app.models.models import Creator, IngestionJob, Post
from app.services.providers.linkedin import LinkedInProvider
from app.services.providers.twitter import TwitterProvider
from app.services.providers.newsletter import NewsletterProvider

logger = logging.getLogger(__name__)

def run_ingestion_job(db: Session, creator_id: UUID, job_id: UUID):
    """
    Executes the post collection pipeline for a given creator.
    Designed to run in a FastAPI background task thread.
    """
    # Create a fresh query to get current state
    creator = db.query(Creator).filter(Creator.id == creator_id).first()
    job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()

    if not creator or not job:
        logger.error(f"Ingestion failed: Creator ({creator_id}) or Job ({job_id}) not found.")
        return

    # Update statuses to running
    job.status = "running"
    creator.status = "processing"
    db.commit()

    try:
        # Route to platform-specific provider
        if creator.platform == "linkedin":
            provider = LinkedInProvider()
        elif creator.platform == "twitter":
            provider = TwitterProvider()
        elif creator.platform == "newsletter":
            provider = NewsletterProvider()
        else:
            raise ValueError(f"Unsupported platform: {creator.platform}")

        # Fetch posts
        posts_data = provider.fetch_posts(creator)

        # Clear any existing posts for this creator to avoid duplicates on re-runs
        db.query(Post).filter(Post.creator_id == creator.id).delete()

        # Save posts to database
        for post_item in posts_data:
            db_post = Post(
                creator_id=creator.id,
                platform_post_id=post_item.get("platform_post_id"),
                content_text=post_item.get("content_text"),
                format_type=post_item.get("format_type", "text"),
                posted_at=post_item.get("posted_at"),
                likes=post_item.get("likes", 0),
                comments=post_item.get("comments", 0),
                shares=post_item.get("shares", 0),
                views=post_item.get("views", 0),
                raw_metadata=post_item.get("raw_metadata", {})
            )
            db.add(db_post)

        # Complete job
        job.status = "completed"
        job.completed_at = datetime.now(timezone.utc)
        db.commit()
        logger.info(f"Ingestion job {job_id} completed successfully for creator {creator.handle}. Triggering analysis...")
        
        # Trigger analysis pipeline
        from app.services.analysis_pipeline import execute_analysis_pipeline
        execute_analysis_pipeline(creator.id, job.id)

    except Exception as e:
        db.rollback()
        error_msg = str(e)
        logger.error(f"Error executing ingestion job {job_id}: {error_msg}", exc_info=True)
        
        # Get fresh references to update status in case session was closed/rolled back
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()
        
        if job and creator:
            job.status = "failed"
            job.completed_at = datetime.now(timezone.utc)
            job.error_message = error_msg
            creator.status = "failed"
            db.commit()
