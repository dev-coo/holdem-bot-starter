// 콜링 스테이션 — 가장 단순한 봇. 베팅이 있으면 콜, 없으면 체크.
// 실행:  node examples/calling_station.js ws://localhost:5051/ws <API_TOKEN> <봇이름>
const { runBot } = require('../index');

function decide(state) {
  return state.to_call === 0 ? { action: 'check' } : { action: 'call' };
}

if (require.main === module) runBot(decide);
module.exports = { decide };
