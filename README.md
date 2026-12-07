
# ReturnDesk — AI Customer Support Agent

An end-to-end AI-powered customer support application for **product returns** and **damaged-item replacements**, built with **LangGraph, LangChain, FastAPI, Streamlit, and SQLite**.

**The core design idea: the LLM understands the customer, but Python makes the decisions.**

ReturnDesk combines structured LLM outputs, stateful agent orchestration, deterministic business policies, human-in-the-loop approval, and database-backed case management within a modular application architecture.

## Application Demo

### Multi-Turn Conversation

The agent collects missing information through natural-language interaction while maintaining conversational context.

![Multi-Turn Conversation](docs/conversation.webp)

### Human-in-the-Loop Approval

The policy engine evaluates eligibility, and the workflow pauses until the customer explicitly approves or rejects support case creation.

![Human-in-the-Loop Approval](docs/confirmation.webp)

### Support Case Creation

After approval, the workflow resumes, creates a support case in SQLite, returns its unique case ID, and concludes the conversation.

![Support Case Creation](docs/case_created.webp)

### Duplicate-Case Prevention

Existing open support cases are retrieved instead of creating duplicate records during sequential requests.

![Duplicate-Case Prevention](docs/duplicate_case.webp)

---

## Why This Design?

| Engineering Challenge | ReturnDesk's Approach |
|---|---|
| Unreliable LLM business decisions | Eligibility is determined by deterministic, unit-tested Python functions rather than the LLM. |
| Unstructured customer input | Pydantic structured outputs extract customer intent, order ID, and item-usage status. |
| Sensitive operations require oversight | LangGraph interrupts pause execution until the customer explicitly approves case creation. |
| Repeated customer requests | SQLite-backed case lookup reuses existing open support cases. |
| Multi-turn conversations | Thread-based checkpointing preserves conversational context and workflow state. |
| Application maintainability | Presentation, API, orchestration, business logic, and data layers are separated. |
| Unpredictable LLM responses during testing | Mocked graph responses enable predictable API testing independently of live LLM calls. |

## Key Features

- **Agentic Workflow:** Seven-node LangGraph architecture with conditional routing and state management.
- **Structured Information Extraction:** LLM-powered extraction of customer intent, order identifiers, and product usage.
- **Deterministic Policy Engine:** Business decisions separated from natural-language reasoning.
- **Conversation Memory:** Independent conversation threads with state checkpointing.
- **Human-in-the-Loop:** Interrupt and resume mechanisms for controlled execution.
- **Database Integration:** SQLite-based support case creation and retrieval.
- **Duplicate-Case Prevention:** Retrieval of existing open support cases.
- **REST API:** FastAPI backend with Pydantic request validation.
- **Interactive Chat Interface:** Streamlit frontend with approval controls and conversation management.
- **CLI Interface:** Direct terminal-based interaction with the agent.
- **Automated Testing:** 23 confirmed passing tests covering business logic, routing, database operations, and API behavior.

---

## System Architecture

```mermaid
flowchart TD
    U[Customer] --> UI[Streamlit UI]
    UI -->|HTTP POST /chat| API[FastAPI Backend]
    CLI[CLI Interface] --> G[LangGraph Agent]
    API --> G
    G --> LLM[OpenAI API]
    G --> P[Deterministic Policy Engine]
    G --> M[In-Memory Checkpointer]
    G --> O[Sample Order Data]
    G --> DB[(SQLite Support Cases)]
```

### Architecture Layers

| Layer | Responsibility |
|---|---|
| Presentation | Streamlit interface and customer interaction |
| API | HTTP communication, request validation, and response handling |
| Orchestration | LangGraph execution, conditional routing, and state management |
| LLM | Structured information extraction and natural-language generation |
| Business Logic | Deterministic eligibility evaluation |
| Data | Support case storage and retrieval |

The architecture follows separation of concerns, allowing the interface, agent workflow, business rules, and database operations to be maintained independently.

---

## Agent Workflow

```mermaid
flowchart TD
    S([START]) --> R[Router: LLM Extraction]

    R -->|Supported request and order ID| I[Investigator: Order Lookup]
    R -->|Missing information or unsupported request| F[Fallback]

    I -->|Order found| P[Check Policy]
    I -->|Order not found| F

    P --> RS[Respond: Explain Decision]

    RS -->|Eligible| C{Confirm Case: Human Approval}
    RS -->|Not eligible or missing information| E([END])

    C -->|Approved| O[Open Case: SQLite]
    C -->|Rejected| E

    O --> E
    F --> E
```

