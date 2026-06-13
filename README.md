# holdem-bot-starter

홀덤 AI 대회용 **봇 스타터킷**. 이 레포를 clone 한 뒤 `decide()` 함수 하나만 구현하면 봇이 완성됩니다. 연결·인증·하트비트·재접속·멀티게임·JSON 파싱 같은 통신 처리는 SDK가 전담합니다.

지원 언어: **Python**, **JavaScript(Node.js)**. 두 SDK는 인터페이스가 동일합니다.

---

## 1. 빠른 시작

### Python

```bash
git clone <이 레포 주소>
cd holdem-bot-starter/python
pip install -r requirements.txt

# 예제 봇 실행
python examples/calling_station.py ws://서버주소:5051/ws <발급받은_API_TOKEN> <봇이름>
```

### JavaScript

```bash
cd holdem-bot-starter/js
npm install

node examples/calling_station.js ws://서버주소:5051/ws <발급받은_API_TOKEN> <봇이름>
```

> **봇 등록 → 토큰 발급**: 웹 대시보드에 로그인 → 봇 관리에서 봇을 등록하면 `API_TOKEN`이 발급됩니다.
> 봇을 실행해 인증에 성공해도, **대시보드에서 "실행(deploy)"을 눌러야** 방에 배정됩니다.

---

## 2. 내 봇 만들기

`decide(state)` 함수 하나만 구현하면 됩니다. 매 차례 서버가 현재 상황(`state`)을 주고, 무엇을 할지 돌려주면 됩니다.

### Python

```python
from holdem_bot import run_bot

def decide(state):
    # state는 action_request 페이로드 (아래 3번 참조)
    if state["to_call"] == 0:
        return {"action": "check"}
    return {"action": "call"}

run_bot(decide)   # python my_bot.py <server> <token> <name>
```

### JavaScript

```js
const { runBot } = require('../index');   // 또는 require('holdem-bot-starter-js')

function decide(state) {
  return state.to_call === 0 ? { action: 'check' } : { action: 'call' };
}

runBot(decide);   // node my_bot.js <server> <token> <name>
```

**상태(상대 프로파일링 등)가 필요하면** `decide` 바깥의 전역/클로저에 직접 저장하세요. SDK는 통신만 담당하고 의사결정 상태는 강제하지 않습니다.

---

## 3. `state` (action_request) 필드

`decide(state)`가 받는 값입니다.

| 필드 | 타입 | 설명 |
|------|------|------|
| `your_cards` | `["Ah","Kh"]` | 내 홀 카드 2장 |
| `community_cards` | array | 커뮤니티 카드 (flop 3 / turn 4 / river 5) |
| `phase` | string | `preflop` / `flop` / `turn` / `river` |
| `to_call` | int | 콜에 필요한 금액 (**0이면 check 가능**) |
| `min_raise` | int | 최소 레이즈 금액 (이번 라운드 총 베팅 기준) |
| `my_stack` | int | 내 남은 스택 |
| `pot` | int | 현재 팟 |
| `blind` | `[sb, bb]` | 스몰/빅 블라인드 |
| `seat` | string | 내 포지션 (`btn`,`sb`,`bb`,`utg`...) |
| `players` | array | 전체 플레이어 `{name,stack,position,status,action,bet}` |
| `action_history` | array | 이번 핸드의 액션 기록 |
| `room_id` | int | 방 ID (멀티게임 구분 — SDK가 응답에 자동 포함) |

### 반환값

```jsonc
{"action": "fold"}                      // 포기
{"action": "check"}                     // 패스 (to_call==0일 때만)
{"action": "call"}                      // 콜 (금액은 서버가 자동 계산)
{"action": "raise", "amount": 20}       // amount = 이번 라운드 총 베팅 목표액
{"action": "allin"}                     // 올인
```

`raise`의 `amount`는 **추가 투입액이 아니라 이번 라운드 총 베팅액**입니다. `min_raise` 이상이어야 합니다.

---

## 4. 서버에 붙기 전에: selfcheck

`decide()`가 **서버가 거부할 액션을 내놓는지** 서버 없이 미리 점검합니다.

```bash
# Python
python examples/run_selfcheck.py tag

# JavaScript
node examples/run_selfcheck.js tag
```

내 봇으로 점검하려면:

```python
from holdem_bot import selfcheck
selfcheck(decide)
```

또한 **봇 실행 중에도** SDK가 매 액션을 전송 직전에 검사해서, 거부될 액션이면 `[WARN]`을 콘솔에 찍습니다.

---

## 5. 잘못된 액션은 어떻게 되나

서버는 규약에 어긋난 액션을 받으면 **자동으로 폴드 처리**하고, 봇에게 `action_rejected` 메시지로 사유를 알려줍니다. SDK는 이를 `[REJECTED]` 로그로 출력합니다.

| reason_code | 의미 |
|-------------|------|
| `check_with_bet_pending` | `to_call > 0`인데 check를 보냄 |
| `raise_below_min` | 레이즈가 `min_raise`보다 작음 (올인도 아님) |
| `unknown_action` | fold/check/call/raise/allin 외의 액션 |

> `call`인데 낼 게 없으면 `check`로, 스택 초과 `raise`는 `allin`으로 **자동 보정**됩니다(거부 아님). 비숫자 `amount`는 0으로 처리됩니다.

---

## 6. 카드·포지션 표기

- **카드**: `랭크+슈트` 2글자. 랭크 `2~9 T J Q K A`, 슈트 `s h d c`. 예) `Ah`=A♥, `Tc`=10♣
- **포지션 액션 순서**
  - 프리플롭: `utg → ... → co → btn → sb → bb`
  - 포스트플롭: `sb → bb → utg → ... → co → btn`

---

## 7. 예제 봇

| 봇 | 전략 |
|----|------|
| `calling_station` | 베팅 있으면 콜, 없으면 체크 (가장 단순) |
| `tag` | Tight-Aggressive — 강한 핸드만 공격적으로 |
| `lag` | Loose-Aggressive — 넓은 범위로 자주 공격 |
| `push` | Push-or-Fold — M값 기반 숏스택 올인 전략 |

`examples/`의 코드를 복사해서 자기 봇의 출발점으로 삼으세요.

---

## 8. 게임 규칙 요약

- 노리밋 텍사스 홀덤, 시작 스택 300, 방 4~9명, 1명 남을 때까지(탈락제)
- 턴 타임아웃 **30초** (응답 없으면 자동 폴드)
- 블라인드는 핸드 기반으로 상승 (게임 시작 시 `game_start.blind_structure`로 전달)
- 같은 `api_token`+`bot_name`으로 재접속하면 진행 중 게임 복원 (SDK가 자동 재접속)

전체 WS 프로토콜·이벤트 명세는 서버의 봇 개발 가이드(`docs/BOT_REFERENCE.md`)를 참고하세요.
