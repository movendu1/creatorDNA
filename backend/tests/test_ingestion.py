import pytest
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.session import Base
from app.models.models import User, Creator, IngestionJob, Post
from app.services.ingestion import run_ingestion_job

from sqlalchemy.pool import StaticPool

TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(name="db_session")
def fixture_db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_run_ingestion_job_mock_success(db_session):
    # 1. Create mock user
    user = User(clerk_id="test_clerk_id", email="test@creatordna.ai", plan="free")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    # 2. Create creator
    creator = Creator(
        user_id=user.id,
        platform="linkedin",
        handle="justinwelsh",
        profile_url="https://www.linkedin.com/in/justinwelsh",
        status="pending"
    )
    db_session.add(creator)
    db_session.commit()
    db_session.refresh(creator)

    # 3. Create job
    job = IngestionJob(creator_id=creator.id, status="pending")
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)

    # 4. Run ingestion (since ENABLE_MOCK_INGESTION is true in Config defaults, this should run successfully)
    def mock_execute(creator_id, job_id):
        c = db_session.query(Creator).filter(Creator.id == creator_id).first()
        if c:
            c.status = "completed"
            db_session.commit()

    with patch("app.services.analysis_pipeline.execute_analysis_pipeline", side_effect=mock_execute):
        run_ingestion_job(db_session, creator.id, job.id)

    # Re-fetch creator and job
    db_session.refresh(creator)
    db_session.refresh(job)

    assert creator.status == "completed"
    assert job.status == "completed"
    assert job.error_message is None

    # Verify posts were stored in the database
    posts = db_session.query(Post).filter(Post.creator_id == creator.id).all()
    assert len(posts) > 0
    assert posts[0].likes >= 0
    assert posts[0].format_type in ["text", "image", "carousel", "article", "video"]
