import pytest
import os
from unittest.mock import MagicMock, patch
from uuid import uuid4

class MockPost:
    def __init__(self, content, likes=10, format_type="text"):
        self.id = uuid4()
        self.content_text = content
        self.likes = likes
        self.format_type = format_type
        self.comments = 2
        self.shares = 1
        self.views = 50

@patch("app.config.settings.GEMINI_API_KEY", "mock-gemini-key")
@patch("app.config.settings.OPENAI_API_KEY", "")
def test_hook_agent_gemini_native():
    from app.services.agents.hook_agent import analyze_hooks
    
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = '{"distribution": {"contrarian": 1.0, "story": 0.0, "data": 0.0, "authority": 0.0, "curiosity-loop": 0.0, "prediction": 0.0, "other": 0.0}, "extracted_hooks": [{"text": "Stop doing this", "type": "contrarian", "post_id": "some-id"}]}'
    mock_client.models.generate_content.return_value = mock_response
    
    with patch("google.genai.Client", return_value=mock_client):
        posts = [MockPost("Stop doing this! It is wrong.", 100)]
        posts[0].id = "some-id"
        res = analyze_hooks(posts, "linkedin", "testuser")
        
        assert res["distribution"]["contrarian"] == 1.0
        mock_client.models.generate_content.assert_called_once()
        kwargs = mock_client.models.generate_content.call_args[1]
        assert kwargs["model"] == "gemini-2.5-flash"
        assert "Stop doing this" in kwargs["contents"]

@patch("app.config.settings.GEMINI_API_KEY", "mock-gemini-key")
@patch("app.config.settings.OPENAI_API_KEY", "")
def test_story_agent_gemini_native():
    from app.services.agents.story_agent import analyze_storytelling
    
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = '{"distribution": {"heros_journey": 1.0, "personal_story": 0.0, "failure_story": 0.0, "lesson-format": 0.0, "case_study": 0.0, "framework-driven": 0.0}}'
    mock_client.models.generate_content.return_value = mock_response
    
    with patch("google.genai.Client", return_value=mock_client):
        posts = [MockPost("My journey in SaaS", 100)]
        res = analyze_storytelling(posts, "testuser")
        
        assert res["distribution"]["heros_journey"] == 1.0
        mock_client.models.generate_content.assert_called_once()
        kwargs = mock_client.models.generate_content.call_args[1]
        assert kwargs["model"] == "gemini-2.5-flash"

@patch("app.config.settings.GEMINI_API_KEY", "mock-gemini-key")
@patch("app.config.settings.OPENAI_API_KEY", "")
def test_psych_agent_gemini_native():
    from app.services.agents.psych_agent import analyze_psychology
    
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = '{"triggers": {"FOMO": 1.0, "social_proof": 0.0, "curiosity": 0.0, "authority": 0.0, "scarcity": 0.0, "aspiration": 0.0, "community": 0.0}}'
    mock_client.models.generate_content.return_value = mock_response
    
    with patch("google.genai.Client", return_value=mock_client):
        posts = [MockPost("Hurry up, only 5 spots left!", 100)]
        res = analyze_psychology(posts, "testuser")
        
        assert res["triggers"]["FOMO"] == 1.0
        mock_client.models.generate_content.assert_called_once()
        kwargs = mock_client.models.generate_content.call_args[1]
        assert kwargs["model"] == "gemini-2.5-flash"

@patch("app.config.settings.GEMINI_API_KEY", "mock-gemini-key")
@patch("app.config.settings.OPENAI_API_KEY", "")
def test_audience_agent_gemini_native():
    from app.services.agents.audience_agent import analyze_audience
    
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = '{"target_audience": "LinkedIn Creators", "pain_points": ["No hooks"], "promised_outcomes": ["More likes"], "topics": ["Writing"]}'
    mock_client.models.generate_content.return_value = mock_response
    
    with patch("google.genai.Client", return_value=mock_client):
        posts = [MockPost("Writing daily is hard", 100)]
        res = analyze_audience(posts, "linkedin", "testuser")
        
        assert res["target_audience"] == "LinkedIn Creators"
        mock_client.models.generate_content.assert_called_once()
        kwargs = mock_client.models.generate_content.call_args[1]
        assert kwargs["model"] == "gemini-2.5-flash"

@patch("app.config.settings.GEMINI_API_KEY", "mock-gemini-key")
@patch("app.config.settings.OPENAI_API_KEY", "")
def test_chroma_gemini_native():
    from app.db.chroma import get_collection
    
    mock_client = MagicMock()
    mock_emb = MagicMock()
    mock_emb.values = [0.1] * 3072
    mock_response = MagicMock()
    mock_response.embeddings = [mock_emb]
    mock_client.models.embed_content.return_value = mock_response
    
    with patch("google.genai.Client", return_value=mock_client), \
         patch("app.db.chroma.client") as mock_chroma_client:
        
        get_collection()
        
        mock_chroma_client.get_or_create_collection.assert_called_once()
        args, kwargs = mock_chroma_client.get_or_create_collection.call_args
        assert kwargs["name"] == "creator_posts_gemini"
        emb_fn = kwargs["embedding_function"]
        
        res = emb_fn(["hello"])
        assert res == [[0.1] * 3072]
        mock_client.models.embed_content.assert_called_once_with(
            model="gemini-embedding-001",
            contents=["hello"]
        )
