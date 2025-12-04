# layout.py
import socket
import dash_bootstrap_components as dbc
from dash import html, dcc

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def render_setup_controls():
    ip = get_local_ip()
    return dbc.Card(
        [
            dbc.CardHeader(html.H3("🎤 ראש בראש - ניחוש שירים", className="text-center")),
            dbc.CardBody(
                [
                    html.P("הכניסו שמות מתחרים/קבוצות:", className="text-center mb-3"),
                    dbc.Row(
                        [
                            dbc.Col(dbc.Input(id="input-team1", placeholder="שם קבוצה 1", size="lg", className="mb-2 text-center"), width=6),
                            dbc.Col(dbc.Input(id="input-team2", placeholder="שם קבוצה 2", size="lg", className="mb-2 text-center"), width=6),
                        ]
                    ),
                    dbc.Row(
                        [
                            dbc.Label("בחר פלייליסט:", width=12, className="mt-3"),
                            dbc.Col(
                                dcc.Dropdown(
                                    id="select-playlist",
                                    options=[
                                        # חדשים / להיטים עדכניים
                                        {"label": "להיטי 2025 - ישראל", "value": "pl.2e2f8a7a3e5f4a9b8d1c7e6f5a4b3c2d"},
                                        {"label": "מצעד עברי 2025", "value": "pl.8f7e6d5c4b3a291827362514131211"},
                                        {"label": "פופ גלובלי 2025", "value": "pl.u-8M8x7y6z5A4B3C2D1E"},

                                        # להיטים ישנים / מכל הזמנים
                                        {"label": "להיטים מכל הזמנים (Greatest Hits Ever)", "value": "pl.96359c003494466984513140d59b57c5"},
                                        {"label": "10 שנים של להיטים באפל מיוזיק", "value": "pl.c125e4b2998a4015abbe6b9ae90d5479"},
                                        {"label": "פסקולים מסרטים - הטובים בכל הזמנים", "value": "pl.81002c02cc32448caf460696e9eca6a5"},
                                        {"label": "100 שירי סרטים אגדיים", "value": "pl.ed151f05a718483591b363098429344c"},
                                        {"label": "פסקולים מסרטים קלאסיים", "value": "pl.244c649d1443463c96da02b6726b04ae"},

                                        # שירי יהדות / דתיים
                                        {"label": "מוזיקה יהודית קלאסית (Jewish Music Essentials)", "value": "pl.cd1fcfeab21646fb9be132c33e7ff44c"},
                                        {"label": "הטובים במוזיקה יהודית", "value": "pl.b4b693e05c2a4cd58307914f75b4dc0c"},
                                        {"label": "חסידי ואורתודוקסי - הטובים ביותר", "value": "pl.773a1f7d94a84e5d9cf82cea6aae888b"},

                                        # חנוכה
                                        {"label": "חנוכה 2025 - חגיגה מוזיקלית", "value": "pl.a8a582d208af4483b9fe09805214e597"},

                                        # קלאסיקות ישראליות ישנות
                                        {"label": "רוק ישראלי קלאסי (80s)", "value": "pl.76ec22d990714c088c9158966acd2dbf"},
                                        {"label": "פופ ישראלי קלאסי (80s)", "value": "pl.d6a886c1c927430f9df1d445d2da73ab"},
                                        {"label": "שירי אהבה ישראליים קלאסיים", "value": "pl.b2aa29ff6e8d4b1d97dbd0945842b4f5"},

                                        # פלייליסט אישי
                                        {"label": "פלייליסט אישי (הכנס קישור למטה)", "value": "custom"},
                                    ],
                                    value="pl.2e2f8a7a3e5f4a9b8d1c7e6f5a4b3c2d",  # ברירת מחדל
                                ),
                                width=12,
                            ),
                            html.Div(id="custom-playlist-container", style={"display": "none"}, children=[
                                dbc.Input(
                                    id="custom-playlist-url",
                                    placeholder="הדבק כאן קישור לפלייליסט מאפל מיוזיק",
                                    type="text",
                                    className="mt-2"
                                )
                            ]),
                        ]
                    ),
                    dbc.Row(
                        [
                            dbc.Label("מצב קושי:", width=12, className="mt-2"),
                            dbc.Col(
                                dcc.Dropdown(
                                    id="select-difficulty-mode",
                                    options=[
                                        {"label": "Auto לפי סיבוב (1–10)", "value": "auto"},
                                        {"label": "Force - קל", "value": "easy"},
                                        {"label": "Force - בינוני", "value": "medium"},
                                        {"label": "Force - קשה", "value": "hard"},
                                    ],
                                    value="auto",
                                ),
                                width=12,
                            ),
                        ]
                    ),
                    dbc.Row(
                        [
                            dbc.Label("נקודת התחלת קטע:", width=12, className="mt-2"),
                            dbc.Col(
                                dcc.Dropdown(
                                    id="select-start-offset",
                                    options=[
                                        {"label": "מההתחלה (0 שניות)", "value": 0},
                                        {"label": "אחרי 8 שניות", "value": 8},
                                        {"label": "אחרי 15 שניות (מומלץ)", "value": 15},
                                        {"label": "אחרי 22 שניות (קשה מאוד)", "value": 22},
                                    ],
                                    value=15,
                                ),
                                width=12,
                            ),
                        ]
                    ),
                    dbc.Button("התחל תחרות!", id="btn-init-game", color="primary", size="lg", className="w-100 mt-3 pulse-button"),
                    html.Hr(),
                    html.Div(
                        [
                            html.Small("כדי לשחק מהטלפון, התחברו ל-WIFI והיכנסו לכתובת:", className="text-muted"),
                            html.H5(f"http://{ip}:8050", className="text-primary mt-1", style={"direction": "ltr"}),
                        ],
                        className="text-center mt-3 bg-light p-2 rounded",
                    ),
                ]
            ),
        ],
        className="shadow-lg border-0",
        style={"maxWidth": "600px", "margin": "20px auto"},
    )

