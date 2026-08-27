# ai-project-intelligence-analyst
n AI-native SaaS Proof of Concept demonstrating the separation of deterministic business logic (financials, risk) from AI reasoning (Groq/LLM, RAG, Agentic Tool-Calling). Built with FastAPI, React, and MySQL to serve as an educational reference for modern AI architecture.

# 🧠 AI Project Intelligence Analyst

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0+-005C84.svg)](https://www.mysql.com/)
[![Groq](https://img.shields.io/badge/AI-Groq_LLM-f55036.svg)](https://groq.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An **AI-native SaaS Proof of Concept** designed as an educational reference for students, researchers, and developers. This project demonstrates how to build an **AI Product Architect**-grade application by strictly separating deterministic business logic (financial calculations, risk scoring) from probabilistic AI reasoning (LLM interpretation, RAG, and Agentic Tool-Calling).

---

## 🎯 Why This Project Exists

Most AI tutorials build simple chatbots that hallucinate numbers. This project demonstrates the **correct enterprise architecture** for AI in B2B SaaS:
1. **Deterministic Math stays OUTSIDE the LLM:** Python/SQL calculates exact financials, margins, and risk scores.
2. **The LLM is an Intelligence Layer:** The AI receives structured, verified data and provides natural language reasoning, risk identification, and actionable recommendations.
3. **Agentic Tool-Calling:** The AI autonomously decides which database queries or analytics tools to invoke to answer complex user questions.
4. **Resilient Fallback Routing:** Includes production-grade error handling to gracefully manage LLM API deprecations or rate limits.

---

## 🏗️ Architecture Diagram

```text
┌─────────────────┐      ┌───────────────────────────────────────────────┐
│   React UI      │ ───> │             FastAPI Backend                   │
│ (Vite + Tailwind)│      │                                               │
└─────────────────┘      │  ┌─────────────┐  ┌─────────────────────────┐ │
                         │  │ Deterministic│  │      AI Agent Layer     │ │
                         │  │  Analytics   │  │                         │ │
                         │  │ (Financials, │──│ 1. Groq LLM (Reasoning) │ │
                         │  │  Risk, Fore.)│  │ 2. Tool Router          │ │
                         │  └─────────────┘  │ 3. RAG Retrieval        │ │
                         │                   └───────────┬─────────────┘ │
                         └───────────────────────────────┼───────────────┘
                                                         │

                  ┌──────────────────────────────────────┴────────────────┐
                  │                                                       │
          ┌───────▼───────┐                                       ┌───────▼───────┐
          │   MySQL 8.0   │                                       │ Local Vector  │
          │ (Projects,    │                                       │ Store (JSON)  │
          │  Costs, Tasks)│                                       │ (RAG Docs)    │
          └───────────────┘                                       └───────────────┘
✨ Key Features
One-Click AI Analysis: Generates executive briefings, financial health checks, and risk forecasts for any project.
Agentic Chat Copilot: Users can ask natural language questions (e.g., "Why is Project Alpha at risk?"), and the AI autonomously queries the database, calculates metrics, and synthesizes an answer.
Document RAG: Upload PDFs or text files (e.g., contracts, meeting notes) for semantic search and context-aware AI responses.
Deterministic Risk Engine: Calculates risk scores (0-100) based on budget consumption, schedule variance, and blocked tasks before the LLM ever sees the data.
Resilient AI Routing: Automatically falls back to alternative LLM models if the primary model is deprecated or unavailable.

🛠️ Tech Stack
Layer
Technology
Frontend
React 18, Vite, Tailwind CSS
Backend API
Python 3.11+, FastAPI, Uvicorn
Database
MySQL 8.0 (via pymysql and SQLAlchemy ORM)
AI / LLM
Groq API (OpenAI-compatible SDK), llama-3.1-70b / qwen-32b
RAG / Embeddings
sentence-transformers (local), LangChain Text Splitters
Deployment
Docker, Docker Compose
🚀 Installation & Setup
Prerequisites
Python 3.11+
Node.js 18+
MySQL 8.0 (or Docker)
A free Groq API Key
Option A: Docker (Recommended)
The fastest way to run the entire stack (Frontend, Backend, MySQL) locally.
Clone the repository:
   git clone https://github.com/YOUR_USERNAME/ai-project-intelligence-analyst.git
   cd ai-project-intelligence-analyst
Configure environment variables:
Start the application:
docker compose up --build
Access the app:
Frontend: http://localhost:3000
Backend API Docs: http://localhost:8000/docs
Option B: Local Development
1. Database Setup (MySQL)
CREATE DATABASE ai_project_analyst CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'appuser'@'localhost' IDENTIFIED BY 'apppass';
GRANT ALL PRIVILEGES ON ai_project_analyst.* TO 'appuser'@'localhost';
FLUSH PRIVILEGES;
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env: Set GROQ_API_KEY and DATABASE_URL

# Seed the database with sample projects
python -m app.database.seed

# Start the server
uvicorn app.main:app --reload --port 8000
cd frontend
npm install
npm run dev
# Open http://localhost:5173
🧪 How to Test the AI Capabilities
Deterministic Analysis: On the frontend, click "Analyze" on the "Solar Plant Alpha" project. Watch how the backend calculates exact financials and risk scores, then sends only those verified numbers to the LLM for the executive briefing.
Agentic Chat: Go to the AI Copilot tab and ask: "Which projects are currently at risk and why?" Observe the "Agent Trace" to see the LLM autonomously decide to call the list_projects and get_risk_assessment tools.
RAG Document Search: Upload the sample sample_contract.txt via the API (or build a simple upload UI), then ask the chat: "What are the liquidated damages for delayed equipment?"
🎓 Educational & Research Value
If you are studying AI architecture, pay special attention to these files:
backend/app/analytics/financial.py: Demonstrates why business math should never be delegated to an LLM.
backend/app/ai/tools.py: Shows how to define OpenAI-compatible function schemas for the LLM to interact with your database safely.
backend/app/ai/groq_client.py: Implements a resilient fallback mechanism to handle real-world API deprecations (a critical production skill).
backend/app/ai/agent.py: The core agentic loop that iterates between LLM reasoning and tool execution.
🤝 Contributing
This project is open-source and intended for educational purposes. Pull requests, bug reports, and architectural discussions are highly welcome!
Fork the repository
Create your feature branch (git checkout -b feature/amazing-ai-tool)
is intended for educational and research purposes. It is provided "as is" without warranty of any kind. See LICENSE for details.
Built with ❤️ to demonstrate modern, production-ready AI Product Architecture.
