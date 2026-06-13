"""Push-or-Fold — M값 기반. 숏스택이 되면 강한 핸드로 올인, 아니면 보수적.

실행:  python examples/push.py ws://localhost:5051/ws <API_TOKEN> <봇이름>
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from holdem_bot import run_bot
from _poker import preflop_score, m_ratio


def decide(state):
    score = preflop_score(state.get("your_cards", []))
    to_call = state["to_call"]
    m = m_ratio(state)

    # 숏스택(M<10): 푸시오어폴드 — 적당히 강하면 올인
    if m < 10:
        if score >= 5.5:
            return {"action": "allin"}
        return {"action": "check"} if to_call == 0 else {"action": "fold"}

    # 여유 있으면: 프리미엄만 콜/체크, 나머지 폴드
    if score >= 7.0:
        return {"action": "call"} if to_call > 0 else {"action": "check"}
    return {"action": "check"} if to_call == 0 else {"action": "fold"}


if __name__ == "__main__":
    run_bot(decide)
