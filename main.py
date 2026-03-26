import random
from env import OpenEnvFinanceEnv
from models import Action, TradeAction

def run_agent_demonstration():
    """
    Simulates a basic agent interacting with the OpenEnvFinanceEnv.
    Demonstrates reset(), step(), and state() APIs.
    """
    print("-" * 50)
    print("Welcome to OpenEnv: FinancePortfolio Management!")
    print("-" * 50)

    # 1. Initialize the Environment
    env = OpenEnvFinanceEnv(task_id="task_easy")

    # 2. Reset the Environment (OpenEnv Standard)
    observation = env.reset()
    print(f"Initial Observation: (Step {observation.step_count})")
    print(f"Cash: ${observation.cash:.2f}")
    print(f"Initial stock prices: {observation.prices}")
    print("-" * 30)

    # 3. Agent Learning Loop
    for _ in range(5): # Simulating 5 steps
        stock_to_trade = random.choice(env.symbols)
        action_type = random.choice([TradeAction.BUY, TradeAction.HOLD])
        
        # In a real-world scenario, the agent would calculate these actions based on its model.
        action = Action(
            actions={stock_to_trade: action_type},
            amounts={stock_to_trade: 5.0} # Buying 5 units
        )

        # Execute a Step (OpenEnv Standard)
        new_obs, reward, done, info = env.step(action)
        
        # Get Episode Metadata (OpenEnv Standard)
        curr_state = env.state()

        print(f"Step {new_obs.step_count}: Agent decided to {action_type.name} {stock_to_trade}.")
        print(f"  > Reward Signal: {reward.value:.4f}")
        print(f"  > Current Portfolio Value: ${info['total_value']:.2f}")
        print(f"  > Cumulative Profit: ${curr_state.cumulative_reward:.2f}")
        print(f"  > Holdings: {new_obs.holdings}")
        print("-" * 30)

    # Final summary using the state() metadata
    final_state = env.state()
    print("Final Episode Metadata (from state()):")
    print(f"  Final Step Count: {final_state.step_count}")
    print(f"  Total Portfolio Value: ${final_state.current_value:.2f}")
    print(f"  Net Profit: ${final_state.cumulative_reward:.2f}")
    print("-" * 50)

    input("\nDemonstration complete. Press Enter to exit...")


if __name__ == "__main__":
    run_agent_demonstration()
