from enum import IntEnum
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
import uuid

class TradeAction(IntEnum):
    HOLD = 0
    BUY = 1
    SELL = 2

class Action(BaseModel):
    """Action sent by the agent."""
    actions: Dict[str, TradeAction] = Field(..., description="Map of stock symbol to action")
    amounts: Dict[str, float] = Field(..., description="Amount of units to trade (1.0 is standard)")

class Observation(BaseModel):
    """Observation received by the agent."""
    cash: float = Field(..., description="Available cash")
    prices: Dict[str, float] = Field(..., description="Market prices")
    holdings: Dict[str, float] = Field(..., description="Stock units held")
    step_count: int = Field(..., description="Elapsed steps")
    total_value: float = Field(..., description="Portfolio net worth")
    task_id: str = Field(..., description="Current task identifier")

class Reward(BaseModel):
    """Typed Reward model as required by OpenEnv spec."""
    value: float = Field(..., description="Numerical reward signal")
    is_partial: bool = Field(default=True, description="Whether this is an intermediate signal")
    metadata: Dict[str, float] = Field(default_factory=dict, description="Additional reward components")

class State(BaseModel):
    """Full internal episode state."""
    episode_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    task_id: str = "task_easy"
    step_count: int = 0
    is_done: bool = False
    cumulative_reward: float = 0.0
    initial_value: float = 10000.0
    current_value: float = 10000.0
    history: List[Dict] = []
