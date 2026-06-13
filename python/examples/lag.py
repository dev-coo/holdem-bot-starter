"""LAG (Loose-Aggressive) — 넓은 범위로 자주 공격. 블러프 빈도 높음.

실행:  python examples/lag.py ws://localhost:5051/ws <API_TOKEN> <봇이름>
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from holdem_bot import run_bot
from _poker import preflop_score


def decide(state):
    score = preflop_score(state.get("your_cards", []))
    to_call = state["to_call"]
    min_raise = state["min_raise"]
    pot = state.get("pot", 0)
    my_stack = state["my_stack"]

    # 넓은 범위로 레이즈 (TAG보다 기준이 낮음)
    if score >= 4.5:
        return {"action": "raise", "amount": max(min_raise, int(pot * 0.7))}

    # 중하위 핸드도 싸면 따라간다
    if to_call == 0:
        return {"action": "check"}
    if to_call <= my_stack * 0.2:
        return {"action": "call"}
    return {"action": "fold"}


if __name__ == "__main__":
    run_bot(decide)
