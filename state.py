
from typing import TypedDict, List, Dict, Any


class ResearchState(TypedDict):

    research_question: str

    search_results: Dict[str, Any]

    eligible_studies: List[Dict[str, Any]]

    screening_results: List[Dict[str, Any]]

    summary_result: Dict[str, Any]

    critic_result: Dict[str, Any]

    revision_count: int

    revision_feedback: str
