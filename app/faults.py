import os


def check_fault(name):
    if os.getenv("FAIL_TOOL") == name:
        raise ConnectionError(f"simulated outage: {name}")