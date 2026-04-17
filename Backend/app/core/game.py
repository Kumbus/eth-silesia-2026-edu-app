_XP_THRESHOLDS = [100, 300, 600, 1000, 1500, 2100, 2800, 3600, 4500, 5500]


def xp_to_level(xp: float) -> int:
    level = 1
    for threshold in _XP_THRESHOLDS:
        if xp >= threshold:
            level += 1
        else:
            break
    return level
