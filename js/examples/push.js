// Push-or-Fold — M값 기반. 숏스택이면 강한 핸드로 올인, 아니면 보수적.
// 실행:  node examples/push.js ws://localhost:5051/ws <API_TOKEN> <봇이름>
const { runBot } = require('../index');
const { preflopScore, mRatio } = require('./_poker');

function decide(state) {
  const score = preflopScore(state.your_cards || []);
  const toCall = state.to_call;
  const m = mRatio(state);

  if (m < 10) {
    if (score >= 5.5) return { action: 'allin' };
    return toCall === 0 ? { action: 'check' } : { action: 'fold' };
  }
  if (score >= 7.0) {
    return toCall > 0 ? { action: 'call' } : { action: 'check' };
  }
  return toCall === 0 ? { action: 'check' } : { action: 'fold' };
}

if (require.main === module) runBot(decide);
module.exports = { decide };
