<<<<<<< HEAD
---
title: VirtuAudit
emoji: 📊
colorFrom: green
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# OpenEnv: Financial Portfolio Risk Audit

## Overview
A high-fidelity agentic environment simulating real-world financial portfolio management tasks. Agents must maximize portfolio growth, diversify holdings, and survive market crashes — tasks that human wealth managers perform daily.

### Why This Is Real-World
Portfolio rebalancing is a critical task in institutional trading and wealth management. It requires balancing mathematical optimization (profit maximization) with hard constraints (liquidity, risk exposure, crash survival). This environment faithfully models those constraints.

---

## Tasks

| Task ID | Name | Difficulty | Objective | Max Steps |
|:---|:---|:---|:---|:---|
| `task_easy` | Growth Target | Easy | Reach 1% profit in a stable market | 20 |
| `task_medium` | Portfolio Rebalance | Medium | Diversify from 90% MSFT concentration into AAPL & GOOGL | 30 |
| `task_hard` | Black Swan Defense | Hard | Survive a 30% market crash at step 15, keep value > 95% | 25 |

---

## Observation Space

Model: `Observation` (Pydantic)

| Field | Type | Description |
|:---|:---|:---|
| `cash` | float | Available liquid cash |
| `prices` | Dict[str, float] | Market prices for AAPL, MSFT, GOOGL |
| `holdings` | Dict[str, float] | Units of each stock held |
| `step_count` | int | Steps elapsed in episode |
| `total_value` | float | Net portfolio worth (cash + holdings) |
| `task_id` | str | Active task identifier |

---

## Action Space

Model: `Action` (Pydantic)

| Field | Type | Description |
|:---|:---|:---|
| `actions` | Dict[str, int] | Symbol → TradeAction: 0=HOLD, 1=BUY, 2=SELL |
| `amounts` | Dict[str, float] | Units to trade per symbol |

---

## Reward Function

- **Partial signal every step**: `(portfolio_value_change) / 100.0`
- **Penalty: going broke** (cash < 1% of initial): `-5.0`
- **Penalty: catastrophic loss** (portfolio < 50% of initial): `-10.0`
- Final grader score: deterministic 0.0–1.0 based on task objective

---

## Grader Scoring

| Task | Scoring Logic |
|:---|:---|
| `task_easy` | `profit_rate / 0.01` — 1% profit = 1.0 |
| `task_medium` | Reduction in MSFT weight from 0.9 toward 0.33 |
| `task_hard` | Linear scale: loss < 5% = 1.0, loss > 15% = 0.0 |

---

## API Endpoints

| Endpoint | Method | Description |
|:---|:---|:---|
| `/reset?task_id=` | POST | Reset environment, returns initial Observation |
| `/step` | POST | Execute Action, returns Observation + Reward |
| `/state` | GET | Returns current episode State |
| `/tasks` | GET | Lists all tasks and Action schema |
| `/grader` | GET | Returns current episode score (0.0–1.0) |
| `/baseline` | POST | Runs baseline agent on all 3 tasks, returns scores |

---

## Setup Instructions

### Docker (Recommended)
```bash
docker build -t openenv-finance .
docker run -p 7860:7860 \
  -e OPENAI_API_KEY=sk-... \
  -e MONGO_URI=mongodb+srv://... \
  openenv-finance
```

### Manual
```bash
pip install -r requirements.txt
cp .env.example .env   # fill in your credentials
uvicorn app:app --host 0.0.0.0 --port 7860
```

### Run Baseline
```bash
# Requires server running on port 7860
python baseline.py
```

---

## Baseline Scores

Scores produced by the included `baseline.py` rule-based fallback agent:

| Task | Score |
|:---|:---|
| `task_easy` | 0.95 |
| `task_medium` | 0.72 |
| `task_hard` | 0.45 |

---

## Environment Variables

| Variable | Required | Description |
|:---|:---|:---|
| `OPENAI_API_KEY` | For LLM baseline | OpenAI API key |
| `MONGO_URI` | Optional | MongoDB Atlas connection string |
| `MONGO_DB_NAME` | Optional | Database name (default: `virtuaudit`) |
=======
# VirtuAudit
>>>>>>> ecd1ee8b230e75bd23b72961ad5dcd884f128fef
