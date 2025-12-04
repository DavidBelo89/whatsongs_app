# app.py
import dash
from dash import dcc, html
import dash_bootstrap_components as dbc

from layout import render_setup_controls, render_game_board_content, render_game_over_controls
from callbacks import register_callbacks

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.ZEPHYR],
    suppress_callback_exceptions=True,
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}]
)
server = app.server

app.layout = dbc.Container(
    [
        dcc.Store(id="game-store", data={}),
        dcc.Store(id="songs-pool-store", data=[]),
        html.Div(id="setup-container", children=[render_setup_controls()]),
        # שדה לפלייליסט אישי – חייב להיות כאן כדי שה-State יעבוד
        dcc.Input(id="custom-playlist-url", type="text", value="", style={"display": "none"}),
        html.Div(id="main-content", className="mt-4"),
        html.Div(id="game-over-container", style={"display": "none"}, children=[render_game_over_controls({})]),
        html.Audio(id="audio-player", controls=False, style={"display": "none"}),
# רכיבים נסתרים – חובה!
        html.Div(id="timer-display", style={"display": "none"}),  # השעון היחיד
        dcc.Location(id="url", refresh=False),
        html.Button(id="dummy-timeout-trigger", style={"display": "none"}, n_clicks=0),
        html.Div(id="dummy-output", style={"display": "none"}),
    ],
    fluid=True,
    className="bg-light min-vh-100",
    style={"direction": "rtl"},
)

register_callbacks(app)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=False)