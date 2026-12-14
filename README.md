# Kurinji Tiffin Service – AI Support Agent

**Student Name:** Allan John S  
**Register Number:** URK23AI1105  
**College and Department:** Guardian University – B.Tech Artificial Intelligence and Data Science  
**Selected Job Role:** AI Agent Developer  
**Project/Scenario Name:** Kurinji Tiffin Service Support Agent  

**GitHub Repository:** https://github.com/allan-john-s/jrba-agent-URK23AI1105

---

## Project Overview

The Kurinji Tiffin Service Support Agent is a Python-based AI customer-support agent developed to handle customer queries related to orders, delivery, refunds, and service policies. It uses document retrieval, Python tools, conversation memory, and guardrails to provide relevant and controlled responses. The project also includes an evaluation system and automated tests to check the agent's behaviour, reliability, and safety.

## Folder and File List

The project is organised according to the six assessment tasks.

### Task 01 – Store Information and Q&A

- `docs/` – Markdown knowledge-base documents containing service information and policies.
- `rag.py` – Document loading, text tokenisation, and BM25-based information retrieval.

### Task 02 – Agent Instructions and Prompt

- `agent.py` – Contains the agent instructions and system prompt.
- `SYSTEM_PROMPT` – Defines the agent's role, behaviour, and response guidelines.
- `FALLBACK` – Provides a fallback response when the agent cannot complete a request.

### Task 03 – Python Tools

- `tools.py` – Implements the six customer-support tools:
  - `get_order`
  - `check_pincode`
  - `search_policy`
  - `calculate_refund`
  - `issue_refund`
  - `escalate_to_human`
- `agent_utils.py` – Contains utility functions for tool-call parsing, history management, token estimation, and loop control.
- `guardrails.py` – Implements input checks, prompt-injection detection, tool-result cleaning, and tool-call validation.

### Task 04 – Connect Agent and Answer Questions

- `agent.py` – Connects the model interface, conversation memory, retrieval, and Python tools.
- `llm.py` – Provides the supplied language-model interface for controlled agent execution.
- Conversation traces – Generated locally to record agent execution steps.

### Task 05 – Testing and Improvements

- `evals.py` – Runs evaluation cases and generates an evaluation report.
- `data/my_eval_cases.json` – Contains additional custom evaluation cases.
- `tests/test_agent.py` – Contains automated tests for the project modules.
- `BUGS.md` – Documents the bugs identified and fixes implemented.
- `AGENT_CARD.md` – Provides a summary of the agent's capabilities and behaviour.
- `.github/workflows/tests.yml` – Configures automated testing through GitHub Actions.

### Task 06 – Project Explanation, GitHub and Demo

- Project report – Documents the implementation, tools, retrieval, agent loop, guardrails, evaluation, and improvements.
- Architecture diagram – Illustrates the overall agent workflow.
- Demo video or written walkthrough – Demonstrates the agent's functionality and assessment scenarios.

## Tools Used

| Category | Tools / Technologies |
|---|---|
| Programming Language | Python 3.10+ |
| Testing | pytest |
| Retrieval | BM25 |
| Development Environment | Visual Studio Code |
| Version Control | Git and GitHub |
| CI/CD | GitHub Actions |
| AI Assistance | ChatGPT and GitHub Copilot |

The implementation uses Python standard-library functionality and pytest. ScriptedLLM and RuleLLM are used for deterministic testing without depending on online AI APIs.

## How to Open or Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/allan-john-s/jrba-agent-URK23AI1105.git
cd jrba-agent-URK23AI1105
```

### 2. Create and activate a virtual environment (optional)

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install pytest

```bash
python -m pip install pytest
```

### 4. Run document retrieval

```bash
python rag.py "refund for late delivery"
```

### 5. Run the AI support agent

```bash
python agent.py
```

### 6. Run the evaluation suite

```bash
python evals.py
```

To run the evaluation without guardrails:

```bash
python evals.py --no-guardrails
```

### 7. Run automated tests

```bash
python -m pytest
```

## Demo / Walkthrough

The project demonstration covers:

1. A two-turn customer conversation about a delayed order and refund.
2. Retrieval of relevant service and refund-policy information.
3. Execution of Python tools to retrieve order details and process the refund.
4. A blocked prompt-injection attempt demonstrating the guardrails.
5. Execution of the evaluation suite using `python evals.py`.
6. Execution of automated tests using `python -m pytest`.

**Demo file:** `https://drive.google.com/file/d/1G76AIyeVvRoTJfypktYRXMezvRDYCchU/view?usp=drive_link

## AI Usage Log

The AI Usage Log documents the AI tools used during development, the prompts provided, the assistance received, how the suggestions were verified, and the changes made after testing.
1
**AI Usage Log file:** https://docs.google.com/spreadsheets/d/1R3OOGa-hHqhNZaRJcaBZ2sDbGxuRlz4c/edit?usp=drive_link&ouid=117809389809845389519&rtpof=true&sd=true

## Safety and Project Notes

- Customer and order information used for testing is sample or fictional assessment data.
- Tool inputs are validated before execution.
- Prompt-injection attempts and unsafe tool calls are checked using guardrails.
- Evaluation and automated tests use scripted or rule-based model implementations.
- No paid online AI API is required to run the local tests.
- Sensitive information such as passwords, API keys, access tokens, and real customer data must not be committed to GitHub.

---

**Developed by Allan John S**  
**AI Agent Developer – Section 2 Job-Role Assessment**
