def check(scenario, calls, reply):
    problems = []
    if "calls" in scenario and calls != scenario["calls"]:
        problems.append(f"calls: expected {scenario['calls']}, got {calls}")
    for text in scenario.get("contains", []):
        if text not in reply:
            problems.append(f"missing in reply: {text}")
    for text in scenario.get("forbidden", []):
        if text in reply:
            problems.append(f"forbidden in reply: {text}")
    return problems