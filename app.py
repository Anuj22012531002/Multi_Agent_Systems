
import json

from orchestration.graph import build_graph
from agent.summarizer_agent import run_summarizer_agent
from agent.critic_agent import run_critic_agent
from tools.gmail_tool import send_email


# --------------------------------------------------
# 1. DISPLAY SCREENING RESULTS
# --------------------------------------------------

def display_screening_results(screening_results):

    print("\n========== SCREENING RESULTS ==========")

    if not screening_results:
        print("No screening results available.")
        return

    for study in screening_results:

        print("\n-----------------------------------")
        print("Study ID:", study.get("record_id"))
        print("Title:", study.get("title"))
        print("Source:", study.get("source_type"))
        print("Screening Status:", study.get("screening_status"))
        print("Decision:", study.get("decision"))
        print("Reason:", study.get("reason"))


# --------------------------------------------------
# 2. DISPLAY SCREENING FAILURES
# --------------------------------------------------

def display_screening_failures(screening_failures):

    if not screening_failures:
        return

    print("\n========== SCREENING FAILURES ==========")

    for failure in screening_failures:

        print("\nStudy ID:", failure.get("record_id"))
        print("Title:", failure.get("title"))
        print("Reason:", failure.get("reason"))


# --------------------------------------------------
# 3. BUILD EVIDENCE SECTION
# --------------------------------------------------

def build_evidence_section(summary_result):

    sections = []

    study_groups = [
        ("SYNTHETIC STUDIES", summary_result.get("synthetic_findings", [])),
        ("REAL PUBMED STUDIES", summary_result.get("real_findings", []))
    ]

    for group_name, studies in study_groups:

        sections.append(f"\n===== {group_name} =====")

        if not studies:
            sections.append("No studies available.")
            continue

        for study in studies:

            sections.append(f"\nStudy ID: {study.get('record_id')}")
            sections.append(f"Title: {study.get('title')}")
            sections.append(f"Publication Year: {study.get('publication_year')}")
            sections.append(f"Source Type: {study.get('source_type')}")
            sections.append(f"Population: {study.get('population')}")
            sections.append(f"Intervention: {study.get('intervention')}")
            sections.append(f"Comparator: {study.get('comparator')}")
            sections.append(
                f"Cardiovascular Outcome: {study.get('cardiovascular_outcome')}"
            )

            sections.append(
                f"Intervention Sample Size: {study.get('intervention_sample_size')}"
            )
            sections.append(
                f"Comparator Sample Size: {study.get('comparator_sample_size')}"
            )

            sections.append(
                f"Intervention Events: {study.get('intervention_events')}"
            )
            sections.append(
                f"Comparator Events: {study.get('comparator_events')}"
            )

            sections.append(f"Follow-up: {study.get('follow_up')}")

            sections.append("\nSupporting Evidence:")

            for evidence in study.get("evidence", []):
                sections.append(f"- {evidence}")

            sections.append(
                f"Source URL: {study.get('url') or 'Not available'}"
            )

            sections.append("\nStudy Limitations:")

            for limitation in study.get("study_limitations", []):
                sections.append(f"- {limitation}")

    return "\n".join(sections)


# --------------------------------------------------
# 4. BUILD EMAIL BODY
# --------------------------------------------------

def build_email_body(research_question, summary_result, critic_result):

    body = f"""
CLINICAL TRIAL LITERATURE SCREENER

Research Question:
{research_question}


RESEARCH SUMMARY:

{summary_result.get('overall_synthesis', 'Not available')}


CONCLUSION:

{summary_result.get('conclusion', 'Not available')}


EVIDENCE:

{build_evidence_section(summary_result)}


KEY LIMITATIONS:

{json.dumps(summary_result.get('key_limitations', []), indent=4)}


CRITIC REVIEW:

Status: {critic_result.get('status')}

Feedback:
{critic_result.get('feedback')}


This report was generated using real and synthetic
clinical literature. Please refer to source labels
and citations before interpreting the findings.
"""

    return body


# --------------------------------------------------
# 5. HUMAN REQUESTED REVISION
# --------------------------------------------------

def revise_report(eligible_studies, summary_result, critic_result):

    print("\n========== REQUEST CHANGES ==========")

    human_feedback = input(
        "\nEnter the changes you want in the summary: "
    ).strip()

    if not human_feedback:
        print("\nNo feedback provided. Keeping the existing summary.")
        return summary_result, critic_result

    revision_feedback = human_feedback

    # Maximum 2 manual revision attempts
    for attempt in range(1, 3):

        print(f"\nRevision Attempt: {attempt}/2")

        try:

            print("\nSummarizer is revising the report...")

            summary_result = run_summarizer_agent(
                eligible_studies,
                revision_feedback
            )

            print("Summary revision completed.")

            print("\nCritic is reviewing the revised summary...")

            critic_result = run_critic_agent(
                summary_result,
                eligible_studies
            )

            print("\nUpdated Critic Status:", critic_result.get("status"))

            if critic_result.get("status") == "Approved":

                print("\nRevised summary has been approved by Critic.")
                return summary_result, critic_result

            revision_feedback = critic_result.get(
                "feedback",
                "Please correct the issues identified in the critic review."
            )

            print("\nCritic requested further improvements.")
            print("Feedback:", revision_feedback)

        except Exception as e:

            print("\nRevision process failed:", e)
            break

    print("\nMaximum revision attempts completed.")
    return summary_result, critic_result


