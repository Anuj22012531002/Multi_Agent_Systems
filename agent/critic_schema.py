
from pydantic import BaseModel, Field
from typing import List, Literal


class CriticResult(BaseModel):

    status: Literal[
        "Approved",
        "Needs Revision"
    ]

    issues: List[str] = Field(
        default_factory=list
    )

    unsupported_claims: List[str] = Field(
        default_factory=list
    )

    citation_issues: List[str] = Field(
        default_factory=list
    )

    missing_context: List[str] = Field(
        default_factory=list
    )

    feedback: str
