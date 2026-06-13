"""오프라인 셀프체크 — 서버 없이 decide()를 점검한다.

내장된 대표 상황들에 decide()를 돌려, 서버가 거부할 액션을 내놓는지 미리 잡는다.
사용:
    from holdem_bot import selfcheck
    selfcheck(decide)
"""
from __future__ import annotations

from .validator import validate, REASON_TEXT


def _players(my_name: str, my_bet: int, my_stack: int) -> list[dict]:
    return [
        {"name": my_name, "stack": my_stack, "position": "btn",
         "status": "active", "action": None, "bet": my_bet},
        {"name": "opp", "stack": 300, "position": "bb",
         "status": "active", "action": None, "bet": max(my_bet, 2)},
    ]


# (이름, action_request 형태의 state)
SCENARIOS = [
    ("프리플롭 — 체크 가능 (to_call=0)", {
        "room_id": 1, "hand_number": 1, "phase": "preflop",
        "your_cards": ["Ah", "Kh"], "community_cards": [],
        "pot": 4, "my_stack": 298, "to_call": 0, "min_raise": 4,
        "blind": [1, 2], "seat": "bb", "players": _players("SELFCHECK", 2, 298),
        "action_history": [],
    }),
    ("프리플롭 — 콜 필요 (to_call=8)", {
        "room_id": 1, "hand_number": 1, "phase": "preflop",
        "your_cards": ["7c", "2d"], "community_cards": [],
        "pot": 14, "my_stack": 296, "to_call": 8, "min_raise": 16,
        "blind": [1, 2], "seat": "utg", "players": _players("SELFCHECK", 0, 296),
        "action_history": [],
    }),
    ("플롭 — 베팅 없음 (to_call=0)", {
        "room_id": 1, "hand_number": 3, "phase": "flop",
        "your_cards": ["Ah", "Kh"], "community_cards": ["2s", "7d", "Kc"],
        "pot": 24, "my_stack": 280, "to_call": 0, "min_raise": 4,
        "blind": [2, 4], "seat": "btn", "players": _players("SELFCHECK", 0, 280),
        "action_history": [],
    }),
    ("리버 — 큰 베팅에 직면 (to_call=120)", {
        "room_id": 1, "hand_number": 9, "phase": "river",
        "your_cards": ["Qd", "Qs"], "community_cards": ["2s", "7d", "Kc", "4h", "9d"],
        "pot": 300, "my_stack": 120, "to_call": 120, "min_raise": 240,
        "blind": [5, 10], "seat": "co", "players": _players("SELFCHECK", 0, 120),
        "action_history": [],
    }),
]


def selfcheck(decide, name: str = "SELFCHECK") -> bool:
    """모든 시나리오를 통과하면 True. 위반이 있으면 리포트 출력 후 False."""
    print("=" * 56)
    print("holdem-bot selfcheck — 서버 없이 decide() 점검")
    print("=" * 56)
    all_ok = True
    for label, state in SCENARIOS:
        try:
            decision = decide(state) or {"action": "fold"}
        except Exception as e:  # noqa: BLE001
            print(f"  [ERROR] {label}\n          decide() 예외: {e!r}")
            all_ok = False
            continue
        ok, reason = validate(state, decision, name)
        mark = "OK  " if ok else "FAIL"
        line = f"  [{mark}] {label} → {decision}"
        if not ok:
            line += f"\n          거부 사유: {REASON_TEXT.get(reason, reason)}"
            all_ok = False
        print(line)
    print("-" * 56)
    print("결과: 모든 시나리오 통과 ✅" if all_ok
          else "결과: 일부 시나리오에서 서버가 거부할 액션 발견 ❌")
    return all_ok
