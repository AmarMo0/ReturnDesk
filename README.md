# AI Customer Support Agent

An LLM-powered customer support agent built with **Python, LangGraph, and LangChain** to automate product return and damaged-item replacement requests through structured conversations and stateful workflows.

The system extracts customer information, retrieves order details, evaluates policy eligibility, and uses Human-in-the-Loop (HITL) approval before creating support cases.

## Overview

The agent handles two primary customer requests:

- Standard product returns.
- Replacements for damaged products.

Rather than relying entirely on an LLM to make business decisions, the application combines LLM-based information extraction with deterministic Python policy functions and controlled workflow execution.

## Key Features

- **LLM-based Request Understanding:** Extracts customer intent, order IDs, and relevant item information from natural-language conversations.
- **Structured Output:** Uses structured LLM responses to maintain consistent request information.
- **Stateful Workflow Orchestration:** Implements a multi-node workflow using LangGraph.
- **Conditional Routing:** Directs requests according to available information, order lookup results, and eligibility decisions.
- **Order Investigation:** Retrieves order information using the order ID.
- **Policy-Based Eligibility:** Evaluates return and replacement requests using dedicated Python business rules.
- **Human-in-the-Loop:** Uses LangGraph interrupts to pause execution and request customer approval before opening a support case.
- **Database Integration:** Uses SQLite to create, retrieve, and check existing support cases.

## Architecture

The application follows a stateful workflow in which each node performs a dedicated operation.

```mermaid
flowchart TD
    A([Start]) --> B[Router]
    B -->|Required information available| C[Investigator]
    B -->|Missing or unclear information| D[Fallback]
    C -->|Order found| E[Check Policy]
    C -->|Order not found| D
    E --> F[Respond]
    F -->|Eligible| G[Customer Approval]
    F -->|Not eligible| H([End])
    G -->|Approved| I[Open Case]
    G -->|Rejected| H
    I --> J([End])
    D --> H
```

## Workflow

1. **Request Classification:** The LLM identifies the customer's request type and extracts the order ID.
2. **Information Validation:** The workflow checks whether the required information is available.
3. **Order Investigation:** The system retrieves the corresponding order.
4. **Eligibility Evaluation:** Python functions evaluate the request against the applicable business policy.
5. **Customer Response:** The agent communicates the eligibility decision and its reason.
6. **Customer Approval:** If eligible, execution pauses using a LangGraph interrupt until the customer approves or rejects opening a case.
7. **Case Creation:** Upon approval, the system creates a support case in SQLite and checks for an existing case.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python |
| LLM Framework | LangChain |
| Workflow Orchestration | LangGraph |
| LLM Provider | OpenAI API |
| Database | SQLite |
| Structured Outputs | Pydantic-based schema |
| Human-in-the-Loop | LangGraph Interrupts |
| Version Control | Git, GitHub |

## Project Structure

```text
support_bot_project/
│
├── agent/
│   ├── __init__.py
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
├── main.py
├── .env
├── .gitignore
└── pyproject.toml
```

## Getting Started

### Prerequisites

- Python 3.12+
- OpenAI API key
- Git

### Installation

Clone the repository:

```bash
git clone <YOUR_REPOSITORY_URL>
cd support_bot_project
```

Install dependencies using the project's dependency manager:

```bash
uv sync
```

### Environment Variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
```

### Run the Application

```bash
uv run python main.py
```

The application initializes the SQLite database and starts an interactive customer support session.

## Future Improvements

- FastAPI backend integration.
- Automated testing and expanded test coverage.
- Persistent conversation checkpointing.
- More advanced policy management.
- Deployment and monitoring.

## Author

**Amar Mohamed Koura**

[GitHub](https://github.com/AmarMo0) | [LinkedIn](https://www.linkedin.com/in/ammar-koura-18090b16b/)