def render_game_board_content(state):
    rd = state["round_data"]
    team1_active = state["active_team"] == 1
    team2_active = state["active_team"] == 2
    t1_style = {"border": "4px solid #007bff", "transform": "scale(1.03)"} if team1_active else {"opacity": "0.8"}
    t2_style = {"border": "4px solid #e83e8c", "transform": "scale(1.03)"} if team2_active else {"opacity": "0.8"}

    diff = "hard" if rd.get("forced_mode") and rd["forced_mode"] != "auto" else get_difficulty(state["current_round"])
    diff_he = {"easy": "קל", "medium": "בינוני", "hard": "קשה"}.get(diff, diff)

    status = f"דרגת קושי: {diff_he} | זמן השמעה: {rd['time_allowed']} שניות | ניסיונות: {rd['attempts']}"
    last_feedback = state.get("last_feedback", "")

    return html.Div(
        [
            dbc.Row(
                [
                    dbc.Col(dbc.Card([html.H4(state["team1_name"]), html.H2(state["score1"])], body=True, className="text-center text-white bg-primary", style=t1_style), width=5),
                    dbc.Col([html.H5(f"סיבוב {state['current_round']}/10", className="text-center text-muted mt-2"), html.H1("VS", className="text-center fw-bold")], width=2),
                    dbc.Col(dbc.Card([html.H4(state["team2_name"]), html.H2(state["score2"])], body=True, className="text-center text-white", style={**t2_style, "backgroundColor": "#e83e8c"}), width=5),
                ],
                className="mb-3 align-items-center",
            ),
            dbc.Alert(
                [
                    html.H4(f"תור: {state['team1_name'] if team1_active else state['team2_name']}", className="alert-heading"),
                    html.Hr(),
                    html.P(status),
                    html.Div(last_feedback, className="mt-2 fw-bold text-warning"),
                ],
                color="primary",
                className="text-center mb-3",
            ),
            dbc.Button(
                "▶️ הפעל קטע",
                id="btn-play-snippet",
                color="success",
                size="lg",
                className="w-100 mb-4"
            ),
            html.Div(id="play-feedback", children=""),
            html.Div(
                id="options-grid",
                className="d-grid gap-3",
                style={"gridTemplateColumns": "repeat(2, 1fr)"},  # ← 2 בשורה!
                children=[
                    dbc.Button(
                        f"{song['name']} — {song['artist']}",
                        id={"type": "game-btn", "index": i},
                        color="light",
                        className="text-start border text-dark p-3 fw-bold song-btn",
                    )
                    for i, song in enumerate(rd["options"])
                ],
            ),
        ],
        id="game-board-container",
    )

def get_difficulty(round_num):
    if round_num <= 3: return "easy"
    elif round_num <= 7: return "medium"
    return "hard"

def render_game_over_controls(state):
    winner = state.get("team1_name") if state.get("score1", 0) > state.get("score2", 0) else state.get("team2_name")
    if state.get("score1") == state.get("score2"):
        winner = "תיקו!"
    return dbc.Card(
        [
            dbc.CardBody(
                [
                    html.H1("🏆 המשחק נגמר!", className="text-center display-3 mb-4"),
                    # כאן הוספתי את ה-ID החסר!
                    html.Div(
                        id="game-over-winner-display",
                        children=[
                            html.H3(f"המנצחים: {winner}", className="text-center text-success fw-bold mb-3"),
                            dbc.Row(
                                [
                                    dbc.Col(html.H4(f"{state.get('team1_name')}: {state.get('score1', 0)}"), className="text-center"),
                                    dbc.Col(html.H4(f"{state.get('team2_name')}: {state.get('score2', 0)}"), className="text-center"),
                                ]
                            ),
                        ],
                    ),
                    dbc.Button("התחל טורניר חדש", id="btn-restart", color="dark", size="lg", className="mt-3 w-100"),
                ]
            )
        ],
        className="shadow-lg",
        style={"maxWidth": "600px", "margin": "20px auto"},
    )

def render_game_over_results(state):
    winner = state["team1_name"] if state["score1"] > state["score2"] else state["team2_name"]
    if state["score1"] == state["score2"]:
        winner = "תיקו!"
    return [
        html.H3(f"המנצחים: {winner}", className="text-center text-success fw-bold mb-5"),
        dbc.Row(
            [
                dbc.Col(html.H4(f"{state['team1_name']}: {state['score1']}"), className="text-center"),
                dbc.Col(html.H4(f"{state['team2_name']}: {state['score2']}"), className="text-center"),
            ]
        ),
    ]