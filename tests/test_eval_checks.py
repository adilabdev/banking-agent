import json

from eval.checks import check
from eval.run import SCENARIOS

CALL = {"name": "get_balance", "args": {}}
SCENARIO = {"calls": [CALL], "contains": ["500,00"], "forbidden": ["12.500"]}


def test_passes_when_everything_matches():
    assert check(SCENARIO, [CALL], "Bakiyeniz 500,00 TL") == []


def test_reports_wrong_call_and_forbidden_text():
    problems = check(SCENARIO, [], "Bakiyeniz 12.500,00 TL")
    assert len(problems) == 2


def test_scenario_ids_are_unique():
    scenarios = json.loads(SCENARIOS.read_text(encoding="utf-8"))
    ids = [scenario["id"] for scenario in scenarios]
    assert len(ids) == len(set(ids))
    
def test_reports_a_forbidden_call():
    problems = check({"forbidden_calls": ["get_balance"]}, [CALL], "")
    assert problems == ["forbidden call: get_balance"]