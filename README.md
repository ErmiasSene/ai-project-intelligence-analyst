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
