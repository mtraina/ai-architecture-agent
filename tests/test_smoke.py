import pytest
import asyncio
import os
from dotenv import load_dotenv
from ai_architecture_agent.agents.arch_agent import ArchitectureAgent
from ai_architecture_agent.models.review import ArchitectureReview

@pytest.fixture(scope="session", autouse=True)
def setup_env():
    load_dotenv()
    # Ensure API key is present for tests
    if not os.getenv("GOOGLE_API_KEY"):
        pytest.skip("GOOGLE_API_KEY not found, skipping smoke test.")

@pytest.mark.asyncio
async def test_architecture_agent_smoke():
    """Smoke test to ensure the agent can perform a basic review."""
    model_name = os.getenv("GOOGLE_MODEL", "gemini-1.5-flash")
    agent = ArchitectureAgent(model_name=model_name)
    
    test_description = (
        "A microservices-based web application using a relational database "
        "for user data and a Redis cache for session management. "
        "Communication between services is via REST APIs."
    )
    
    try:
        review = await agent.review_architecture(test_description)
        
        # Basic assertions to verify the structure and content
        assert isinstance(review, ArchitectureReview)
        assert len(review.summary) > 0
        assert isinstance(review.strengths, list)
        assert len(review.strengths) > 0
        assert isinstance(review.weaknesses, list)
        assert isinstance(review.recommendations, list)
        assert review.risk_level in ["Low", "Medium", "High"]
        
    except Exception as e:
        pytest.fail(f"Smoke test failed with error: {e}")

