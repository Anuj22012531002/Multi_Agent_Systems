import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from functools import lru_cache

from config.settings import GEMINI_API_KEY

from agent.summarizer_schema import SummarizerResult

from prompts.agent_prompts import SUMMARIZER_SYSTEM_PROMPT

@lru_cache(maxsize=1)
def get_summarizer_llm():

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.6-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0,
        timeout=120,
        max_retries=3
    )

    structured_llm = llm.with_structured_output(
        SummarizerResult
    )

    return structured_llm



def run_summarizer_agent(eligible_studies, revision_feedback=""):

    if not eligible_studies:
        return {
            "total_eligible_studies": 0,
            "synthetic_findings": [],
            "real_findings": [],
            "overall_synthesis": "No eligible studies were found.",
            "key_limitations": [],
            "conclusion": "No conclusion can be drawn."
        }

    llm = get_summarizer_llm()

    prompt = ChatPromptTemplate.from_messages([
        ("system", SUMMARIZER_SYSTEM_PROMPT),

        ("human", """
        Summarize the following eligible clinical studies.

        ORIGINAL ELIGIBLE STUDIES:
        {studies}

        CRITIC FEEDBACK FROM PREVIOUS REVIEW:
        {revision_feedback}

        If critic feedback is provided, correct the identified
        issues while preserving all verified information.

        Do not introduce unsupported claims.

        Return the complete revised structured summary.
        """)
    ])

    chain = prompt | llm

    result = chain.invoke({
        "studies": json.dumps(
            eligible_studies,
            ensure_ascii=False,
            default=str
        ),
        "revision_feedback": revision_feedback or "No previous feedback. Create the initial summary."
    })

    return result.model_dump()
