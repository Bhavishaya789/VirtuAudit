from dotenv import load_dotenv
load_dotenv()

import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import Dict, Any
from env import OpenEnvFinanceEnv
from models import Action, Observation, State, Reward
from grader import OpenEnvFinanceGrader
import database as db
import email_service as mailer
import uvicorn

app = FastAPI(title="VirtuAudit Solutions - Financial Compliance Environment")

# Global environment instance
current_env = OpenEnvFinanceEnv(task_id="task_easy")

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def read_root():
    return RedirectResponse(url="/static/login.html")


@app.get("/tasks")
def get_tasks():
    return {
        "tasks": OpenEnvFinanceEnv.TASKS,
        "action_schema": Action.model_json_schema()
    }


@app.post("/reset")
def reset_env(task_id: str = "task_easy"):
    try:
        obs = current_env.reset(task_id=task_id)

        # Persist new episode to MongoDB
        try:
            db.save_episode(
                episode_id=current_env.state_meta.episode_id,
                task_id=task_id,
                initial_value=current_env.initial_value
            )
        except Exception as e:
            print(f"[DB] save_episode failed: {e}")

        return obs
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/step")
def step_env(action: Action):
    try:
        obs, reward, done, info = current_env.step(action)

        # Persist step to MongoDB
        try:
            step_record = current_env.history[-1]  # latest step already appended by env
            db.save_step(
                episode_id=current_env.state_meta.episode_id,
                step={**step_record, "reward": reward.value}
            )
        except Exception as e:
            print(f"[DB] save_step failed: {e}")

        # If episode ended, close it with final score
        if done:
            try:
                score = OpenEnvFinanceGrader.get_score(
                    current_env.task_id,
                    current_env.history,
                    current_env.initial_value
                )
                db.close_episode(
                    episode_id=current_env.state_meta.episode_id,
                    final_value=info["total_value"],
                    score=score,
                    cumulative_reward=current_env.state_meta.cumulative_reward
                )
            except Exception as e:
                print(f"[DB] close_episode failed: {e}")

        return {"observation": obs, "reward": reward, "done": done, "info": info}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/state")
def get_state():
    return current_env.state()


@app.get("/grader")
def get_grader_score():
    score = OpenEnvFinanceGrader.get_score(
        current_env.task_id,
        current_env.history,
        current_env.initial_value
    )
    return {"score": score, "is_done": current_env.is_done}


@app.post("/baseline")
async def run_baseline():
    try:
        import asyncio
        from baseline import run_evaluation
        # Run blocking evaluation in a thread pool to avoid blocking the event loop
        loop = asyncio.get_event_loop()
        scores = await loop.run_in_executor(None, run_evaluation)

        try:
            db.save_baseline_run(scores)
        except Exception as e:
            print(f"[DB] save_baseline_run failed: {e}")

        return scores
    except Exception as e:
        return {"error": str(e)}


# ── MongoDB history endpoints ──

@app.get("/history/episodes")
def get_episodes(limit: int = 20):
    """Return recent episodes from MongoDB."""
    try:
        return {"episodes": db.get_episodes(limit=limit)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/history/steps/{episode_id}")
def get_steps(episode_id: str):
    """Return all steps for a specific episode."""
    try:
        return {"steps": db.get_steps(episode_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/history/baseline")
def get_baseline_history(limit: int = 10):
    """Return recent baseline evaluation runs."""
    try:
        return {"runs": db.get_baseline_runs(limit=limit)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/db/status")
def db_status():
    """Check MongoDB Atlas connectivity."""
    connected = db.is_connected()
    return {"connected": connected, "db": db.DB_NAME}


@app.get("/config/email")
def email_config():
    """Serve EmailJS public config to frontend (private key never exposed)."""
    return {
        "public_key":        os.getenv("EMAILJS_PUBLIC_KEY"),
        "service_id":        os.getenv("EMAILJS_SERVICE_ID"),
        "otp_template_id":   os.getenv("EMAILJS_OTP_TEMPLATE_ID"),
        "welcome_template_id": os.getenv("EMAILJS_WELCOME_TEMPLATE_ID")
    }


# ── Email endpoints ──

class OtpRequest(BaseModel):
    email: str
    name: str
    otp: str

class WelcomeRequest(BaseModel):
    email: str
    name: str

@app.post("/email/send-otp")
def send_otp(req: OtpRequest):
    """Send OTP verification email via EmailJS (server-side, keys stay in .env)."""
    print(f"[Email] Sending OTP to {req.email}")
    ok = mailer.send_otp(req.email, req.name, req.otp)
    if not ok:
        raise HTTPException(status_code=500, detail="Failed to send OTP. Check server logs for EmailJS error details.")
    return {"sent": True}

@app.post("/email/send-welcome")
def send_welcome(req: WelcomeRequest):
    """Send welcome email to a newly registered user."""
    print(f"[Email] Sending welcome to {req.email}")
    ok = mailer.send_welcome(req.email, req.name)
    if not ok:
        raise HTTPException(status_code=500, detail="Failed to send welcome email. Check server logs.")
    return {"sent": True}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=7860)
