# Kurinji Tiffin Service – AI Support Agent

**Student:** Allan John (`URK23AI1105`)  
**Assessment:** JRBA Section 2 – AI Agent Developer

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Commands

| Command | Purpose | Example |
| :--- | :--- | :--- |
| `rag.py` | Search KTS policy documents using BM25 | `python rag.py "refund for late delivery"` |
| `agent.py` | Run the support agent conversation and save `out/trace.jsonl` | `python agent.py --customer C106 "Where is my order KTS1013?"` |
| `evals.py` | Run evaluation test cases and save `out/eval_report.json` | `python evals.py` |
