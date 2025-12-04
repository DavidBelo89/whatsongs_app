# callbacks.py – הגרסה הסופית והמושלמת
from dash import Input, Output, State, ctx, no_update, ALL, html
import dash_bootstrap_components as dbc
from layout import render_game_board_content, render_game_over_results
from song_fetcher import get_songs_pool
from game_logic import generate_round, calc_points, get_extra_time_per_mistake

def register_callbacks(app):
    @app.callback(
        [
            Output("main-content", "children"),
            Output("setup-container", "style"),
            Output("game-over-container", "style"),
            Output("game-over-winner-display", "children"),
            Output("game-store", "data"),
            Output("songs-pool-store", "data"),
            Output("audio-player", "src"),
        ],
        [
            Input("url", "pathname"),
            Input("btn-init-game", "n_clicks"),
            Input({"type": "game-btn", "index": ALL}, "n_clicks"),
            Input("btn-restart", "n_clicks"),
            Input("dummy-timeout-trigger", "n_clicks"),
        ],
        [
            State("input-team1", "value"),
            State("input-team2", "value"),
            State("select-playlist", "value"),
            State("select-difficulty-mode", "value"),
            State("select-start-offset", "value"),
            State("game-store", "data"),
            State("songs-pool-store", "data"),
            State("custom-playlist-url", "value"),
        ],
    )
    def game_manager(
        url_path, init_clicks, guess_clicks, restart_clicks, dummy_clicks,
        t1_name, t2_name, selected_playlist, difficulty_mode, start_offset,
        state, songs_pool,custom_url
    ):
        triggered = ctx.triggered_id
        HIDE = {"display": "none"}
        SHOW = {"display": "block"}

        if not state:
            state = {}
        if songs_pool is None:
            songs_pool = []

        # התחלה / ריסטארט
        if triggered in ("btn-init-game", "btn-restart") or triggered is None:
            t1_name = t1_name or "קבוצה 1"
            t2_name = t2_name or "קבוצה 2"
            forced_mode = None if difficulty_mode == "auto" else difficulty_mode
            start_offset = start_offset or 15


            custom_url = custom_url if selected_playlist == "custom" else ""

            playlist_id = selected_playlist
            if playlist_id == "custom" and custom_url:
                import re
                match = re.search(r"pl\.[\w-]{10,}", custom_url)
                playlist_id = match.group(0) if match else None

            pool = get_songs_pool(playlist_id=playlist_id)
            remaining_pool = pool.copy()
            round_data, remaining_pool = generate_round(pool, 1, 1, forced_mode)

            if "error" in round_data:
                return html.Div("שגיאה בטעינת שירים"), SHOW, HIDE, no_update, {}, [], ""

            initial_state = {"team1_name": t1_name, "team2_name": t2_name, "score1": 0, "score2": 0, "current_round": 1,
                             "active_team": 1, "round_data": round_data, "game_over": False,
                             "forced_mode": forced_mode, "start_offset": start_offset,
                             "last_feedback": "", "selected_playlist": playlist_id,
                             "custom_playlist_url": custom_url if playlist_id == "custom" else ""}

            return render_game_board_content(initial_state), HIDE, HIDE, no_update, initial_state, remaining_pool, round_data['correct_song']['preview']

        if state.get("game_over"):
            return no_update, no_update, no_update, no_update, no_update, no_update, no_update

        rd = state["round_data"]
        active_team = state["active_team"]

        # זיהוי אם זה זמן נגמר
        is_timeout = triggered == "dummy-timeout-trigger"
        is_guess = isinstance(triggered, dict) and triggered.get("type") == "game-btn"

        if is_timeout or is_guess:
            if is_guess:
                prop_id = ctx.triggered[0]["prop_id"]
                clicked_idx = eval(prop_id.split(".")[0])["index"]
                picked = rd["options"][clicked_idx]
                is_correct = picked["id"] == rd["correct_song"]["id"]
            else:
                is_correct = False

            if is_correct:
                points = calc_points(state["current_round"], rd["initial_time"], rd["time_allowed"], state.get("forced_mode"))
                state[f"score{active_team}"] += points
                state["last_feedback"] = f"נכון! +{points} נקודות"

                next_round = state["current_round"] + 1
                if next_round > 10:
                    state["game_over"] = True
                    return None, HIDE, SHOW, render_game_over_results(state), state, songs_pool, no_update

                next_starter = 2 if next_round % 2 == 0 else 1
                if len(songs_pool) < 12:
                    songs_pool = get_songs_pool(state["selected_genre"])
                new_rd, songs_pool = generate_round(songs_pool, next_round, next_starter, state.get("forced_mode"))
                state.update({"current_round": next_round, "active_team": next_starter, "round_data": new_rd, "last_feedback": ""})
                return render_game_board_content(state), HIDE, HIDE, no_update, state, songs_pool, new_rd['correct_song']['preview']

            else:
                # טעות או זמן נגמר – בדיוק אותו דבר!
                rd["attempts"] += 1
                extra = get_extra_time_per_mistake(state["current_round"], state.get("forced_mode"))
                rd["time_allowed"] = min(rd["time_allowed"] + extra, 30)
                rd["active_team"] = 2 if active_team == 1 else 1
                state["active_team"] = rd["active_team"]
                state["round_data"] = rd
                state["last_feedback"] = f"טעות או זמן נגמר! +{extra} שניות לקבוצה הבאה"

                return render_game_board_content(state), HIDE, HIDE, no_update, state, songs_pool, rd['correct_song'][
                    'preview']

        return no_update, no_update, no_update, no_update, no_update, no_update, no_update
    # הצגת שדה הפלייליסט האישי רק כשבוחרים "אישי"


    @app.callback(
        Output("custom-playlist-container", "children"),
        Output("custom-playlist-container", "style"),
        Input("select-playlist", "value")
    )
    def toggle_custom_playlist(value):
        if value == "custom":
            return dbc.Input(
                id="custom-playlist-url",
                placeholder="הדבק כאן קישור לפלייליסט מאפל מיוזיק (pl.xxxxx)",
                type="text",
                className="mt-2"
            ),{}
        return None, {"display": "none"}


    # השמעה אוטומטית + נקודת התחלה
    app.clientside_callback(
        """
        function(n_clicks, audio_src, state) {
            if (!audio_src || !state || !state.round_data) return window.dash_clientside.no_update;

            var audio = document.getElementById('audio-player');
            if (!audio) return window.dash_clientside.no_update;

            if (window.audioStopTimeout) clearTimeout(window.audioStopTimeout);

            if (audio.src !== audio_src) {
                audio.src = audio_src;
                audio.load();
            }

            audio.pause();
            var offset = state.start_offset || 15;
            audio.currentTime = offset;
            audio.volume = 1.0;

            var duration = state.round_data.time_allowed || state.round_data.initial_time || 5;

            var playPromise = audio.play();
            if (playPromise !== undefined) {
                playPromise.then(_ => {
                    window.audioStopTimeout = setTimeout(() => {
                        audio.pause();
                        audio.currentTime = offset;
                    }, duration * 1000);
                });
            }

            if (n_clicks) return "מושמע — " + duration.toFixed(1) + " שניות";
            return window.dash_clientside.no_update;
        }
        """,
        Output("play-feedback", "children"),
        [Input("btn-play-snippet", "n_clicks"), Input("audio-player", "src")],
        State("game-store", "data"),
        prevent_initial_call=False
    )

    # טיימר 30 שניות + מעבר תור אוטומטי
    app.clientside_callback(
        """
        function(src, state) {
            if (!src || !state || state.game_over) return window.dash_clientside.no_update;

            var display = document.getElementById('timer-display');
            if (!display) return window.dash_clientside.no_update;

            if (window.answerTimer) clearInterval(window.answerTimer);

            var timeLeft = 30;
            display.style.display = "block";
            display.style.fontSize = "4.5rem";
            display.style.textAlign = "center";
            display.style.margin = "20px 0";
            display.textContent = timeLeft;
            display.style.color = "#28a745";

            window.answerTimer = setInterval(() => {
                timeLeft--;
                display.textContent = timeLeft;
                if (timeLeft <= 10) display.style.color = "red";
                if (timeLeft <= 0) {
                    clearInterval(window.answerTimer);
                    display.textContent = "נגמר הזמן!";
                    display.style.color = "red";

                    var btn = document.getElementById('dummy-timeout-trigger');
                    if (btn) btn.click();
                }
            }, 1000);

            return window.dash_clientside.no_update;
        }
        """,
        Output("dummy-output", "children"),
        Input("audio-player", "src"),
        State("game-store", "data")
    )