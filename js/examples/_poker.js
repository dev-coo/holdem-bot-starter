// 예제 봇들이 공유하는 간단한 핸드 평가 헬퍼 (의사결정용, 마음껏 수정하세요).
const RANKS = '23456789TJQKA';

function rankVal(card) {
  return RANKS.indexOf(card[0]);
}

// 프리플롭 두 장의 대략적 강도 (0~10).
function preflopScore(cards) {
  if (!cards || cards.length < 2) return 0;
  const [a, b] = cards;
  const ra = rankVal(a), rb = rankVal(b);
  const hi = Math.max(ra, rb), lo = Math.min(ra, rb);
  const suited = a[1] === b[1];
  const pair = ra === rb;

  if (pair) return 4 + (hi / 12) * 6;
  let score = ((hi + lo) / 24) * 6;
  if (suited) score += 1.5;
  const gap = hi - lo;
  if (gap === 1) score += 1;
  else if (gap === 2) score += 0.5;
  if (hi === 12) score += 0.8;
  return Math.min(score, 9.5);
}

// M값 = 내 스택 / (SB+BB).
function mRatio(state) {
  const [sb, bb] = state.blind || [1, 2];
  return (state.my_stack || 0) / Math.max(1, sb + bb);
}

module.exports = { rankVal, preflopScore, mRatio };
