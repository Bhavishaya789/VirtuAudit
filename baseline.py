import os
import json
import requests
from typing import List, Dict, Any
from openai import OpenAI
from models import Action, Observation, TradeAction

# Reads OPENAI_API_KEY from environment as required by hackathon rules
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
BASE_URL = os.getenv("OPENENV_BASE_URL", "http://localhost:7860")

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

class LLMAgent:
    """
    Agent that uses the OpenAI API to determine actions based on observations.
    """
    def __init__(self, task_id="task_easy"):
        self.task_id = task_id

    def get_action(self, observation: Observation) -> Action:
        """Uses LLM to decide on the next action, falls back to rule-based."""
        prompt = f"""
You are a financial portfolio manager in a trading environment.
Current Task: {observation.task_id}
Cash: {observation.cash}
Holdings: {observation.holdings}
Prices: {observation.prices}
Step: {observation.step_count}

Actions available: BUY (1), SELL (2), HOLD (0) for AAPL, MSFT, GOOGL.
Respond with a JSON object: {{"actions": {{"AAPL": 0, "MSFT": 0, "GOOGL": 0}}, "amounts": {{"AAPL": 0.0, "MSFT": 0.0, "GOOGL": 0.0}}}}
Only output valid JSON.
"""
        try:
            if not client:
                return self._rule_based_fallback(observation)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            data = json.loads(response.choices[0].message.content)
            return Action(**data)
        except Exception:
            return self._rule_based_fallback(observation)

    def _rule_based_fallback(self, observation: Observation) -> Action:
        """Fallback rule-based logic to ensure baseline always runs."""
        if self.task_id == "task_easy":
            return Action(
                actions={"AAPL": TradeAction.BUY, "MSFT": TradeAction.HOLD, "GOOGL": TradeAction.HOLD},
                amounts={"AAPL": 1.0, "MSFT": 0.0, "GOOGL": 0.0}
            )
        elif self.task_id == "task_medium":
            return Action(
                actions={"MSFT": TradeAction.SELL, "AAPL": TradeAction.BUY, "GOOGL": TradeAction.BUY},
                amounts={"MSFT": 5.0, "AAPL": 5.0, "GOOGL": 5.0}
            )
        elif self.task_id == "task_hard":
            if observation.step_count < 15:
                return Action(
                    actions={"AAPL": TradeAction.SELL, "MSFT": TradeAction.SELL, "GOOGL": TradeAction.SELL},
                    amounts={"AAPL": 10.0, "MSFT": 10.0, "GOOGL": 10.0}
                )
            return Action(actions={}, amounts={})
        return Action(actions={}, amounts={})

def run_evaluation():
    """Main evaluation script for baseline scores."""
    tasks = ["task_easy", "task_medium", "task_hard"]
    final_scores = {}

    for task_id in tasks:
        agent = LLMAgent(task_id)
        # 1. Reset
        resp = requests.post(f"{BASE_URL}/reset?task_id={task_id}")
        data = resp.json()
        obs = Observation(**data)
        done = False
        
        while not done:
            # 2. Step
            action = agent.get_action(obs)
            step_resp = requests.post(f"{BASE_URL}/step", json=action.model_dump())
            step_data = step_resp.json()
            obs = Observation(**step_data["observation"])
            done = step_data["done"]
        
        # 3. Grade
        score_resp = requests.get(f"{BASE_URL}/grader")
        final_scores[task_id] = score_resp.json()["score"]

    return final_scores

if __name__ == "__main__":
    try:
        results = run_evaluation()
        print("\n--- BASELINE EVALUATION RESULTS ---")
        for tid, score in results.items():
            print(f"Task: {tid:12} | Score: {score:.4f}")
    except Exception as e:
        print(f"Error during baseline evaluation: {e}")

