# game_logic.py
import time
import random

def get_difficulty(round_num):
    if round_num <= 3: return "easy"
    elif round_num <= 7: return "medium"
    else: return "hard"

def get_initial_time(round_num, forced_mode=None):
    diff = forced_mode if forced_mode in ("easy", "medium", "hard") else get_difficulty(round_num)
    return {"easy": 5.0, "medium": 3.0, "hard": 2.0}[diff]

def get_extra_time_per_mistake(round_num, forced_mode=None):
    diff = forced_mode if forced_mode in ("easy", "medium", "hard") else get_difficulty(round_num)
    return {"easy": 5.0, "medium": 3.0, "hard": 2.0}[diff]

def get_base_points(round_num, forced_mode=None):
    diff = forced_mode if forced_mode in ("easy", "medium", "hard") else get_difficulty(round_num)
    return {"easy": 80, "medium": 100, "hard": 120}[diff]

def calc_points(round_num, initial_time, current_time, forced_mode=None):
    base = get_base_points(round_num, forced_mode)
    ratio = initial_time / max(current_time, initial_time)
    points = int(base * ratio)
    return max(20, points)

def generate_round(songs_pool, round_num, starter_team, forced_mode=None):
    if not songs_pool:
        return {"error": "מאגר ריק"}, songs_pool
    correct_song = songs_pool.pop(random.randint(0, len(songs_pool)-1))  # רנדום אמיתי + לא חוזר
    candidates = [s for s in songs_pool if s["id"] != correct_song["id"]]

    options = [correct_song]
    names_seen = {correct_song["name"].lower()}

    i = 0
    while len(options) < 10 and i < len(candidates):
        cand = candidates[i]
        if cand["name"].lower() not in names_seen and cand["id"] not in [o["id"] for o in options]:
            options.append(cand)
            names_seen.add(cand["name"].lower())
        i += 1

    random.shuffle(options)
    initial_time = get_initial_time(round_num, forced_mode)

    round_data = {
        "correct_song": correct_song,
        "options": options,
        "initial_time": initial_time,
        "time_allowed": initial_time,
        "attempts": 0,
        "starter_team": starter_team,
        "active_team": starter_team,
        "ts": time.time(),
        "forced_mode": forced_mode,
    }
    return round_data, songs_pool