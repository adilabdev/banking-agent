def format_try(minor):
    sign = "-" if minor < 0 else ""
    lira, kurus = divmod(abs(minor), 100)
    grouped = f"{lira:,}".replace(",", ".")
    return f"{sign}{grouped},{kurus:02d} TL"


def present(value, key=""):
    if isinstance(value, dict):
        return {k.removesuffix("_minor"): present(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [present(item, key) for item in value]
    if key.endswith("_minor"):
        return format_try(value)
    return value