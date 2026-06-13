// 액션 검증 — 서버의 거부 규칙을 클라이언트에서 미러링.
// 서버(app/engine/game.py::_validate_action)와 동일한 규칙.

const VALID_ACTIONS = new Set(['fold', 'check', 'call', 'raise', 'allin']);

function myCurrentBet(state, myName) {
  for (const p of state.players || []) {
    if (p.name === myName) return parseInt(p.bet || 0, 10) || 0;
  }
  return 0;
}

// (state, decision, myName) -> { ok: boolean, reason: string|null }
function validate(state, decision, myName) {
  const action = decision.action;
  if (!VALID_ACTIONS.has(action)) return { ok: false, reason: 'unknown_action' };

  const toCall = parseInt(state.to_call || 0, 10) || 0;
  const minRaise = parseInt(state.min_raise || 0, 10) || 0;
  const myStack = parseInt(state.my_stack || 0, 10) || 0;

  if (action === 'check' && toCall > 0) {
    return { ok: false, reason: 'check_with_bet_pending' };
  }

  if (action === 'raise') {
    const amount = parseInt(decision.amount, 10);
    if (Number.isNaN(amount)) return { ok: false, reason: 'bad_amount' };
    const maxBet = myCurrentBet(state, myName) + myStack;
    if (amount >= maxBet) return { ok: true, reason: null }; // 서버가 allin 보정
    if (amount < minRaise) return { ok: false, reason: 'raise_below_min' };
  }

  return { ok: true, reason: null };
}

const REASON_TEXT = {
  unknown_action: 'fold/check/call/raise/allin 중 하나여야 합니다',
  check_with_bet_pending: '콜해야 할 베팅이 있어 check할 수 없습니다 (to_call > 0)',
  raise_below_min: '레이즈 금액이 최소 레이즈(min_raise)보다 작습니다',
  bad_amount: 'raise에는 숫자 amount가 필요합니다',
};

module.exports = { validate, REASON_TEXT };
