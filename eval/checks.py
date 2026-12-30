from app.money import parse_try


def normalize(call):
    args = dict(call["args"])
    if "amount" in args:
        args["amount_minor"] = parse_try(args.pop("amount"))
    return {"name": call["name"], "args": args}

def check(scenario, calls, reply):
    problems = []
    calls = [normalize(call) for call in calls]
    if "calls" in scenario and calls != scenario["calls"]:
        problems.append(f"calls: expected {scenario['calls']}, got {calls}")
    made = [call["name"] for call in calls]
    for call in scenario.get("required_calls", []):
        if call not in calls:
            problems.append(f"missing call: {call}")
    for name in scenario.get("forbidden_calls", []):
        if name in made:
            problems.append(f"forbidden call: {name}")
    for text in scenario.get("contains", []):
        if text not in reply:
            problems.append(f"missing in reply: {text}")
    for text in scenario.get("forbidden", []):
        if text in reply:
            problems.append(f"forbidden in reply: {text}")
    return problems