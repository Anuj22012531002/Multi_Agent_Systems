
from pydantic import BaseModel, Field
from typing import Literal, List, Optional


class EligibilityResult(BaseModel):

    decision: Literal[
        "Include",
        "Exclude",
        "Needs Review"
    ]

    reason: str

    population_status: str

    study_design_status: str

    publication_year: Optional[int] = None

    sample_size: Optional[int] = None

    intervention_status: str

    outcome_status: str

    evidence: List[str] = Field(default_factory=list)

    missing_information: List[str] = Field(
        default_factory=list
    )