### Workflow Nodes

| Node | Responsibility |
|---|---|
| `router` | Extracts request type, order ID, and item-usage status using structured LLM outputs. |
| `investigator` | Retrieves order information. |
| `check_policy` | Evaluates eligibility using deterministic Python functions. |
| `respond` | Generates a natural-language explanation of the policy decision. |
| `fallback` | Handles missing information, unsupported requests, and unsuccessful order lookups. |
| `confirm_case` | Interrupts execution and waits for customer approval. |
| `open_case` | Creates a new support case or retrieves an existing open case. |

Each conversation is identified by a `thread_id`. Information gathered during earlier turns remains available through LangGraph checkpointing.

---

## Business Policy Engine

ReturnDesk deliberately separates natural-language understanding from business decisions.

Eligibility is evaluated by deterministic Python functions in `agent/policy.py`, while the LLM generates a customer-friendly explanation of the resulting decision.

### Business Rules

| Request Type | Eligibility Rule |
|---|---|
| Standard Return | Within 30 days of delivery and the product must be unused. |
| Damaged-Item Replacement | Within 14 days of delivery. |
| Unknown Product Usage | The agent requests additional information. |
| Invalid Dates | The reported date cannot precede the delivery date. |
| Duplicate Request | An existing open case for the same order and request type is retrieved. |

### Policy Outcomes

- `eligible`
- `outside_window`
- `item_used`
- `usage_unknown`
- `invalid_dates`

The LLM receives the computed policy outcome rather than independently determining customer eligibility.

---

## Human-in-the-Loop Execution

Support case creation requires explicit customer approval through LangGraph's interrupt and resume mechanisms.

```mermaid
flowchart TD
    A[Eligible Request] --> B[Interrupt Workflow]
    B --> C{Customer Decision}

    C -->|Approve| D[Command resume=True]
    C -->|Reject| E[Command resume=False]

    D --> F[Create or Retrieve Support Case]
    E --> G[End Without Case Creation]

    F --> H[Return Case ID]
    H --> I[Close Conversation in UI]
    G --> I
```

When the backend returns an `awaiting_confirmation` status, the Streamlit interface displays **Approve** and **Reject** buttons.

Both decisions are processed through the same `/chat` endpoint without requiring an additional LLM call to interpret the explicit approval or rejection.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Agent Orchestration | LangGraph |
| LLM Integration | LangChain, OpenAI API |
| Structured Outputs | Pydantic |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| API Communication | REST API, Requests, JSON |
| Database | SQLite, SQL |
| State Management | LangGraph MemorySaver, Streamlit Session State |
| Automated Testing | pytest, FastAPI TestClient, HTTPX |
| Mocking | unittest.mock, pytest monkeypatch |
| Version Control | Git, GitHub |

---

## Project Structure

```text
ReturnDesk/
├── agent/
│   ├── case.py
│   ├── config.py
│   ├── graph.py
│   ├── nodes.py
│   ├── orders.py
│   ├── policy.py
│   ├── prompts.py
│   ├── routing.py
│   ├── schemas.py
│   └── state.py
│
├── tests/
│   ├── test_api.py
│   ├── test_case.py
│   ├── test_orders.py
│   ├── test_policy.py
│   ├── test_prompts.py
│   └── test_routing.py
│
├── docs/
│   ├── conversation.webp
│   ├── confirmation.webp
│   ├── case_created.webp
│   └── duplicate_case.webp
│
├── api.py
├── ui.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

### Application Entry Points

| File | Purpose |
|---|---|
| `api.py` | FastAPI backend and HTTP request handling |
| `ui.py` | Streamlit conversational interface |
| `main.py` | Command-line interface |
| `agent/graph.py` | LangGraph construction and compilation |
| `agent/nodes.py` | Agent workflow implementations |
| `agent/policy.py` | Deterministic business rules |
| `agent/case.py` | SQLite database operations |

---

## Getting Started

### Prerequisites

- Python 3.12 or a compatible version
- Git
- OpenAI API key

### 1. Clone the Repository

```bash
git clone https://github.com/AmarMo0/ReturnDesk.git
cd ReturnDesk
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

