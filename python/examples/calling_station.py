"""콜링 스테이션 — 가장 단순한 봇. 베팅이 있으면 콜, 없으면 체크.

실행:  python examples/calling_station.py ws://localhost:5051/ws <API_TOKEN> <봇이름>
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from holdem_bot import run_bot


def decide(state):
    if state["to_call"] == 0:
        return {"action": "check"}
    return {"action": "call"}


if __name__ == "__main__":
    run_bot(decide)
