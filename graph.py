
from langgraph.graph import StateGraph, START, END

from orchestration.state import ResearchState

from agent.search_agent import run_search_agent
from agent.eligibility_agent import screen_study
from agent.summarizer_agent import run_summarizer_agent
from agent.critic_agent import run_critic_agent


# 1. Search Agent Node
def search_node(state: ResearchState):

    results = run_search_agent(
        state["research_question"]
    )

    return {
        "search_results": results,
        "workflow_status": "Running"
    }


# 2. Eligibility Agent Node
def eligibility_node(state: ResearchState):

    search_results = state["search_results"]

    all_studies = (
        search_results["synthetic_studies"]
        + search_results["real_studies"]
    )

    eligible_studies = []
    screening_results = []
    screening_failures = []

    for study in all_studies:

        result = screen_study(study)

        screening_status = result.get(
            "screening_status",
            "Failed"
        )

        screening_record = {
            "record_id": study.get(
                "record_id",
                study.get("pmid")
            ),
            "title": study.get("title"),
            "source_type": study.get("source_type"),
            "url": study.get("url"),
            **result
        }

        screening_results.append(screening_record)

        if screening_status == "Failed":

            screening_failures.append({
                "record_id": study.get(
                    "record_id",
                    study.get("pmid")
                ),
                "title": study.get("title"),
                "reason": result.get("reason")
            })

            continue

        if result["decision"] == "Include":

            eligible_studies.append({
                **study,
                "screening_result": result
            })

    return {
        "eligible_studies": eligible_studies,
        "screening_results": screening_results,
        "screening_failures": screening_failures,
        "workflow_status": (
            "Needs Review"
            if screening_failures
            else "Running"
        )
    }


# 3. Decide whether summarization is safe
def should_summarize(state: ResearchState):

    if state.get("screening_failures"):
        return "stop"

    if not state.get("eligible_studies"):
        return "stop"

    return "summarize"


# 4. Summarizer Agent Node
def summarizer_node(state: ResearchState):

    result = run_summarizer_agent(
        state["eligible_studies"],
        state.get("revision_feedback", "")
    )

    return {
        "summary_result": result
    }


# 5. Critic Agent Node
def critic_node(state: ResearchState):

    result = run_critic_agent(
        state["summary_result"],
        state["eligible_studies"]
    )

    return {
        "critic_result": result,
        "revision_feedback": result.get("feedback", "")
    }


# 6. Decide whether revision is required
def should_revise(state: ResearchState):

    critic_status = state["critic_result"]["status"]

    revision_count = state.get("revision_count", 0)

    if critic_status == "Needs Revision" and revision_count < 2:
        return "revise"

    return "finish"


# 7. Revision Node
def revision_node(state: ResearchState):

    return {
        "revision_count": state.get("revision_count", 0) + 1
    }


# 8. Build LangGraph Workflow
def build_graph():

    graph = StateGraph(ResearchState)

    graph.add_node("search", search_node)
    graph.add_node("eligibility", eligibility_node)
    graph.add_node("summarizer", summarizer_node)
    graph.add_node("critic", critic_node)
    graph.add_node("revision", revision_node)

    graph.add_edge(START, "search")
    graph.add_edge("search", "eligibility")

    graph.add_conditional_edges(
        "eligibility",
        should_summarize,
        {
            "summarize": "summarizer",
            "stop": END
        }
    )

    graph.add_edge("summarizer", "critic")

    graph.add_conditional_edges(
        "critic",
        should_revise,
        {
            "revise": "revision",
            "finish": END
        }
    )

    graph.add_edge("revision", "summarizer")

    return graph.compile()
