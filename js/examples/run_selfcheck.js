// 선택한 예제 봇의 decide()를 서버 없이 점검한다.
// 실행:  node examples/run_selfcheck.js [tag|lag|push|calling_station]
const { selfcheck } = require('../index');

const name = process.argv[2] || 'tag';
const allowed = ['calling_station', 'tag', 'lag', 'push'];
if (!allowed.includes(name)) {
  console.log(`알 수 없는 봇: ${name}. 선택: ${allowed.join(', ')}`);
  process.exit(1);
}
const { decide } = require(`./${name}`);
const ok = selfcheck(decide);
process.exit(ok ? 0 : 1);
