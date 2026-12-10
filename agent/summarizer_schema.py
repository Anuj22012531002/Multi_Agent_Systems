
from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class StudyFinding(BaseModel):

    record_id: str

    title: str

    publication_year: Optional[int] = None

    source_type: Literal["synthetic", "real"]

    url: Optional[str] = None

    population: Optional[str] = None

    intervention: Optional[str] = None

    comparator: Optional[str] = None

    cardiovascular_outcome: Optional[str] = None

    intervention_events: Optional[int] = None

    comparator_events: Optional[int] = None

    intervention_sample_size: Optional[int] = None

    comparator_sample_size: Optional[int] = None

    follow_up: Optional[str] = None

    study_limitations: List[str] = Field(
        default_factory=list
    )

    evidence: List[str] = Field(
        default_factory=list
    )


class SummarizerResult(BaseModel):

    total_eligible_studies: int

    synthetic_findings: List[StudyFinding] = Field(
        default_factory=list
    )

    real_findings: List[StudyFinding] = Field(
        default_factory=list
    )

    overall_synthesis: str

    key_limitations: List[str] = Field(
        default_factory=list
    )

    conclusion: str
