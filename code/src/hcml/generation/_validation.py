from operator import index


def validate_steps(steps: int) -> int:
    if isinstance(steps, bool):
        raise ValueError("steps must be a positive integer.")
    try:
        count = index(steps)
    except TypeError as exc:
        raise ValueError("steps must be a positive integer.") from exc
    if count <= 0:
        raise ValueError("steps must be a positive integer.")
    return count
