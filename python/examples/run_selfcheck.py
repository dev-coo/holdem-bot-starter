"""선택한 예제 봇의 decide()를 서버 없이 점검한다.

실행:  python examples/run_selfcheck.py [tag|lag|push|calling_station]
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from holdem_bot import selfcheck

BOTS = {
    "calling_station": "calling_station",
    "tag": "tag",
    "lag": "lag",
    "push": "push",
}


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "tag"
    mod_name = BOTS.get(name)
    if not mod_name:
        print(f"알 수 없는 봇: {name}. 선택: {', '.join(BOTS)}")
        return
    mod = __import__(mod_name)
    ok = selfcheck(mod.decide)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
