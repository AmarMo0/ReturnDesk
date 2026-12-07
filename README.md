
# ReturnDesk — AI Customer Support Agent

ReturnDesk is an AI-powered customer support agent that handles product returns and damaged-item replacements, retrieves order information, evaluates eligibility based on business policies, and creates support cases with customer approval while preventing duplicate cases.

Built with **LangGraph, LangChain, OpenAI, FastAPI, Streamlit, and SQLite**.

**The core design idea: the LLM understands the customer, but Python makes the decisions.**

---

## Application Demo

### Multi-Turn Conversation

The agent collects missing information while maintaining context across conversation turns.

![Conversation](docs/conversation.webp)

### Human-in-the-Loop Approval

The policy engine evaluates eligibility, and the workflow pauses until the customer approves or rejects case creation.

![Human Approval](docs/confirmation.webp)

### Support Case Creation

After approval, the agent creates a support case in SQLite and returns its unique case ID.

![Case Creation](docs/case_created.webp)

### Duplicate-Case Prevention

Existing open support cases are retrieved instead of creating duplicate records during sequential requests.

![Duplicate Prevention](docs/duplicate_case.webp)

---

## Key Features

- **Natural-Language Understanding:** Extracts customer intent, order ID, and product usage through structured LLM outputs.
- **Agentic Workflow:** Seven-node LangGraph architecture with conditional routing.
- **Deterministic Policy Engine:** Evaluates eligibility independently of LLM decisions.
- **Conversation Memory:** Maintains context through thread-based checkpointing.
- **Human-in-the-Loop:** Pauses execution for explicit customer approval before case creation.
- **Database Integration:** Stores and retrieves support cases using SQLite.
- **Duplicate-Case Prevention:** Reuses existing open cases for the same order and request type.
- **REST API:** FastAPI backend with Pydantic request validation.
- **Interactive Interface:** Streamlit chat application with approval controls and conversation management.
- **Automated Testing:** 23 confirmed passing tests.

---

## Design Decisions

| Engineering Challenge | ReturnDesk's Approach |
|---|---|
| LLMs can hallucinate business decisions | Eligibility is determined by deterministic Python functions. The LLM explains the computed decision. |
| Customer input is unstructured | Pydantic structured outputs extract request type, order ID, and item-usage status. |
| State-changing operations require oversight | LangGraph interrupts pause execution until explicit customer approval. |
| Customers submit repeated requests | SQLite lookup retrieves existing open support cases. |
| Multi-turn conversations require context | State is checkpointed per thread ID using LangGraph. |
| Application maintainability | Presentation, API, orchestration, business logic, and data responsibilities are separated. |
| LLM responses are unpredictable during testing | Mocking enables predictable API tests independently of live LLM calls. |

---

## System Architecture

```mermaid
flowchart LR
    U[Customer] --> S[Streamlit UI]
    S -->|HTTP POST /chat| F[FastAPI]
    CLI[CLI] --> G[LangGraph Agent]
    F --> G
    G --> L[OpenAI LLM]
    G --> P[Policy Engine]
    G --> M[In-Memory Checkpointer]
    G --> D[(SQLite)]
    G --> O[Order Data]
```

The application separates the user interface, backend API, agent orchestration, business logic, and database operations into independent components.

---

## Agent Workflow

```mermaid
flowchart TD
    S([START]) --> R[Router]

    R -->|Supported request and order ID| I[Investigator]
    R -->|Missing information or unsupported request| F[Fallback]

    I -->|Order found| P[Check Policy]
    I -->|Order not found| F

    P --> RS[Respond]

    RS -->|Eligible| C{Confirm Case}
    RS -->|Otherwise| E([END])

    C -->|Approved| O[Open Case]
    C -->|Rejected| E

    O --> E
    F --> E
```

### How It Works

1. **Router:** Extracts structured information from the conversation using the LLM.
2. **Investigator:** Retrieves the customer's order information.
3. **Check Policy:** Evaluates eligibility using deterministic Python functions.
4. **Respond:** Generates a natural-language explanation of the policy decision.
5. **Fallback:** Handles missing information, unsupported requests, and unknown orders.
6. **Confirm Case:** Pauses execution using a LangGraph interrupt until the customer approves or rejects.
7. **Open Case:** Creates a support case or retrieves an existing open case from SQLite.

