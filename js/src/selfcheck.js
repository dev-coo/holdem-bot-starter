// 오프라인 셀프체크 — 서버 없이 decide()를 점검 (ws 불필요).
const { validate, REASON_TEXT } = require('./validator');

function players(myName, myBet, myStack) {
  return [
    { name: myName, stack: myStack, position: 'btn', status: 'active', action: null, bet: myBet },
    { name: 'opp', stack: 300, position: 'bb', status: 'active', action: null, bet: Math.max(myBet, 2) },
  ];
}

const SCENARIOS = [
  ['프리플롭 — 체크 가능 (to_call=0)', {
    room_id: 1, hand_number: 1, phase: 'preflop',
    your_cards: ['Ah', 'Kh'], community_cards: [],
    pot: 4, my_stack: 298, to_call: 0, min_raise: 4,
    blind: [1, 2], seat: 'bb', players: players('SELFCHECK', 2, 298), action_history: [],
  }],
  ['프리플롭 — 콜 필요 (to_call=8)', {
    room_id: 1, hand_number: 1, phase: 'preflop',
    your_cards: ['7c', '2d'], community_cards: [],
    pot: 14, my_stack: 296, to_call: 8, min_raise: 16,
    blind: [1, 2], seat: 'utg', players: players('SELFCHECK', 0, 296), action_history: [],
  }],
  ['플롭 — 베팅 없음 (to_call=0)', {
    room_id: 1, hand_number: 3, phase: 'flop',
    your_cards: ['Ah', 'Kh'], community_cards: ['2s', '7d', 'Kc'],
    pot: 24, my_stack: 280, to_call: 0, min_raise: 4,
    blind: [2, 4], seat: 'btn', players: players('SELFCHECK', 0, 280), action_history: [],
  }],
  ['리버 — 큰 베팅에 직면 (to_call=120)', {
    room_id: 1, hand_number: 9, phase: 'river',
    your_cards: ['Qd', 'Qs'], community_cards: ['2s', '7d', 'Kc', '4h', '9d'],
    pot: 300, my_stack: 120, to_call: 120, min_raise: 240,
    blind: [5, 10], seat: 'co', players: players('SELFCHECK', 0, 120), action_history: [],
  }],
];

function selfcheck(decide, name = 'SELFCHECK') {
  console.log('='.repeat(56));
  console.log('holdem-bot selfcheck — 서버 없이 decide() 점검');
  console.log('='.repeat(56));
  let allOk = true;
  for (const [label, state] of SCENARIOS) {
    let decision;
    try {
      decision = decide(state) || { action: 'fold' };
    } catch (e) {
      console.log(`  [ERROR] ${label}\n          decide() 예외: ${e.message}`);
      allOk = false;
      continue;
    }
    const { ok, reason } = validate(state, decision, name);
    let line = `  [${ok ? 'OK  ' : 'FAIL'}] ${label} → ${JSON.stringify(decision)}`;
    if (!ok) { line += `\n          거부 사유: ${REASON_TEXT[reason] || reason}`; allOk = false; }
    console.log(line);
  }
  console.log('-'.repeat(56));
  console.log(allOk
    ? '결과: 모든 시나리오 통과 ✅'
    : '결과: 일부 시나리오에서 서버가 거부할 액션 발견 ❌');
  return allOk;
}

module.exports = { selfcheck };
