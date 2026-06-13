"""holdem-bot — 홀덤 AI 대회용 봇 SDK.

봇 개발자는 decide(state) 함수 하나만 구현하면 된다:

    from holdem_bot import run_bot

    def decide(state):
        if state["to_call"] == 0:
            return {"action": "check"}
        return {"action": "call"}

    run_bot(decide)   # python my_bot.py <server> <token> <name>

연결/인증/하트비트/재접속/멀티게임/JSON 파싱은 SDK가 전담한다.
상대 프로파일링 등 상태가 필요하면 decide 바깥의 전역/클로저에 직접 보관하면 된다.
"""
from .selfcheck import selfcheck
from .validator import validate

__all__ = ["run_bot", "selfcheck", "validate"]


def run_bot(*args, **kwargs):
    """봇 실행. websockets는 이 시점에만 import되므로,
    selfcheck/validate는 websockets 설치 없이도 쓸 수 있다."""
    from .client import run_bot as _run_bot
    return _run_bot(*args, **kwargs)
