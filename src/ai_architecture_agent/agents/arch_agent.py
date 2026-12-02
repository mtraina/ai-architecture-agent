import os
from typing import Any
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from agent_framework import Agent
from agent_framework.gemini import GeminiChatClient, GeminiChatOptions
from ai_architecture_agent.models.review import ArchitectureReview

class ArchitectureAgent:
    """An agent specialized in reviewing software architectures."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        self.instructions = (
            "You are an expert software architect. Your task is to review "
            "architectural descriptions and provide a structured evaluation. "
            "Focus on scalability, maintainability, security, and reliability. "
            "Your response must strictly follow the provided JSON schema."
        )
        
        # Initialize the Gemini client
        # The GeminiChatClient expects the API key via environment variables 
        # or configuration.
        self.client = GeminiChatClient(
            model=self.model_name,
            api_key=os.getenv("GOOGLE_API_KEY")
        )

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(RuntimeError),
        reraise=True
    )
    async def _run_with_retry(self, description: str) -> ArchitectureReview:
        """Internal method to perform the run with retry logic."""
        agent = Agent(
            name="ArchitectureReviewAgent",
            instructions=self.instructions,
            client=self.client
        )

        # Using the agent to run the task.
        # We pass the description as the user message.
        # We use the response_format in GeminiChatOptions to ensure structured output.
        try:
            options = GeminiChatOptions(
                response_format=ArchitectureReview
            )

            response = await agent.run(
                f"Please review the following architecture: {description}",
                options=options
            )
            return response.value
        except Exception as e:
            # We catch the exception and re-raise it as a RuntimeError 
            # so that the @retry decorator knows to catch it.
            # We check for common transient error strings in the exception message.
            error_msg = str(e)
            if "503" in error_msg or "UNAVAILABLE" in error_msg or "high demand" in error_msg:
                raise RuntimeError(f"Transient API error: {error_msg}") from e
            else:
                # For other types of errors (e.g. 400 Bad Request), we might not want to retry.
                # However, for simplicity in this milestone, we'll wrap it.
                raise RuntimeError(f"Non-transient error: {error_msg}") from e

    async def review_architecture(self, description: str) -> ArchitectureReview:
        """Performs an architectural review of the given description with retries."""
        try:
            return await self._run_with_retry(description)
        except Exception as e:
            # Final error handling for the consumer
            raise RuntimeError(f"Failed to perform architecture review after retries: {str(e)}") from e

