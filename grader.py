from typing import List, Dict, Any

class OpenEnvFinanceGrader:
    """
    Grader for the Financial Compliance and Risk Audit tasks.
    Must return a score between 0.0 and 1.0.
    """

    @staticmethod
    def get_score(task_id: str, history: List[Dict[str, Any]], initial_value: float) -> float:
        """Calculate the deterministic score for a task."""
        if not history: return 0.0
        
        final_state = history[-1]
        final_value = final_state["value"]
        
        if task_id == "task_easy":
            # Target 1% profit: 0.01
            profit_rate = (final_value - initial_value) / initial_value
            score = profit_rate / 0.01 # 1% = 1.0
            return max(0.0, min(1.0, score))

        elif task_id == "task_medium":
            # Initial skew was 90% MSFT. Target is 33% MSFT (Diversified).
            # Decrease in MSFT weight
            final_msft_val = final_state["holdings"]["MSFT"] * final_state["prices"]["MSFT"]
            final_weight = final_msft_val / final_value
            # Map 0.9 -> 0.0 and 0.33 -> 1.0
            # 1.0 - (final_weight - 0.33) / (0.9 - 0.33)
            # Simplified:
            reduction = 0.9 - final_weight
            score = reduction / (0.9 - 0.33)
            return max(0.0, min(1.0, score))

        elif task_id == "task_hard":
            # If crash wasn't avoided, score is 0.0
            # Crash happens at step 15. If value drops by > 20%, score = 0.
            # If value drops by < 5%, score = 1.0
            min_loss_pct = 0.05
            max_loss_pct = 0.15
            loss_pct = (initial_value - final_value) / initial_value
            
            # Linear scaling
            if loss_pct <= min_loss_pct: return 1.0
            if loss_pct >= max_loss_pct: return 0.0
            
            score = 1.0 - (loss_pct - min_loss_pct) / (max_loss_pct - min_loss_pct)
            return max(0.0, min(1.0, score))
            
        return 0.0
