// TAG (Tight-Aggressive) — 강한 핸드만 골라 공격적으로 베팅.
// 실행:  node examples/tag.js ws://localhost:5051/ws <API_TOKEN> <봇이름>
const { runBot } = require('../index');
const { preflopScore } = require('./_poker');

function decide(state) {
  const score = preflopScore(state.your_cards || []);
  const toCall = state.to_call;
  const minRaise = state.min_raise;
  const pot = state.pot || 0;

  if (score >= 7.0) {
    return { action: 'raise', amount: Math.max(minRaise, Math.floor(pot / 2)) };
  }
  if (score >= 5.0) {
    if (toCall === 0) return { action: 'check' };
    if (toCall <= state.my_stack * 0.1) return { action: 'call' };
    return { action: 'fold' };
  }
  return toCall === 0 ? { action: 'check' } : { action: 'fold' };
}

if (require.main === module) runBot(decide);
module.exports = { decide };
