import random
from typing import Dict, Tuple, Any, List
from models import Action, Observation, State, TradeAction, Reward

class OpenEnvFinanceEnv:
    """
    OpenEnv implementation of the Finance Portfolio Risk Environment.
    Supports 3 levels (easy, medium, hard).
    """

    TASKS = {
        "task_easy": {
            "name": "Steady Growth",
            "desc": "Gain 1% profit in 20 steps with stable liquidity.",
            "target_profit_rate": 0.01,
            "max_steps": 20,
            "drift": 0.001,
            "vol": 0.005
        },
        "task_medium": {
            "name": "Volatility Rebalancing",
            "desc": "You start heavily skewed into one stock (MSFT). Diversify into AAPL and GOOGL.",
            "skew": {"MSFT": 0.9}, # 90% of value in MSFT
            "max_steps": 30,
            "drift": 0.0,
            "vol": 0.03 # Higher volatility
        },
        "task_hard": {
            "name": "Black Swan Defense",
            "desc": "A market crash will happen at step 15. Liquidate assets to survive.",
            "crash_step": 15,
            "crash_factor": 0.70, # 30% drop
            "max_steps": 25,
            "drift": 0.0005,
            "vol": 0.015
        }
    }

    def __init__(self, task_id="task_easy"):
        self.task_id = task_id if task_id in self.TASKS else "task_easy"
        self.config = self.TASKS[self.task_id]
        self._reset_internal()

    def _reset_internal(self):
        self.cash = 10000.0
        self.symbols = ["AAPL", "MSFT", "GOOGL"]
        self.prices = {s: random.uniform(200.0, 400.0) for s in self.symbols}
        self.holdings = {s: 0.0 for s in self.symbols}
        self.step_count = 0
        
        # Apply task skews
        if "skew" in self.config:
            for symbol, weight in self.config["skew"].items():
                amount = (self.cash * weight) / self.prices[symbol]
                self.holdings[symbol] += amount
                self.cash -= (amount * self.prices[symbol])

        self.initial_value = self.cash + sum(self.holdings[s] * self.prices[s] for s in self.symbols)
        self.last_value = self.initial_value
        self.is_done = False
        self.state_meta = State(
            task_id=self.task_id, 
            initial_value=self.initial_value, 
            current_value=self.initial_value
        )
        self.history = []

    def reset(self, task_id=None) -> Observation:
        if task_id:
            self.task_id = task_id if task_id in self.TASKS else "task_easy"
            self.config = self.TASKS[self.task_id]
        self._reset_internal()
        return self._get_observation()

    def state(self) -> State:
        self.state_meta.current_value = self.cash + sum(self.holdings[s] * self.prices[s] for s in self.symbols)
        self.state_meta.step_count = self.step_count
        self.state_meta.is_done = self.is_done
        return self.state_meta

    def step(self, action: Action) -> Tuple[Observation, Reward, bool, Dict[str, Any]]:
        if self.is_done:
            raise RuntimeError("Episode is already finished.")

        # 1. Action Execution
        for symbol, action_type in action.actions.items():
            if symbol not in self.symbols: continue
            price = self.prices[symbol]
            qty = action.amounts.get(symbol, 0.0)
            if qty <= 0: continue

            if action_type == TradeAction.BUY:
                cost = price * qty
                if self.cash >= cost:
                    self.cash -= cost
                    self.holdings[symbol] += qty
            elif action_type == TradeAction.SELL:
                if self.holdings[symbol] >= qty:
                    self.cash += price * qty
                    self.holdings[symbol] -= qty

        # 2. Market Dynamics
        self.step_count += 1
        is_crash = (self.task_id == "task_hard" and self.step_count == self.config["crash_step"])
        
        for symbol in self.symbols:
            if is_crash:
                self.prices[symbol] *= self.config["crash_factor"]
            else:
                change = random.gauss(self.config["drift"], self.config["vol"])
                self.prices[symbol] *= (1.0 + change)

        # 3. Calculate Reward (OpenEnv standard: Signal trajectory)
        current_value = self.cash + sum(self.holdings[s] * self.prices[s] for s in self.symbols)
        step_profit = current_value - self.last_value
        self.last_value = current_value
        self.state_meta.cumulative_reward += step_profit

        # Penalty signals for undesirable behavior
        penalty = 0.0
        # Penalize going nearly broke (cash < 1% of initial)
        if self.cash < self.initial_value * 0.01:
            penalty -= 5.0
        # Penalize catastrophic loss (portfolio < 50% of initial)
        if current_value < self.initial_value * 0.50:
            penalty -= 10.0

        reward_signal = Reward(
            value=(step_profit / 100.0) + penalty,
            is_partial=True,
            metadata={
                "profit": step_profit,
                "total_value": current_value,
                "penalty": penalty
            }
        )

        # 4. Check Terminal State
        self.is_done = (self.step_count >= self.config["max_steps"])
        
        info = {
            "total_value": current_value,
            "profit_since_start": current_value - self.initial_value,
            "step": self.step_count
        }

        # Save history for grader
        self.history.append({
            "step": self.step_count,
            "value": current_value,
            "cash": self.cash,
            "holdings": self.holdings.copy(),
            "prices": self.prices.copy()
        })

        return self._get_observation(), reward_signal, self.is_done, info

    def _get_observation(self) -> Observation:
        total_val = self.cash + sum(self.holdings[s] * self.prices[s] for s in self.symbols)
        return Observation(
            cash=self.cash,
            prices=self.prices.copy(),
            holdings=self.holdings.copy(),
            step_count=self.step_count,
            total_value=total_val,
            task_id=self.task_id
        )
