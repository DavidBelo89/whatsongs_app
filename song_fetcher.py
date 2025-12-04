# song_fetcher.py
import requests
import random
import re
from datetime import datetime
import pandas as pd

CURRENT_YEAR = datetime.now().year

BASE_SEARCH_TERMS = [
    "top hits", "greatest hits", "best of 2010", "best of 2015",
    "hits 2020", "global top 50", "מצעד הלהיטים"
]
ISRAELI_TERMS = ["להיטים ישראליים", "מצעד ישראלי", "שירים ישראליים", "israeli hits"]
MIZRAHIT_TERMS = ["מוזיקה מזרחית", "שירים ים תיכוניים", "מזרחית", "ים תיכוני"]

def has_hebrew(text):
    return bool(re.search(r"[\u0590-\u05FF]", text or ""))


def get_songs_pool(playlist_id=None, style='MIXED', difficulty='EASY'):
    """
    פונקציית טעינת שירים חכמה:
    1. מנסה לטעון מ-Playlist ID אם סופק.
    2. אם אין ID או נכשל, משתמשת בחיפוש רגיל לפי סגנון.
    """
    all_songs = []
    seen_ids = set()

    # שלב 1: ניסיון לטעון מ-Playlist ID
    if playlist_id and len(playlist_id) > 5:
        print(f"Attempting to fetch playlist: {playlist_id}")
        playlist_url = f"https://music.apple.com/il/playlist/p/{playlist_id}"

    #     try:
    #         headers = {
    #             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    #         }
    #         resp = requests.get(playlist_url, headers=headers, timeout=15)
    #
    #         if resp.status_code == 200:
    #             # החיפוש החכם בתוך ה-HTML של אפל
    #             match = re.search(r'<script[^>]*type="application/ld\+json"[^>]*>([\s\S]*?)<\/script>',
    #                               resp.text)
    #
    #             import json
    #             if match:
    #                 data = json.loads(match.group(1))
    #
    #                 # ניווט במבנה ה-JSON המורכב של אפל
    #                 # הערה: המבנה עשוי להשתנות, הקוד מנסה לנווט בנתיב המקובל
    #                 try:
    #                     # מנסים למצוא את רשימת השירים בתוך ה-Store Data
    #                     sections = data.get("store", {}).get("platform", {}).get("data", {}).get("data", {}).get(
    #                         "sections", [])
    #
    #                     for section in sections:
    #                         for item in section.get("items", []):
    #                             track_data = item.get("data", {})
    #                             if track_data.get("type") == "songs":
    #                                 # לפעמים השירים נמצאים ישירות כאן, ולפעמים בתוך relationships
    #                                 # נבדוק את שתי האפשרויות
    #                                 potential_tracks = [track_data]
    #
    #                                 # בדיקה אם יש tracks בתוך relationships (פלייליסטים מסוימים)
    #                                 rel_tracks = track_data.get("relationships", {}).get("tracks", {}).get("data", [])
    #                                 if rel_tracks:
    #                                     potential_tracks = rel_tracks
    #
    #                                 for song in potential_tracks:
    #                                     attributes = song.get("attributes", {})
    #                                     play_params = attributes.get("playParams", {})
    #
    #                                     # וידוא שיש מזהה ושיש דגימת שמע (preview)
    #                                     if play_params.get("id") and attributes.get("previews"):
    #                                         tid = play_params["id"]
    #                                         preview_url = attributes["previews"][0].get("url")
    #
    #                                         if preview_url and tid not in seen_ids:
    #                                             seen_ids.add(tid)
    #                                             all_songs.append({
    #                                                 "id": tid,
    #                                                 "name": attributes.get("name", "Unknown"),
    #                                                 "artist": attributes.get("artistName", "Unknown Artist"),
    #                                                 "preview": preview_url,
    #                                             })
    #                 except Exception as parse_err:
    #                     print(f"Error parsing JSON structure: {parse_err}")
    #
    #     except Exception as e:
    #         print(f"Playlist fetch failed for {playlist_id}: {e}")
    #
    # print(f"Loaded {len(all_songs)} songs from playlist.")
    all_songs = []
    # שלב 2: Fallback - אם לא נמצאו מספיק שירים בפלייליסט, משלימים מחיפוש
    if len(all_songs) < 10:
        print("Fallback: fetching songs by search queries...")
        #search_terms = get_search_queries(style, difficulty)
        df = pd.read_excel("song_list.xlsx")
        search_terms = []
        for i, row in df.iterrows():
            search_terms.append(row["Title"] + " " + row["Artist"])
        for term in search_terms:
            url = f"https://itunes.apple.com/search?term={term}&country=IL&media=music&limit=1"
            try:
                r = requests.get(url, timeout=3)
                if r.status_code == 200:
                    for item in r.json().get("results", []):
                        if item.get("previewUrl") and "karaoke" not in item.get("trackName", "").lower():
                            tid = item["trackId"]
                            if tid not in seen_ids:
                                seen_ids.add(tid)
                                all_songs.append({
                                    "id": tid,
                                    "name": item["trackName"],
                                    "artist": item["artistName"],
                                    "preview": item["previewUrl"],
                                })
            except:
                continue

    random.shuffle(all_songs)
    return all_songs





def generate_round(songs_pool, round_num):
    if len(songs_pool) < 10:
        # ניסיון אחרון להציל את המצב
        songs_pool.extend(get_songs_pool(style='MIXED', difficulty='EASY'))
        if len(songs_pool) < 10:
            return {'error': 'לא נמצאו מספיק שירים!'}, []

    correct_song = songs_pool.pop(0)
    distractors = random.sample([s for s in songs_pool if s['id'] != correct_song['id']], min(9, len(songs_pool)))
    options = distractors + [correct_song]
    random.shuffle(options)

    initial_time = get_difficulty_time(round_num)

    return {
        'correct_song': correct_song,
        'options': options,
        'time_allowed': initial_time,
        'ts': time.time(),
        'turn_state': 'FIRST_TRY',
        'is_playing': True
    }, songs_pool