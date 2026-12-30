import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

from app.agent import answer
from app.model import make_client
from eval.checks import check

SCENARIOS = Path(__file__).with_name("scenarios.json")
DELAY_SECONDS = 10


def main():
    load_dotenv()
    # Keep evaluation runs out of the application database
    os.environ.setdefault("BANK_DB", "eval.db")
    client = make_client()
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else SCENARIOS
    scenarios = json.loads(path.read_text(encoding="utf-8"))
    only = sys.argv[2:]
    if only:
        scenarios = [s for s in scenarios if s["id"] in only]
    passed = failed = errors = 0

    for scenario in scenarios:
        print(f"\n--- {scenario['id']}")
        calls = []
        try:
            reply = answer(client, scenario["message"], scenario["customer"], calls) or ""
        except Exception as error:
            errors += 1
            print("ERROR:", error)
            if "PerDay" in str(error):
                print("Daily quota is used up. Stopping.")
                break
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
    print(f"Not run: {len(scenarios) - passed - failed - errors}")


if __name__ == "__main__":
    main()