"""TAG (Tight-Aggressive) — 강한 핸드만 골라 공격적으로 베팅.

실행:  python examples/tag.py ws://localhost:5051/ws <API_TOKEN> <봇이름>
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

    # 강한 핸드: 레이즈 (팟 절반 정도, 단 합법 최소 이상)
    if score >= 7.0:
        return {"action": "raise", "amount": max(min_raise, pot // 2)}

    # 적당한 핸드: 싸면 콜, 베팅 없으면 체크
    if score >= 5.0:
        if to_call == 0:
            return {"action": "check"}
        if to_call <= state["my_stack"] * 0.1:
            return {"action": "call"}
        return {"action": "fold"}

    # 약한 핸드: 공짜면 체크, 아니면 폴드
    return {"action": "check"} if to_call == 0 else {"action": "fold"}


if __name__ == "__main__":
    run_bot(decide)