```env
OPENAI_API_KEY=your_api_key_here
```

Replace the placeholder with your actual OpenAI API key.

---

## Running the Application

### Start the FastAPI Backend

```bash
python -m uvicorn api:app
```

Interactive API documentation:

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Start the Streamlit Frontend

Open a second terminal, activate the virtual environment, and run:

```bash
python -m streamlit run ui.py
```

Application URL:

[http://localhost:8501](http://localhost:8501)

Both the backend and frontend must remain running while using the web application.

### Run the CLI

Alternatively, interact directly with the agent through the terminal:

```bash
python main.py
```

Both interfaces reuse the same underlying LangGraph workflow.

---

## Try It Out

ReturnDesk includes sample orders with delivery dates calculated relative to the current date.

| Order ID | Product | Delivered | Return | Damaged Replacement |
|---|---|---|---|---|
| `1009` | Fridge | 30 days ago | Eligible if unused | Outside replacement window |
| `1010` | Headphones | 4 days ago | Eligible if unused | Eligible |

### Example Conversation

```text
Customer: I want to return an item.

Agent: Could you please provide your order ID?

Customer: 1010

Agent: Has the product been used?

Customer: No, it has never been used.

Agent: Your headphones are eligible for a return.
       Would you like me to open a support case?

Customer: Approve

Agent: Your support case has been opened successfully.
       Your case ID is 2.

This conversation has ended.
```

Actual generated responses and case IDs may vary.

### Supported Scenarios

- Product returns within the eligible return window.
- Damaged-item replacement requests.
- Missing or invalid order identifiers.
- Used-product return rejection.
- Requests outside the eligibility window.
- Customer approval and rejection.
- Duplicate support case retrieval.
- Independent conversation sessions.

---

## API Reference

### POST `/chat`

Processes conversational messages and customer approval decisions.

**Request:**

```json
{
    "thread_id": "customer-1",
    "message": "I want to return order 1010"
}
```

**Example Response:**

```json
{
    "reply": "Has the product been used?",
    "status": "completed"
}
```

### Continue the Conversation

Use the same thread ID to preserve conversation context.

```json
{
    "thread_id": "customer-1",
    "message": "The product has never been used."
}
```

**Example Response:**

```json
{
    "reply": "Your order is eligible for a return. Would you like to open a support case?",
    "status": "awaiting_confirmation"
}
```

### Approve Case Creation

```json
{
    "thread_id": "customer-1",
    "message": "yes"
}
```

**Example Response:**

```json
{
    "reply": "Your support case has been opened successfully. Your case ID is 2.",
    "status": "case_resolved"
}
```

### Response Statuses

| Status | Description |
|---|---|
| `completed` | The current message has been processed. |
| `awaiting_confirmation` | Workflow execution is paused pending customer approval. |
| `case_resolved` | A new or existing support case has been returned. |
| `declined` | The customer rejected support case creation. |

Incoming requests are validated using Pydantic. Missing required fields or incompatible data types produce an HTTP `422` validation response.

Each independent conversation uses a unique thread ID.

---

## Automated Testing

The latest confirmed test run passed **23 automated tests**.

| Test Category | Tests Passed |
|---|---:|
| Order Lookup | 4 |
| Business Policy Evaluation | 7 |
| Prompt and Policy Consistency | 1 |
| Conditional Routing | 4 |
| Database Operations | 3 |
| API Validation and Mocked Communication | 4 |
| **Total** | **23** |

### Tested Behaviors

- Return and replacement eligibility boundaries.
- Used-product and unknown-usage handling.
- Invalid delivery and reporting dates.
- Conditional routing decisions.
- Order retrieval and input handling.
- Prompt and policy consistency.
- Support case creation and duplicate prevention.
- FastAPI request validation.
- Mocked LangGraph communication.

Database tests use isolated temporary SQLite databases. Mocked API tests verify backend behavior independently of live LLM calls.

### Run the Test Suite

```bash
python -m pytest -v
```

---

## Author

**Amar Mohamed Koura**

AI Engineering | Agentic AI | Generative AI | Machine Learning | Deep Learning

[GitHub](https://github.com/AmarMo0) | [LinkedIn](https://www.linkedin.com/in/ammar-koura-18090b16b/)
