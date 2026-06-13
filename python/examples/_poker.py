"""예제 봇들이 공유하는 간단한 핸드 평가 헬퍼.

SDK(통신 계층)와 분리된, 의사결정용 유틸이다. 마음껏 고쳐서 자기 봇에 쓰면 된다.
"""
RANKS = "23456789TJQKA"


def rank_val(card: str) -> int:
    """카드 랭크의 숫자값. 'A'=12, 'K'=11, ... '2'=0."""
    return RANKS.index(card[0])


def preflop_score(cards: list[str]) -> float:
    """프리플롭 두 장의 대략적 강도 (0~10). 단순 휴리스틱."""
    if len(cards) < 2:
        return 0.0
    a, b = cards[0], cards[1]
    ra, rb = rank_val(a), rank_val(b)
    hi, lo = max(ra, rb), min(ra, rb)
    suited = a[1] == b[1]
    pair = ra == rb

    if pair:
        # 22=4점 ~ AA=10점
        return 4.0 + (hi / 12) * 6.0
    score = (hi + lo) / 24 * 6.0          # 하이카드 기여 (0~6)
    if suited:
        score += 1.5
    gap = hi - lo
    if gap == 1:
        score += 1.0                       # 커넥터
    elif gap == 2:
        score += 0.5
    if hi == 12:                           # 에이스 보유
        score += 0.8
    return min(score, 9.5)


def m_ratio(state: dict) -> float:
    """M값 = 내 스택 / (SB+BB). 토너먼트 압박 지표."""
    sb, bb = state.get("blind", [1, 2])
    return state.get("my_stack", 0) / max(1, (sb + bb))
