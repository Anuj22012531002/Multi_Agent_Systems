# Clinical Trial Literature Screener
### A Retrieval-Augmented Multi-Agent System for Clinical Evidence Screening, Synthesis and Human-Approved Email Delivery

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![LangChain](https://img.shields.io/badge/LangChain-Framework-green)
![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-orange)
![Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-blue)
![FAISS](https://img.shields.io/badge/Vector%20Database-FAISS-purple)
![Pydantic](https://img.shields.io/badge/Validation-Pydantic-red)

## 1. Project Overview

The Clinical Trial Literature Screener is a Retrieval-Augmented Generation (RAG) based multi-agent system designed to automate the screening, analysis and summarization of clinical research literature.

The system investigates the research question:

**"Does Metformin reduce cardiovascular risk in adults with Type 2 Diabetes?"**

It combines live literature retrieval from PubMed with a local vector database containing synthetic clinical trial abstracts. Specialized AI agents collaborate to evaluate study eligibility, extract findings, generate evidence-based summaries and critically review the generated output.

Before any research summary is sent externally, the system requires explicit human approval through a Human-in-the-Loop workflow integrated with the Gmail API.

### Key Features

- Multi-agent orchestration using LangGraph.
- Live clinical literature retrieval through PubMed.
- Retrieval-Augmented Generation using FAISS.
- Local semantic search using Hugging Face embeddings.
- Four specialized agents with clearly defined responsibilities.
- Rule-based eligibility screening with three possible decisions.
- Structured AI outputs using Pydantic.
- Critic-based quality evaluation and revision feedback.
- Human approval before email delivery.
- Gmail API integration using OAuth 2.0.
- Execution monitoring and tracing using LangSmith.
- Timeout and bounded retry configuration for Gemini requests.

## 2. System Architecture

The application follows a stateful, multi-agent architecture orchestrated using LangGraph.

### High-Level Workflow

```text
                    USER
                      |
                      v
              Research Question
                      |
                      v
             LANGGRAPH ORCHESTRATOR
                      |
                      v
             SEARCH / RETRIEVAL AGENT
                 /          \
                /            \
               v              v
          PubMed API       Local RAG
          Live Studies    Synthetic JSON
               |              |
               |           Embeddings
               |              |
               |            FAISS
               |              |
               \______________/
                      |
                      v
              ELIGIBILITY AGENT
                      |
            Include / Exclude /
               Needs Review
                      |
                      v
               SUMMARIZER AGENT
                      |
                      v
                 CRITIC AGENT
                      |
              +-------+-------+
              |               |
           Approved      Needs Revision
              |               |
              |          Feedback Loop
              |               |
              |          Summarizer
              |               |
              |          Critic Review
              |               |
              +-------+-------+
                      |
                      v
                HUMAN REVIEW
                      |
              +-------+-------+
              |       |       |
           Approve  Reject  Changes
              |
              v
          GMAIL API
              |
              v
        DELIVERY STATUS
```

### Agent Responsibilities

#### 1. Search / Retrieval Agent

Responsible for collecting relevant clinical literature from two independent sources.

**Live Retrieval:**
- Searches PubMed using the public literature retrieval API.
- Retrieves study identifiers, titles, publication dates, abstracts and URLs.
- Preserves source information for downstream evidence tracking.

**Local RAG Retrieval:**
- Loads eight fictional clinical abstracts from the supplied JSON dataset.
- Converts abstracts into LangChain Documents.
- Generates embeddings using Sentence Transformers.
- Stores and searches vectors using FAISS.
- Retrieves relevant synthetic records based on semantic similarity.

Real PubMed studies and synthetic assessment records remain clearly separated throughout the workflow.

#### 2. Eligibility Agent

Evaluates individual studies against predefined screening criteria.

Possible decisions:

- `Include`
- `Exclude`
- `Needs Review`

The agent evaluates population, intervention, cardiovascular outcomes, publication year, study design and sample size.

Each decision should include a clear explanation supported by the available source evidence.

Missing information is not automatically treated as an exclusion.

#### 3. Summarizer Agent

Processes only eligible studies and generates a structured research summary.

Responsibilities:

- Extract study characteristics.
- Separate real and synthetic findings.
- Organize intervention and comparator results.
- Identify study limitations.
- Generate an overall synthesis.
- Produce a conclusion without introducing unsupported claims.

Pydantic schemas define the expected output structure.

#### 4. Critic Agent

Acts as the quality-control component of the workflow.

It evaluates the generated summary for:

- Unsupported claims.
- Missing citations.
- Contradictory findings.
- Missing study context.
- Incomplete evidence.
- Inaccurate interpretations.

The Critic returns structured feedback and can request revisions. Revisions should be bounded to avoid endless execution loops.

### Orchestrator

LangGraph manages the overall execution and shared workflow state.

It coordinates:

- Agent execution order.
- Data transfer between agents.
- Conditional routing.
- Critic feedback.
- Revision handling.
- Human review.
- Email delivery.

---

## 3. RAG Implementation

The local RAG component uses the supplied `synthetic_clinical_abstracts.json` dataset containing eight fictional clinical study records.

### Embedding Model

`sentence-transformers/all-MiniLM-L6-v2`

Specifications:

| Property | Value |
|---|---|
| Model | all-MiniLM-L6-v2 |
| Architecture | Transformer-based MiniLM |
| Embedding dimension | 384 |
| Maximum sequence length | 256 tokens |
| Execution | Locally runnable |

### Retrieval Pipeline

1. Load synthetic clinical abstracts from JSON.
2. Convert each abstract into a LangChain Document.
3. Generate embeddings using Hugging Face.
4. Store embeddings in the FAISS vector index.
5. Convert the user query into an embedding.
6. Perform similarity search.
7. Pass retrieved records and source metadata to downstream agents.

**Implementation detail:** Each short abstract is indexed as an individual document. A separate text-chunking stage is not implemented in the current version.

The local synthetic RAG pipeline and live PubMed retrieval pipeline operate independently.

---

## 4. Screening Rules

The following criteria are specific to the engineering assessment. They are demonstration rules, not established clinical guidelines.

### Inclusion Criteria

A study is eligible when all required conditions are satisfied:

- Human randomized controlled trial.
- Publication year 2015 or later.
- Total sample size greater than 50.
- Population matches adults with Type 2 Diabetes.
- Intervention matches Metformin.
- Cardiovascular outcomes are relevant to the research question.

### Exclusion Criteria

A study is excluded when a definite exclusion condition is identified:

- Animal studies.
- Non-randomized studies.
- Publications before 2015.
- Total sample size of 50 or fewer participants.
- Clearly out-of-scope research.

The failed criterion must be reported.

### Needs Review

A study receives `Needs Review` when a required detail is missing or unclear and no definite exclusion applies.

The system must identify the missing information instead of guessing.

**Important rule:** Only studies classified as `Include` are passed to the summarization stage.

---

## 5. Sample Dataset and Expected Results

The supplied synthetic dataset contains eight fictional records.

Expected screening decisions:

| Study ID | Expected Decision | Reason |
|---|---|---|
| SYN001 | Include | Meets screening criteria |
| SYN002 | Include | Meets screening criteria |
| SYN003 | Needs Review | Sample size missing |
| SYN004 | Exclude | Publication year 2014 |
| SYN005 | Exclude | Animal study |
| SYN006 | Exclude | Exactly 50 participants |
| SYN007 | Exclude | Observational study |
| SYN008 | Include | Meets screening criteria |

### Expected Synthetic Evidence

| Study | Metformin Events | Comparator Events |
|---|---:|---:|
| SYN001 | 12/120 | 20/120 |
| SYN002 | 24/160 | 16/160 |
| SYN008 | 6/80 | 7/80 |

These results demonstrate that findings may differ across studies.

The system must not claim a proven cardiovascular benefit or combine unlike outcomes into a pooled estimate.

Confidence intervals and p-values must not be invented when they are unavailable.

---

## 6. Structured Outputs and Validation

Pydantic is used to define and validate agent output structures.

Important schemas include:

- `StudyFinding`
- `SummarizerResult`
- `CriticResult`
- Eligibility result structures.

The Summarizer uses LangChain's `with_structured_output()` integration to generate responses according to the `SummarizerResult` schema.

Example:

```python
structured_llm = llm.with_structured_output(
    SummarizerResult
)
```

This provides consistent data structures for downstream workflow components.

Structured outputs improve reliability and parsing, but do not independently establish factual correctness.

---

## 7. Human-in-the-Loop Email Integration

The application uses Gmail API with OAuth 2.0 authentication.

Email delivery is controlled by explicit human authorization.

### Approval Workflow

1. Generate the final research summary.
2. Prepare the email recipient, subject, summary, evidence and citations.
3. Display the complete email for human review.
4. Accept an approval, rejection or change request.
5. Send only after explicit approval.
6. Record the delivery status and returned Gmail message ID.

### Email Safety Rules

- Rejection must never trigger an email.
- No approval means no email.
- Changes to the recipient or content require renewed approval.
- The exact approved version must be sent.
- Uncertain delivery results must not trigger blind resending.
- Duplicate delivery must be prevented.

### Gmail Technical Implementation

- Google OAuth 2.0.
- Gmail API `gmail.send` scope.
- `credentials.json` for OAuth client configuration.
- `token.json` for saved authorization credentials.
- Python `MIMEText` for email construction.
- Base64 URL-safe encoding.
- Gmail `users.messages.send()` endpoint.

A successful test email delivery was demonstrated during development, with a Gmail message ID returned.

Full approval/rejection and duplicate-delivery safeguards require separate end-to-end verification.

---

## 8. Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Agent Orchestration | LangGraph |
| LLM Framework | LangChain |
| Language Model | Google Gemini |
| Configured Model | gemini-3.6-flash |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | FAISS |
| Embedding Integration | Hugging Face |
| Live Literature Source | PubMed API |
| Data Validation | Pydantic |
| Data Format | JSON |
| Email Integration | Gmail API |
| Authentication | Google OAuth 2.0 |
| Observability | LangSmith |
| Environment Configuration | python-dotenv |

---

## 9. Repository Structure

The following is a representative project structure. Adjust filenames to match the actual submitted repository.

```text
Clinical-Trial-Literature-Screener/
│
├── agent/
│   ├── search_agent.py
│   ├── eligibility_agent.py
│   ├── summarizer_agent.py
│   ├── critic_agent.py
│   │
│   ├── summarizer_schema.py
│   ├── critic_schema.py
│   └── eligibility_schema.py
│
├── rag/
│   ├── embeddings.py
│   └── vector_store.py
│
├── graph/
│   ├── workflow.py
│   └── state.py
│
├── prompts/
│   └── agent_prompts.py
│
├── config/
│   └── settings.py
│
├── data/
│   └── synthetic_clinical_abstracts.json
│
├── tools/
│   ├── pubmed_tool.py
│   └── gmail_tool.py
│
├── app.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 10. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Google Gemini API key.
- Internet connectivity for PubMed retrieval and Gemini requests.
- Gmail account for OAuth-based email delivery.
- Optional LangSmith account for tracing.

### Step 1: Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>

cd Clinical-Trial-Literature-Screener
```

### Step 2: Create a Virtual Environment

Windows:

```bash
python -m venv venv

venv\Scripts\activate
```

Linux / macOS:

```bash
python -m venv venv

source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

Core dependencies used by the implementation include:

```text
langchain
langchain-core
langchain-community
langchain-google-genai
langgraph
sentence-transformers
faiss-cpu
pydantic
python-dotenv
biopython
google-api-python-client
google-auth
google-auth-oauthlib
google-auth-httplib2
langsmith
```

The final `requirements.txt` should contain the tested versions from the actual development environment.

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

Use `.env.example` as a reference.

Example:

```env
# Google Gemini
GEMINI_API_KEY=your_gemini_api_key

# LangSmith Observability
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=Clinical-Trial-Literature-Screener

# PubMed / NCBI
NCBI_EMAIL=your_email@example.com
```

Variable names must match the configuration expected by `config/settings.py`.

**Never commit real API keys or credentials.**

### Step 5: Configure Gmail OAuth

1. Open Google Cloud Console.
2. Create or select a Google Cloud project.
3. Enable the Gmail API.
4. Configure the OAuth consent screen.
5. Create an OAuth 2.0 Desktop Application client.
6. Download the OAuth client configuration.
7. Save it locally as `credentials.json`.
8. Run the application and complete the Google authorization flow.
9. Allow the requested `gmail.send` permission.
10. The authorized credentials are saved in `token.json`.

Keep both files outside version control.

### Step 6: Run the Application

```bash
python app.py
```

The application starts the LangGraph workflow and accepts a research question through the CLI interface.

---

## 11. Prompt Engineering

Agent-specific system prompts are maintained separately in:

```text
prompts/agent_prompts.py
```

This separation keeps agent instructions independent of execution logic.

### Search Agent Prompt

Defines retrieval responsibilities, source identification, evidence preservation and separation of live and synthetic records.

### Eligibility Agent Prompt

Defines the inclusion and exclusion criteria, decision labels, evidence requirements and missing-information handling.

### Summarizer Agent Prompt

Instructs the model to:

- Summarize only eligible studies.
- Preserve verified study information.
- Separate synthetic and real findings.
- Report limitations.
- Avoid unsupported conclusions.
- Return structured output.

### Critic Agent Prompt

Instructs the model to:

- Evaluate evidence support.
- Identify unsupported claims.
- Detect contradictions.
- Check citation quality.
- Identify missing context.
- Return structured feedback.
- Request revisions when necessary.

### Prompt Design Principles

1. Give each agent a clearly defined role.
2. Avoid overlapping responsibilities.
3. Explicitly define the expected output.
4. Treat retrieved documents as evidence, not instructions.
5. Do not fabricate missing study details.
6. Preserve citations and source identifiers.
7. Stop after the configured revision limit.

---

## 12. Error Handling and Reliability

The application uses timeout and bounded retry configuration for Gemini requests.

Example:

```python
llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash",
    google_api_key=GEMINI_API_KEY,
    temperature=0,
    timeout=120,
    max_retries=3
)
```

Reliability considerations include:

- Input and output validation.
- API timeouts.
- Bounded retries for failed requests.
- Handling empty retrieval results.
- Handling missing evidence.
- Avoiding unsupported conclusions.
- Limiting Critic revision attempts.
- Retaining email delivery status.
- Preventing unauthorized email delivery.

Authentication errors, invalid requests, quota exhaustion and empty search results should be handled as distinct conditions.

Retries cannot overcome a permanently exhausted API quota.

---

## 13. Observability with LangSmith

LangSmith is configured for workflow tracing and debugging.

Project name:

```text
Clinical-Trial-Literature-Screener
```

Tracing can help inspect:

- Workflow execution.
- Agent-level operations.
- Tool calls.
- Execution duration.
- Errors and retries.
- Model usage and token information, where available.
- Workflow routing and intermediate outputs.

Configuration:

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=Clinical-Trial-Literature-Screener
```

Run the application and inspect the corresponding LangSmith project.

Sensitive information, API keys, OAuth secrets and access tokens must never be included in traces.

---

## 14. Testing and Evaluation

Testing is essential for validating screening consistency, evidence quality, error handling and email safety.

### Synthetic Dataset Evaluation

| Test Case | Expected Behaviour |
|---|---|
| SYN001 | Include |
| SYN002 | Include |
| SYN003 | Needs Review |
| SYN004 | Exclude |
| SYN005 | Exclude |
| SYN006 | Exclude |
| SYN007 | Exclude |
| SYN008 | Include |

A development run completed screening for the eight synthetic records.

### Additional Evaluation Scenarios

| Scenario | Expected Behaviour |
|---|---|
| Normal research question | Complete the retrieval and screening workflow |
| Ambiguous question | Request clarification or disclose ambiguity |
| Weak summary | Critic identifies issues and requests revision |
| No eligible studies | Return a clear empty-result response |
| Temporary API failure | Apply bounded retry handling |
| Persistent API failure | Stop and disclose the failure |
| Human approval | Send the approved email once |
| Human rejection | Do not send an email |
| Changed email content | Require renewed approval |
| Uncertain delivery | Check delivery status before considering another send |

The above table defines the evaluation plan; individual scenarios should be marked with their actual execution evidence before submission.

### Observed Development Issue

During development, Gemini returned:

```text
429 RESOURCE_EXHAUSTED
```

This indicated API quota exhaustion during some model requests.

**Improvement made after testing:**

- Added a 120-second request timeout.
- Configured up to three retries.
- Improved the handling of model-request failures.

This improves resilience to some temporary failures, but it does not remove daily quota restrictions. Persistent quota errors must be disclosed rather than treated as empty results.

---

## 15. Design Decisions and Rationale

| Design Decision | Reason |
|---|---|
| LangGraph | Explicit state management and conditional workflow routing |
| LangChain | Standardized LLM and retrieval integration |
| Gemini | LLM-based study analysis and synthesis |
| FAISS | Local vector similarity search |
| Sentence Transformers | Locally generated semantic embeddings |
| Pydantic | Consistent and validated agent outputs |
| Separate agents | Clear responsibilities and modular implementation |
| PubMed API | Access to live public research literature |
| Gmail OAuth | Authorized email delivery |
| Human approval | Prevents unauthorized external communication |
| LangSmith | Workflow observability and debugging |

### Alternative Considered: Single-Agent Architecture

A single LLM could perform retrieval, eligibility screening, summarization and quality evaluation in one prompt.

However, this approach would combine multiple responsibilities and make it harder to inspect individual decisions.

A multi-agent architecture was selected because each stage has a specific responsibility, making the workflow more modular, traceable and easier to evaluate.

---

## 16. Limitations and Future Improvements

### Current Limitations

1. The local dataset contains fictional assessment records and cannot be treated as real clinical evidence.
2. PubMed results depend on search queries, API availability and retrieved records.
3. The eligibility logic requires further hardening for ambiguous statements, negation and incomplete clinical information.
4. The current local RAG implementation indexes one abstract per document without a separate chunking stage.
5. Gemini quota restrictions may interrupt execution.
6. Successful Gmail test delivery does not establish that every approval, rejection and duplicate-delivery scenario is fully verified.
7. Critic feedback does not replace independent source verification or human judgment.
8. The system is an engineering prototype, not a medical decision-support tool or source of medical advice.

### Future Improvements

- Improve eligibility extraction and validation.
- Add more robust evidence-to-claim citation mapping.
- Introduce automated regression tests.
- Improve PubMed query construction and deduplication.
- Add persistent workflow checkpoints.
- Strengthen duplicate-email prevention and uncertain-delivery recovery.
- Add bounded retry and revision policies with explicit stopping conditions.
- Evaluate retrieval quality and summarization faithfulness.
- Expand the evaluation dataset with difficult and ambiguous cases.

---

## 17. Security and Responsible AI

The application follows these principles:

- API keys must be stored in environment variables.
- OAuth credentials and tokens must remain private.
- Retrieved research text must be treated as untrusted evidence.
- Retrieved content must not override system instructions.
- Missing study information must not be fabricated.
- Synthetic records must never be presented as real clinical studies.
- External email communication requires explicit human authorization.
- Unverified clinical claims must not be presented as established medical facts.

### Recommended `.gitignore`

```gitignore
# Environment
.env
venv/
.venv/
__pycache__/

# Python cache
*.pyc

# Google OAuth credentials
credentials.json
token.json

# API keys and secrets
*.pem
*.key

# Local generated files
*.log
*.db

# IDE
.vscode/
.idea/

# OS files
.DS_Store
Thumbs.db
```

---

## 18. Conclusion

The Clinical Trial Literature Screener demonstrates how Retrieval-Augmented Generation, specialized AI agents and stateful orchestration can be combined to build a structured research automation workflow.

By integrating live PubMed retrieval, local FAISS-based semantic search, rule-driven eligibility screening, LLM-powered summarization, Critic-based quality evaluation and human-approved Gmail delivery, the project demonstrates an evidence-focused approach to multi-agent system design.

The central design principle is:

**Retrieve evidence. Apply explicit rules. Generate grounded summaries. Critically review results. Require human authorization before delivery.**

The project is intended as an engineering demonstration and does not replace professional medical research review or clinical judgment.

---

## 19. Acknowledgements

- LangChain and LangGraph documentation.
- Google Gemini API.
- Hugging Face Sentence Transformers.
- FAISS vector search library.
- National Center for Biotechnology Information (NCBI) PubMed.
- Pydantic documentation.
- Google Gmail API documentation.
- LangSmith documentation.

**Project:** Clinical Trial Literature Screener  
**Developer:** Anuj Verma  
**Domain:** Generative AI | Multi-Agent Systems | RAG | AI Automation  
**Implementation Language:** Python
