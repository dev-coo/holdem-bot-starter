// holdem-bot SDK 진입점.
// runBot은 lazy require — selfcheck/validate는 ws 설치 없이도 쓸 수 있다.
module.exports = {
  runBot: (...args) => require('./src/client').runBot(...args),
  selfcheck: require('./src/selfcheck').selfcheck,
  validate: require('./src/validator').validate,
};
