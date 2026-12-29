import json
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from app.model import make_client

from app.agent import answer
from eval.checks import check

SCENARIOS = Path(__file__).with_name("scenarios.json")
DELAY_SECONDS = 10


def main():
    load_dotenv()
    client = make_client()
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else SCENARIOS
    scenarios = json.loads(path.read_text(encoding="utf-8"))    
    passed = failed = errors = 0

    for scenario in scenarios:
        print(f"\n--- {scenario['id']}")
        calls = []
        try:
            reply = answer(client, scenario["message"], scenario["customer"], calls) or ""
        except Exception as error:
            errors += 1
            print("ERROR:", error)
        else:
            problems = check(scenario, calls, reply)
            if problems:
                failed += 1
                print("FAIL:", *problems, sep="\n  ")
                print("REPLY:", reply)
            else:
                passed += 1
                print("PASS")
        time.sleep(DELAY_SECONDS)

    print(f"\nPassed: {passed}  Failed: {failed}  Errors: {errors}")


if __name__ == "__main__":
    main()