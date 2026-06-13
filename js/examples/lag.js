// LAG (Loose-Aggressive) — 넓은 범위로 자주 공격.
// 실행:  node examples/lag.js ws://localhost:5051/ws <API_TOKEN> <봇이름>
const { runBot } = require('../index');
const { preflopScore } = require('./_poker');

function decide(state) {
  const score = preflopScore(state.your_cards || []);
  const toCall = state.to_call;
  const minRaise = state.min_raise;
  const pot = state.pot || 0;
  const myStack = state.my_stack;

  if (score >= 4.5) {
    return { action: 'raise', amount: Math.max(minRaise, Math.floor(pot * 0.7)) };
  }
  if (toCall === 0) return { action: 'check' };
  if (toCall <= myStack * 0.2) return { action: 'call' };
  return { action: 'fold' };
}

if (require.main === module) runBot(decide);
module.exports = { decide };