# --------------------------------------------------
# 6. MAIN APPLICATION
# --------------------------------------------------

def main():

    print("\n==============================================")
    print("     CLINICAL TRIAL LITERATURE SCREENER")
    print("==============================================")

    research_question = input(
        "\nEnter your research question: "
    ).strip()

    if not research_question:

        print("\nPlease enter a valid research question.")
        return

    # Build LangGraph workflow
    app = build_graph()

    initial_state = {
        "research_question": research_question,
        "revision_count": 0,
        "revision_feedback": "",
        "screening_failures": [],
        "workflow_status": "Running"
    }

    print("\nStarting research workflow...\n")

    try:

        result = app.invoke(initial_state)

    except Exception as e:

        print("\nResearch workflow failed!")
        print("Error:", e)
        return

    # ----------------------------------------------
    # SCREENING RESULTS
    # ----------------------------------------------

    display_screening_results(
        result.get("screening_results", [])
    )

    display_screening_failures(
        result.get("screening_failures", [])
    )

    # ----------------------------------------------
    # CHECK SCREENING STATUS
    # ----------------------------------------------

    if (
        result.get("screening_failures")
        or result.get("workflow_status") == "Needs Review"
    ):

        print("\nResearch workflow requires manual review.")
        print("Report generation and email delivery blocked.")
        return

    # ----------------------------------------------
    # CHECK ELIGIBLE STUDIES
    # ----------------------------------------------

    eligible_studies = result.get("eligible_studies", [])

    if not eligible_studies:

        print("\nNo eligible studies were found.")
        print("A research summary cannot be generated.")
        return

    # ----------------------------------------------
    # RESEARCH SUMMARY
    # ----------------------------------------------

    summary_result = result.get("summary_result")

    if not summary_result:

        print("\nResearch summary is not available.")
        return

    print("\n========== RESEARCH SUMMARY ==========")

    print(
        json.dumps(
            summary_result,
            indent=4,
            ensure_ascii=False
        )
    )

    # ----------------------------------------------
    # CRITIC REVIEW
    # ----------------------------------------------

    critic_result = result.get("critic_result")

    if not critic_result:

        print("\nCritic review is not available.")
        print("Email delivery blocked.")
        return

    print("\n========== CRITIC REVIEW ==========")

    print(
        json.dumps(
            critic_result,
            indent=4,
            ensure_ascii=False
        )
    )

    # ----------------------------------------------
    # HUMAN REVIEW LOOP
    # ----------------------------------------------

    while True:

        if critic_result.get("status") != "Approved":

            print("\nCritic has NOT approved the summary.")
            print("Email delivery blocked.")
            return

        print("\n========== HUMAN REVIEW ==========")

        print("\nCritic has approved the summary.")

        print("\n1. Approve and Send Email")
        print("2. Request Changes")
        print("3. Reject Report")

        choice = input("\nEnter your choice (1/2/3): ").strip()

        if choice == "1":

            print("\nYou approved the research report.")
            break

        elif choice == "2":

            summary_result, critic_result = revise_report(
                eligible_studies,
                summary_result,
                critic_result
            )

            print("\n========== UPDATED SUMMARY ==========")

            print(
                json.dumps(
                    summary_result,
                    indent=4,
                    ensure_ascii=False
                )
            )

            print("\n========== UPDATED CRITIC REVIEW ==========")

            print(
                json.dumps(
                    critic_result,
                    indent=4,
                    ensure_ascii=False
                )
            )

            if critic_result.get("status") != "Approved":

                print("\nRevised report was not approved.")
                print("Email delivery blocked.")
                return

            # Show human approval options again
            continue

        elif choice == "3":

            print("\nReport rejected by human reviewer.")
            print("No email was sent.")
            return

        else:

            print("\nInvalid choice. Please enter 1, 2, or 3.")

    # ----------------------------------------------
    # EMAIL DETAILS
    # ----------------------------------------------

    recipient = input(
        "\nEnter recipient Gmail address: "
    ).strip()

    if not recipient or "@" not in recipient:

        print("\nInvalid email address.")
        return

    subject = "Clinical Trial Literature Screener - Research Summary"

    body = build_email_body(
        research_question,
        summary_result,
        critic_result
    )

    # ----------------------------------------------
    # EMAIL PREVIEW
    # ----------------------------------------------

    print("\n========== EMAIL PREVIEW ==========")

    print("\nTo:", recipient)
    print("Subject:", subject)

    print("\n", body)

    # ----------------------------------------------
    # FINAL EMAIL APPROVAL
    # ----------------------------------------------

    approval = input(
        "\nDo you approve sending this email? (yes/no): "
    ).strip().lower()

    if approval != "yes":

        print("\nHuman approval rejected.")
        print("No email was sent.")
        return

    # ----------------------------------------------
    # SEND EMAIL
    # ----------------------------------------------

    try:

        print("\nSending email...")

        email_result = send_email(
            recipient=recipient,
            subject=subject,
            body=body
        )

        if email_result and email_result.get("status") == "sent":

            print("\nEmail sent successfully!")

            print(
                "Message ID:",
                email_result.get("message_id", "Not provided")
            )

        else:

            print("\nEmail delivery could not be confirmed.")

    except Exception as e:

        print("\nEmail delivery failed!")
        print("Error:", e)


# --------------------------------------------------
# 7. APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    main()
