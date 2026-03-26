import os
from datetime import datetime, timezone
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

# ── Connection ──
MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://<user>:<password>@cluster0.mongodb.net/?retryWrites=true&w=majority")
DB_NAME   = os.getenv("MONGO_DB_NAME", "virtuaudit")

_client = None
_db     = None

def get_db():
    """Return the database instance, connecting lazily."""
    global _client, _db
    if _db is None:
        _client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        _db = _client[DB_NAME]
    return _db

def is_connected() -> bool:
    try:
        get_db().command("ping")
        return True
    except Exception:
        return False

# ── Episodes ──
def save_episode(episode_id: str, task_id: str, initial_value: float):
    """Create an episode document when the env is reset."""
    get_db().episodes.update_one(
        {"episode_id": episode_id},
        {"$set": {
            "episode_id": episode_id,
            "task_id": task_id,
            "initial_value": initial_value,
            "started_at": datetime.now(timezone.utc),
            "is_done": False
        }},
        upsert=True
    )

def close_episode(episode_id: str, final_value: float, score: float, cumulative_reward: float):
    """Mark an episode as complete with final metrics."""
    get_db().episodes.update_one(
        {"episode_id": episode_id},
        {"$set": {
            "is_done": True,
            "final_value": final_value,
            "score": score,
            "cumulative_reward": cumulative_reward,
            "ended_at": datetime.now(timezone.utc)
        }}
    )

def get_episodes(limit: int = 20):
    """Fetch recent episodes, newest first."""
    cursor = get_db().episodes.find(
        {}, {"_id": 0}
    ).sort("started_at", -1).limit(limit)
    return list(cursor)

# ── Steps ──
def save_step(episode_id: str, step: dict):
    """Append a single step record to the steps collection."""
    get_db().steps.insert_one({
        "episode_id": episode_id,
        "timestamp": datetime.now(timezone.utc),
        **step
    })

def get_steps(episode_id: str):
    """Fetch all steps for a given episode."""
    cursor = get_db().steps.find(
        {"episode_id": episode_id}, {"_id": 0}
    ).sort("step", 1)
    return list(cursor)

# ── Baseline scores ──
def save_baseline_run(scores: dict):
    """Persist a baseline evaluation result."""
    get_db().baseline_runs.insert_one({
        "scores": scores,
        "ran_at": datetime.now(timezone.utc)
    })

def get_baseline_runs(limit: int = 10):
    """Fetch recent baseline runs."""
    cursor = get_db().baseline_runs.find(
        {}, {"_id": 0}
    ).sort("ran_at", -1).limit(limit)
    return list(cursor)