Conversation state is maintained per `thread_id`, preserving information collected during previous turns.

---

## Business Policies

The policy engine separates natural-language understanding from business decision-making.

| Request Type | Business Rule |
|---|---|
| Standard Return | Within 30 days of delivery and the product must be unused. |
| Damaged Replacement | Within 14 days of delivery. |
| Unknown Product Usage | Additional information is requested before determining return eligibility. |
| Invalid Dates | The reported date cannot precede the delivery date. |
| Duplicate Request | An existing open case for the same order and request type is returned. |

Eligible requests require explicit customer approval before a support case is created.

Approval and rejection are handled through LangGraph's interrupt and resume mechanisms without requiring an additional LLM call to interpret the customer's decision.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Agent Orchestration | LangGraph |
| LLM Integration | LangChain, OpenAI API |
| Structured Outputs | Pydantic |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| API Communication | REST API, Requests |
| Database | SQLite, SQL |
| State Management | LangGraph MemorySaver, Streamlit Session State |
| Testing | pytest, FastAPI TestClient, HTTPX |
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

---

## Getting Started

### Prerequisites

- Python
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

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS:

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

Replace the placeholder with your OpenAI API key.

---

## Running the Application

### Start the FastAPI Backend

```bash
python -m uvicorn api:app
```

Interactive API documentation:

http://127.0.0.1:8000/docs

### Start the Streamlit Frontend

Open a second terminal, activate the virtual environment, and run:

```bash
python -m streamlit run ui.py
```

Application URL:

http://localhost:8501

Both the backend and frontend must remain running while using the web application.

### Run the CLI

Alternatively, interact directly with the agent through the terminal:

```bash
python main.py
```

Both interfaces reuse the same underlying LangGraph workflow.

---

## Try It Out

The application includes sample orders with delivery dates calculated relative to the current date.

| Order ID | Product | Delivered | Standard Return | Damaged Replacement |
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
       Your case ID is 1.

This conversation has ended.
```

Actual generated responses and case IDs may vary.

---

## API Reference

### POST `/chat`

Processes customer messages and handles approval decisions.

**Request:**

```json
{
    "thread_id": "customer-1",
    "message": "I want to return order 1010. It has never been used."
}
```

**Example Response:**

```json
{
    "reply": "Your headphones are eligible for a return. Would you like me to open a support case?",
    "status": "awaiting_confirmation"
}
```

When confirmation is required, send `yes` or `no` using the same thread ID.

### Response Statuses

| Status | Description |
|---|---|
| `completed` | The current message has been processed. |
| `awaiting_confirmation` | The workflow is paused pending customer approval. |
| `case_resolved` | A new or existing support case has been returned. |
| `declined` | The customer rejected case creation. |

Incoming requests are validated using Pydantic. Missing required fields or incompatible data types return an HTTP `422` validation response.

Use a unique `thread_id` for each independent conversation.

---

## Automated Testing

The latest confirmed test run passed **23 automated tests**.

| Test Category | Tests |
|---|---:|
| Order Lookup | 4 |
| Business Policy Evaluation | 7 |
| Prompt and Policy Consistency | 1 |
| Conditional Routing | 4 |
| Database Operations | 3 |
| API Validation and Mocked Communication | 4 |
| **Total** | **23** |

The test suite verifies:

- Return and replacement eligibility boundaries.
- Used-product and unknown-usage handling.
- Invalid date handling.
- Conditional routing decisions.
- Order retrieval and input validation.
- Prompt and policy consistency.
- Support case creation and duplicate prevention.
- FastAPI request validation and mocked agent communication.

Database tests use isolated temporary SQLite databases, while mocked API tests verify backend behavior independently of live LLM calls.

### Run the Tests

```bash
python -m pytest -v
```

---

## Author

**Amar Mohamed Koura**

AI Engineering | Agentic AI | Generative AI 

[GitHub](https://github.com/AmarMo0) | [LinkedIn](https://www.linkedin.com/in/ammar-koura-18090b16b/)
