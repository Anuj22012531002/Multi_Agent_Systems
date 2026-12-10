
from functools import lru_cache

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from config.settings import GEMINI_API_KEY
from agent.eligibility_schema import EligibilityResult
from prompts.agent_prompts import ELIGIBILITY_SYSTEM_PROMPT


@lru_cache(maxsize=1)
def get_eligibility_llm():

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.6-flash",
        google_api_key=GEMINI_API_KEY,
        temperature=0,
        timeout=120,
        max_retries=3
    )

    return llm.with_structured_output(EligibilityResult)


def screen_study(study):

    llm = get_eligibility_llm()

    prompt = ChatPromptTemplate.from_messages([
        ("system", ELIGIBILITY_SYSTEM_PROMPT),

        ("human", """
        Evaluate the following clinical study.

        Study Title:
        {title}

        Publication Year:
        {publication_year}

        Abstract:
        {abstract}

        Return the eligibility screening result.
        """)
    ])

    chain = prompt | llm

    record_id = study.get("record_id", "Unknown")

    print(f"\nScreening study: {record_id}")

    try:

        result = chain.invoke({
            "title": study.get("title", ""),
            "publication_year": study.get("publication_year", ""),
            "abstract": study.get("abstract", "")
        })

        output = result.model_dump()
        output["screening_status"] = "Success"

        print("Screening completed.")

        return output

    except Exception as e:

        print(f"Screening failed for {record_id}: {e}")

        return {
            "decision": "Needs Review",
            "reason": "Screening could not be completed due to Gemini API failure.",
            "screening_status": "Failed",
            "population_status": "Unclear",
            "study_design_status": "Unclear",
            "publication_year": study.get("publication_year"),
            "sample_size": None,
            "intervention_status": "Unclear",
            "outcome_status": "Unclear",
            "evidence": [],
            "missing_information": [
                "Eligibility screening failed due to API error."
            ]
        }
