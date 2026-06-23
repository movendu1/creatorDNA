import pytest
from uuid import uuid4
from fastapi.testclient import TestClient
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.session import Base, get_db
from app.models.models import User, Creator, IngestionJob, Post, CreatorAnalysis, Hook, Framework

# Setup in-memory test database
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

@pytest.fixture(name="client")
def fixture_client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_trigger_analysis_success(client, db_session):
    # 1. Create a user
    user = User(clerk_id="mock_clerk_user_id", email="mock@creatordna.ai", plan="free")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    # 2. Create a creator
    creator = Creator(
        user_id=user.id,
        platform="linkedin",
        handle="justinwelsh",
        profile_url="https://www.linkedin.com/in/justinwelsh",
        status="completed"
    )
    db_session.add(creator)
    db_session.commit()
    db_session.refresh(creator)

    # 3. Create a job
    job = IngestionJob(creator_id=creator.id, status="completed")
    db_session.add(job)
    db_session.commit()
    db_session.refresh(job)

    # Trigger analyze endpoint
    with patch("app.routes.creators.execute_analysis_pipeline") as mock_execute:
        headers = {"Authorization": "Bearer mock-token"}
        response = client.post(f"/api/creators/{creator.id}/analyze", headers=headers)
        
        assert response.status_code == 200
        assert response.json()["status"] == "pending"
        mock_execute.assert_called_once_with(creator.id, job.id)


from datetime import datetime, timezone

# Test GET /analysis endpoint and other endpoints
def test_get_analysis_endpoints(client, db_session):
    # 1. Create user and creator
    user = User(clerk_id="mock_clerk_user_id", email="mock@creatordna.ai", plan="free")
    db_session.add(user)
    db_session.commit()

    creator = Creator(
        user_id=user.id,
        platform="linkedin",
        handle="justinwelsh",
        profile_url="https://www.linkedin.com/in/justinwelsh",
        status="completed"
    )
    db_session.add(creator)
    db_session.commit()

    # 2. Create mock analysis
    analysis_story = CreatorAnalysis(
        creator_id=creator.id,
        agent_type="storytelling",
        result={"distribution": {"heros_journey": 0.4, "personal_story": 0.3, "failure_story": 0.1, "lesson-format": 0.2}}
    )
    analysis_psych = CreatorAnalysis(
        creator_id=creator.id,
        agent_type="psychology",
        result={"triggers": {"authority": 0.3, "curiosity": 0.4, "community": 0.3}}
    )
    db_session.add_all([analysis_story, analysis_psych])
    db_session.commit()

    # 3. Create posts
    post = Post(
        creator_id=creator.id,
        content_text="This is a test post content",
        format_type="text",
        posted_at=datetime.now(timezone.utc),
        likes=120,
        comments=15,
        shares=5,
        views=1000
    )
    db_session.add(post)
    db_session.commit()

    # 4. Create hooks
    hook = Hook(
        creator_id=creator.id,
        hook_text="This is a test post content",
        hook_type="curiosity-loop",
        post_id=post.id,
        frequency_score=0.45
    )
    db_session.add(hook)
    db_session.commit()

    # 5. Create framework
    framework = Framework(
        creator_id=creator.id,
        name="The Actionable Story Blueprint",
        steps=["Hook", "Narrative", "Call to Action"],
        example_post_id=post.id
    )
    db_session.add(framework)
    db_session.commit()

    headers = {"Authorization": "Bearer mock-token"}

    # Test GET /analysis
    resp_analysis = client.get(f"/api/creators/{creator.id}/analysis", headers=headers)
    assert resp_analysis.status_code == 200
    data = resp_analysis.json()
    assert "storytelling" in data
    assert "psychology" in data
    assert data["storytelling"]["distribution"]["heros_journey"] == 0.4

    # Test GET /dna-score
    resp_dna = client.get(f"/api/creators/{creator.id}/dna-score", headers=headers)
    assert resp_dna.status_code == 200
    dna_scores = resp_dna.json()
    assert len(dna_scores) == 6
    subjects = [item["subject"] for item in dna_scores]
    assert "Storytelling" in subjects
    assert "Authority" in subjects

    # Test GET /hooks
    resp_hooks = client.get(f"/api/creators/{creator.id}/hooks?page=1&size=10", headers=headers)
    assert resp_hooks.status_code == 200
    hooks_data = resp_hooks.json()
    assert hooks_data["total"] == 1
    assert hooks_data["hooks"][0]["hook_text"] == "This is a test post content"
    assert hooks_data["hooks"][0]["post"]["likes"] == 120

    # Test GET /frameworks
    resp_fw = client.get(f"/api/creators/{creator.id}/frameworks", headers=headers)
    assert resp_fw.status_code == 200
    fw_data = resp_fw.json()
    assert len(fw_data) == 1
    assert fw_data[0]["name"] == "The Actionable Story Blueprint"
    assert fw_data[0]["steps"] == ["Hook", "Narrative", "Call to Action"]


def test_agents_heuristic_fallback_no_keys():
    # Clear keys in settings
    with patch("app.config.settings.OPENAI_API_KEY", ""), \
         patch("app.config.settings.GEMINI_API_KEY", ""):
         
        # Create mock posts
        class MockPost:
            def __init__(self, content, likes=10, format_type="text"):
                self.id = uuid4()
                self.content_text = content
                self.likes = likes
                self.format_type = format_type
                self.comments = 2
                self.shares = 1
                self.views = 50
                self.posted_at = datetime.now(timezone.utc)

        posts = [
            MockPost("Failed to launch again. I made a huge mistake. Years ago, I lost my life's savings.", 100, "text"),
            MockPost("Here is my blueprint and formula. Rule 1. Rule 2. Case study details.", 50, "image")
        ]

        # Invoke all agents
        from app.services.agents.hook_agent import analyze_hooks
        from app.services.agents.style_agent import analyze_writing_style
        from app.services.agents.story_agent import analyze_storytelling
        from app.services.agents.psych_agent import analyze_psychology
        from app.services.agents.audience_agent import analyze_audience
        from app.services.agents.engagement_agent import analyze_engagement

        res_hooks = analyze_hooks(posts, "linkedin", "testuser")
        assert "distribution" in res_hooks
        assert "extracted_hooks" in res_hooks

        res_style = analyze_writing_style(posts, "testuser")
        assert "average_sentence_length" in res_style
        assert "dominant_formatting" in res_style

        res_story = analyze_storytelling(posts, "testuser")
        assert "distribution" in res_story

        res_psych = analyze_psychology(posts, "testuser")
        assert "triggers" in res_psych

        res_audience = analyze_audience(posts, "linkedin", "testuser")
        assert "target_audience" in res_audience
        assert "pain_points" in res_audience

        res_engagement = analyze_engagement(posts, "testuser")
        assert "average_engagement_rate" in res_engagement
        assert "best_formats" in res_engagement

