from pydantic import BaseModel, Field
from typing import List

class ArchitectureReview(BaseModel):
    """Structured result of an architecture review."""
    summary: str = Field(..., description="A high-level summary of the architecture.")
    strengths: List[str] = Field(..., description="Key strengths of the proposed architecture.")
    weaknesses: List[str] = Field(..., description="Potential weaknesses or gaps.")
    recommendations: List[str] = Field(..., description="Specific recommendations for improvement.")
    risk_level: str = Field(..., description="Assessment of risk (e.g., Low, Medium, High).")
