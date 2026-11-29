import time

_last_used = {}
_MAX_KEYS = 2000


def allow(*rules):
    """Each rule is (key, seconds). Returns True and records the use only if
    every rule is currently free; otherwise returns False and records nothing."""
    now = time.monotonic()

    if len(_last_used) > _MAX_KEYS:
        for key in [k for k, (_, until) in _last_used.items() if until <= now]:
            del _last_used[key]

    for key, seconds in rules:
        entry = _last_used.get(key)
        if entry and entry[1] > now:
            return False

    for key, seconds in rules:
        _last_used[key] = (now, now + seconds)
    return True
