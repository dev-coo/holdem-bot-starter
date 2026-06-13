"""WebSocket 봇 클라이언트 — 연결/인증/하트비트/재접속/멀티게임을 전담한다.

봇 개발자는 decide(state) 함수 하나만 구현하면 된다. 나머지(연결 유지,
ping/pong, room_id 라우팅, 재접속, JSON 파싱, 잘못된 액션 경고)는 이 모듈이 처리한다.
"""
from __future__ import annotations

import asyncio
import json
import sys

import websockets

from .validator import validate, REASON_TEXT

RECONNECT_DELAY = 3.0


async def _run(decide, server: str, token: str, name: str, warn: bool) -> None:
    while True:
        try:
            async with websockets.connect(server) as ws:
                # 1) 인증
                await ws.send(json.dumps({
                    "type": "auth_bot", "api_token": token, "bot_name": name,
                }))
                auth = json.loads(await ws.recv())
                if auth.get("type") != "auth_ok":
                    print(f"[AUTH FAIL] {auth.get('reason', auth)}")
                    return
                print(f"[OK] '{name}' 인증 성공 — 대시보드에서 봇을 실행(deploy)하세요")

                # 2) 이벤트 루프
                async for raw in ws:
                    try:
                        msg = json.loads(raw)
                    except json.JSONDecodeError:
                        continue
                    t = msg.get("type")

                    if t == "ping":
                        await ws.send(json.dumps({"type": "pong"}))

                    elif t == "server_shutdown":
                        print(f"[SHUTDOWN] {msg.get('reason', '')}")
                        return

                    elif t == "action_request":
                        decision = decide(msg) or {"action": "fold"}
                        if warn:
                            ok, reason = validate(msg, decision, name)
                            if not ok:
                                print(f"[WARN] 서버가 거부할 액션: {decision} "
                                      f"→ {REASON_TEXT.get(reason, reason)}")
                        out = {
                            "type": "action",
                            "room_id": msg["room_id"],
                            "action": decision.get("action", "fold"),
                        }
                        if "amount" in decision:
                            out["amount"] = decision["amount"]
                        await ws.send(json.dumps(out))

                    elif t == "action_rejected":
                        print(f"[REJECTED] room {msg.get('room_id')} "
                              f"보낸값={msg.get('sent')} 사유={msg.get('reason')}")

            # async with 정상 종료 = 서버가 연결을 닫음
            return

        except (websockets.ConnectionClosed, OSError) as e:
            print(f"[RECONNECT] 연결 끊김 ({e}). {RECONNECT_DELAY}s 후 재접속...")
            await asyncio.sleep(RECONNECT_DELAY)
            continue


def run_bot(decide, server: str | None = None, token: str | None = None,
            name: str | None = None, warn: bool = True) -> None:
    """봇 실행. 인자를 생략하면 명령행 인자에서 읽는다.

    사용:  python my_bot.py ws://서버:5051/ws <API_TOKEN> <봇이름>

    decide(state) -> {"action": "fold"|"check"|"call"|"raise"|"allin", "amount"?: int}
    """
    server = server or (sys.argv[1] if len(sys.argv) > 1 else "ws://localhost:5051/ws")
    token = token or (sys.argv[2] if len(sys.argv) > 2 else "")
    name = name or (sys.argv[3] if len(sys.argv) > 3 else "my-bot")
    if not token:
        print("API 토큰이 필요합니다: python my_bot.py <server> <token> <name>")
        return
    try:
        asyncio.run(_run(decide, server, token, name, warn))
    except KeyboardInterrupt:
        print("\n종료합니다.")
