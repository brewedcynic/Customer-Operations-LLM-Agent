# Customer Operations LLM Agent

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-005571?logo=fastapi)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.0.26-orange.svg)](https://github.com/langchain-ai/langgraph)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)

An autonomous, stateful customer operations support agent built with **LangGraph**, **OpenAI GPT-4o**, **PostgreSQL**, and **FastAPI**. Designed to execute multi-step refund workflows, real-time order lookups, account queries, and sentiment-driven human supervisor escalation.

---

## 🏗️ Architecture & Workflow

```mermaid
graph TD
    A[Customer Request] --> B[Sentiment Analysis Node]
    B -->|Frustrated/Angry| C[Human Escalation Node]
    B -->|Neutral/Positive| D[LangGraph Agent Node]
    D -->|Tool Call Needed| E[Tool Execution Module]
    E -->|PostgreSQL / REST APIs| D
    D -->|Final Response| F[Customer]
    C --> F
```

---

## 🚀 Key Features

1. **Autonomous Multi-Step Support Workflows:** Handles complex customer inquiries including order tracking, policy checks, and automated refunds without human intervention.
2. **Secure Tool-Calling & REST Integration:** Integrates with PostgreSQL and simulated external REST APIs to fetch real-time transaction data and trigger financial actions securely.
3. **Deterministic State Management:** Leverages `LangGraph` `StateGraph` for robust conversation state persistence and multi-turn reasoning.
4. **Sentiment-Driven Routing:** Automatically evaluates customer sentiment in real-time, routing frustrated or high-risk cases to human supervisors.
5. **Production-Ready FastAPI Backend:** Fully documented REST endpoints with automatic OpenAPI documentation and structured request validation.

---

## 🛠️ Tech Stack

- **Orchestration:** LangGraph, LangChain
- **LLM:** OpenAI GPT-4o
- **Backend Framework:** FastAPI, Uvicorn
- **Database & ORM:** PostgreSQL, SQLAlchemy, Pydantic
- **Containerization:** Docker & Docker Compose

---

## 📁 Project Structure

```
customer-operations-agent/
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI application & entry point
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── graph.py       # LangGraph StateGraph definition
│   │   ├── nodes.py       # Agent, tool, sentiment & escalation nodes
│   │   ├── state.py       # TypedDict AgentState schema
│   │   └── tools.py       # PostgreSQL-backed tool definitions
│   ├── database/
│   │   ├── __init__.py
│   │   ├── db.py          # SQLAlchemy engine & models (User, Order, Transaction)
│   │   └── seed.py        # Database seeder with mock customer data
├── tests/
│   ├── test_api.py        # Pytest test suite
├── .env.example
├── docker-compose.yml     # Local PostgreSQL container setup
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/customer-operations-llm-agent.git
cd customer-operations-llm-agent
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env` and add your OpenAI API key and database credentials:
```bash
cp .env.example .env
```

### 3. Start PostgreSQL via Docker Compose
```bash
docker-compose up -d
```

### 4. Install Dependencies
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install -r requirements.txt
```

### 5. Run the Application
```bash
uvicorn app.main:app --reload --port 8000
```

---

## 🧪 API Usage & Testing

You can access the interactive Swagger documentation at `http://localhost:8000/docs`.

### Example Request (`POST /chat`)
```json
{
  "message": "Can you check the status of my order ORD-5001 and process a refund?",
  "thread_id": "session-xyz-123"
}
```

### Example Response
```json
{
  "response": "I've checked order ORD-5001 for Wireless Noise-Canceling Headphones. It was delivered to 123 Tech Lane, San Francisco, CA. I have successfully processed your refund of $129.99. Is there anything else I can help you with?",
  "customer_sentiment": "neutral",
  "requires_human": "false",
  "thread_id": "session-xyz-123"
}
```

---

## 📄 License
This project is licensed under the MIT License.
