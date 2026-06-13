"""액션 검증 — 서버의 거부 규칙을 클라이언트에서 미러링한다.

서버(app/engine/game.py::_validate_action)와 동일한 규칙으로,
봇이 보내려는 액션이 거부될지 미리 알려준다. 실시간 경고와 오프라인
selfcheck 양쪽에서 같은 함수를 쓴다.
"""
from __future__ import annotations

VALID_ACTIONS = {"fold", "check", "call", "raise", "allin"}


def _my_current_bet(state: dict, my_name: str) -> int:
    for p in state.get("players", []):
        if p.get("name") == my_name:
            return int(p.get("bet", 0) or 0)
    return 0


def validate(state: dict, decision: dict, my_name: str) -> tuple[bool, str | None]:
    """(ok, reason_code) 반환. ok=True면 reason은 None.

    state: action_request 페이로드.
    decision: decide()가 반환한 {"action", "amount"?}.
    """
    action = decision.get("action")
    if action not in VALID_ACTIONS:
        return False, "unknown_action"

    to_call = int(state.get("to_call", 0) or 0)
    min_raise = int(state.get("min_raise", 0) or 0)
    my_stack = int(state.get("my_stack", 0) or 0)

    if action == "check" and to_call > 0:
        return False, "check_with_bet_pending"

    if action == "raise":
        raw = decision.get("amount")
        try:
            amount = int(raw)
        except (TypeError, ValueError):
            return False, "bad_amount"
        max_bet = _my_current_bet(state, my_name) + my_stack
        # 스택을 다 거는 레이즈는 서버가 allin으로 보정 → 허용
        if amount >= max_bet:
            return True, None
        if amount < min_raise:
            return False, "raise_below_min"

    return True, None


REASON_TEXT = {
    "unknown_action": "fold/check/call/raise/allin 중 하나여야 합니다",
    "check_with_bet_pending": "콜해야 할 베팅이 있어 check할 수 없습니다 (to_call > 0)",
    "raise_below_min": "레이즈 금액이 최소 레이즈(min_raise)보다 작습니다",
    "bad_amount": "raise에는 숫자 amount가 필요합니다",
}
