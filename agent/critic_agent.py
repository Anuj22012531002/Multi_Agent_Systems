import json

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from functools import lru_cache

from config.settings import GEMINI_API_KEY
from agent.critic_schema import CriticResult
from prompts.agent_prompts import CRITIC_SYSTEM_PROMPT

@lru_cache(maxsize=1)
def get_critic_llm():
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.6-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0,
        timeout=120,
        max_retries=3
    )

    structured_llm = llm.with_structured_output(CriticResult)

    return structured_llm


def run_critic_agent(summary_result, eligible_studies):

    llm = get_critic_llm()

    prompt = ChatPromptTemplate.from_messages([
        ("system", CRITIC_SYSTEM_PROMPT),

        ("human", """
        Review the generated research summary using the original
        eligible study abstracts as evidence.

        ORIGINAL ELIGIBLE STUDIES:
        {eligible_studies}

        GENERATED SUMMARY:
        {summary}

        Verify every important claim against the original studies.
        Return the structured critic result.
        """)
    ])

    chain = prompt | llm

    result = chain.invoke({
        "eligible_studies": json.dumps(
            eligible_studies,
            ensure_ascii=False,
            default=str
        ),
        "summary": json.dumps(
            summary_result,
            ensure_ascii=False,
            default=str
        )
    })

    return result.model_dump()
