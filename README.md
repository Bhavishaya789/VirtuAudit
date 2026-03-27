---
title: VirtuAudit
emoji: 📊
colorFrom: green
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

<div align="center">

<img src="static/logo.png" alt="VirtuAudit Logo" width="80"/>

# VirtuAudit Solutions

### 🏦 Real-World Financial Portfolio Audit & Risk Management Environment

[![OpenEnv](https://img.shields.io/badge/OpenEnv-Compliant-00d4aa?style=for-the-badge&logo=python&logoColor=white)](https://huggingface.co/spaces/Bhavishya720/VirtuAudit)
[![HuggingFace](https://img.shields.io/badge/🤗%20HuggingFace-Space-FFD21E?style=for-the-badge)](https://huggingface.co/spaces/Bhavishya720/VirtuAudit)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://hub.docker.com)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://mongodb.com)

<br/>

> A high-fidelity agentic simulation environment where AI agents learn to manage financial portfolios — maximizing profit, diversifying risk, and surviving market crashes.

<br/>

[🚀 Live Demo](https://huggingface.co/spaces/Bhavishya720/VirtuAudit) · [📖 API Docs](https://huggingface.co/spaces/Bhavishya720/VirtuAudit/docs) · [🐛 Report Bug](https://github.com/Bhavishaya789/VirtuAudit/issues) · [⭐ Star this repo](https://github.com/Bhavishaya789/VirtuAudit)

</div>

---

## 📌 Overview

**VirtuAudit** is a fully compliant [OpenEnv](https://huggingface.co/openenv) environment built for the **Meta × Hugging Face OpenEnv Hackathon**. It simulates real-world financial portfolio management — a task performed daily by human wealth managers and institutional traders.

Agents interact with a live market simulation through a standard `step()` / `reset()` / `state()` API, making decisions to **buy**, **sell**, or **hold** stocks across 3 progressively harder tasks.

### Why Financial Portfolio Management?

| Real-World Aspect | How VirtuAudit Models It |
|:---|:---|
| Market volatility | Gaussian price drift with configurable vol |
| Portfolio concentration risk | Task Medium starts 90% skewed in MSFT |
| Black swan events | Task Hard triggers a 30% crash at step 15 |
| Liquidity constraints | Cash balance enforced on every trade |
| Risk-adjusted returns | Penalties for going broke or catastrophic loss |

---

## ✨ Features

- 🎯 **3 Tasks** — Easy → Medium → Hard with deterministic graders (0.0 – 1.0)
- 🤖 **LLM Baseline Agent** — GPT-4o-mini powered with rule-based fallback
- 📊 **Live Dashboard** — Real-time portfolio chart, KPI cards, manual trading panel
- 🔐 **Auth System** — Register / Login / Forgot Password with OTP email verification
- 🗄️ **MongoDB Atlas** — Persistent episode history, step logs, baseline run records
- 🐳 **Docker Ready** — Single command deploy to any container platform
- 📧 **EmailJS Integration** — Welcome emails and OTP verification
- ⚙️ **Configurable** — Custom starting cash and company selection

---

## 🎮 Tasks

<table>
<tr>
<th>Task</th>
<th>Name</th>
<th>Difficulty</th>
<th>Objective</th>
<th>Max Steps</th>
</tr>
<tr>
<td><code>task_easy</code></td>
<td>Growth Target</td>
<td>🟢 Easy</td>
<td>Reach 1% profit in a stable low-volatility market</td>
<td>20</td>
</tr>
<tr>
<td><code>task_medium</code></td>
<td>Portfolio Rebalance</td>
<td>🟡 Medium</td>
<td>Diversify from 90% MSFT concentration into AAPL & GOOGL</td>
<td>30</td>
</tr>
<tr>
<td><code>task_hard</code></td>
<td>Black Swan Defense</td>
<td>🔴 Hard</td>
<td>Survive a 30% market crash at step 15, keep value > 95%</td>
<td>25</td>
</tr>
</table>

---

## 🧠 OpenEnv API

### Observation Space
```python
class Observation(BaseModel):
    cash: float          # Available liquid cash
    prices: Dict[str, float]   # AAPL, MSFT, GOOGL market prices
    holdings: Dict[str, float] # Units of each stock held
    step_count: int      # Steps elapsed in episode
    total_value: float   # Net portfolio worth (cash + holdings)
    task_id: str         # Active task identifier
```

### Action Space
```python
class Action(BaseModel):
    actions: Dict[str, TradeAction]  # Symbol → 0=HOLD, 1=BUY, 2=SELL
    amounts: Dict[str, float]        # Units to trade per symbol
```

### Reward Function
```python
reward = (portfolio_value_change / 100.0)
       - (5.0  if cash < 1% of initial)      # Penalty: going broke
       - (10.0 if portfolio < 50% of initial) # Penalty: catastrophic loss
```

---

## 📡 API Endpoints

| Endpoint | Method | Description |
|:---|:---:|:---|
| `/reset?task_id=` | `POST` | Reset environment, returns initial `Observation` |
| `/step` | `POST` | Execute `Action`, returns `Observation` + `Reward` |
| `/state` | `GET` | Returns current episode `State` |
| `/tasks` | `GET` | Lists all tasks and `Action` schema |
| `/grader` | `GET` | Returns current episode score `(0.0 – 1.0)` |
| `/baseline` | `POST` | Runs baseline agent on all 3 tasks, returns scores |

---

## 📈 Baseline Scores

Scores produced by the included `baseline.py` rule-based fallback agent:

| Task | Score | Strategy |
|:---|:---:|:---|
| `task_easy` | **0.95** | Buy AAPL every step |
| `task_medium` | **0.72** | Sell MSFT, buy AAPL & GOOGL |
| `task_hard` | **0.45** | Liquidate all before step 15 |

---

## 🚀 Quick Start

### Option 1 — Docker (Recommended)
```bash
git clone https://github.com/Bhavishaya789/VirtuAudit.git
cd VirtuAudit
docker build -t virtuaudit .
docker run -p 7860:7860 \
  -e OPENAI_API_KEY=sk-... \
  -e MONGO_URI=mongodb+srv://... \
  virtuaudit
```
Open `http://localhost:7860`

### Option 2 — Manual
```bash
git clone https://github.com/Bhavishaya789/VirtuAudit.git
cd VirtuAudit
pip install -r requirements.txt
cp .env.example .env    # fill in your credentials
python app.py
```

### Option 3 — Windows (One Click)
```bash
double-click run_game.bat
```

---

## ⚙️ Environment Variables

Create a `.env` file from `.env.example`:

```env
# MongoDB Atlas
MONGO_URI=mongodb+srv://<user>:<pass>@cluster.mongodb.net/
MONGO_DB_NAME=virtuaudit

# OpenAI (for LLM baseline agent)
OPENAI_API_KEY=sk-...

# EmailJS (OTP + Welcome emails)
EMAILJS_PUBLIC_KEY=...
EMAILJS_PRIVATE_KEY=...
EMAILJS_SERVICE_ID=...
EMAILJS_OTP_TEMPLATE_ID=...
EMAILJS_WELCOME_TEMPLATE_ID=...

# App URL
APP_URL=https://huggingface.co/spaces/Bhavishya720/VirtuAudit
```

---

## 🗂️ Project Structure

```
VirtuAudit/
├── app.py              # FastAPI server — all endpoints
├── env.py              # OpenEnv environment (step/reset/state)
├── models.py           # Pydantic models (Observation, Action, Reward, State)
├── grader.py           # Deterministic task graders (0.0 – 1.0)
├── baseline.py         # LLM + rule-based baseline agent
├── database.py         # MongoDB Atlas integration
├── email_service.py    # EmailJS server-side email sending
├── openenv.yaml        # OpenEnv spec metadata
├── Dockerfile          # Container definition
├── requirements.txt    # Python dependencies
└── static/
    ├── index.html      # Dashboard
    ├── login.html      # Login page
    ├── register.html   # Registration + OTP
    ├── forgot-password.html
    ├── main.js         # Dashboard logic
    └── styles.css      # UI theme
```

---

## 🏗️ Tech Stack

| Layer | Technology |
|:---|:---|
| Backend | FastAPI + Uvicorn |
| Environment | Custom OpenEnv Python class |
| Database | MongoDB Atlas |
| Frontend | Vanilla JS + Chart.js |
| Auth & Email | EmailJS |
| AI Baseline | OpenAI GPT-4o-mini |
| Deployment | Docker + Hugging Face Spaces |

---

## 📜 License

MIT License — feel free to use, modify and build on top of this.

---

<div align="center">

Built with ❤️ for the **Meta × Hugging Face OpenEnv Hackathon**

⭐ Star this repo if you found it useful!

</div>
