import dash
from dash import html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
import os
import bcrypt
from bar_charts import create_bar_layout, register_bar_callbacks
from pie_chart import create_pie_layout, register_pie_callbacks
from surface_plots import create_surface_layout, register_surface_callbacks
from treemap_app import create_treemap_layout, register_treemap_callbacks
from rr import create_map_layout, register_map_callbacks
from flask import Flask, render_template, request, jsonify
from models import create_user, verify_user, mark_user_paid, get_user
from payment import create_order, verify_signature

# ---------------------- SERVER ----------------------
server = Flask(__name__)

# ---------------------- APP INIT ----------------------
app = dash.Dash(
    __name__,
    server=server,
    routes_pathname_prefix="/dashboard/",
    external_stylesheets=[dbc.themes.LUX],
    external_scripts=[
        "https://checkout.razorpay.com/v1/checkout.js"
    ],
    suppress_callback_exceptions=True
)

app.layout = html.Div([
    dcc.Store(id="current-user", data={"logged_in": False, "email": "", "paid": False}),
    dcc.Location(id="url"),
    html.Div(id="page-content"),
    html.Div(id="dummy-div") # For clientside callback to store email in localStorage
])

# ---------------------- UI COMPONENTS ----------------------
def signup_login_page():
    return html.Div(
        style={
            "height": "100vh",
            "display": "flex",
            "justifyContent": "center",
            "alignItems": "center",
            "backgroundColor": "#f6f9fc",
            "fontFamily": "Inter, sans-serif"
        },
        children=[

            html.Div(
                style={
                    "width": "360px",
                    "padding": "40px",
                    "background": "white",
                    "borderRadius": "12px",
                    "boxShadow": "0 10px 25px rgba(0,0,0,0.08)",
                    "textAlign": "center"
                },
                children=[

                    html.H2("Weather",
                        style={"fontWeight": "600", "marginBottom": "10px"}
                    ),

                    html.P("Sign in to your account",
                        style={"color": "#6b7280", "fontSize": "14px", "marginBottom": "25px"}
                    ),

                    dbc.Input(
                        id="email",
                        placeholder="Email address",
                        type="email",
                        style={"marginBottom": "12px", "height": "42px", "borderRadius": "8px"}
                    ),

                    dbc.Input(
                        id="password",
                        placeholder="Password",
                        type="password",
                        style={"marginBottom": "18px", "height": "42px", "borderRadius": "8px"}
                    ),

                    dbc.Button(
                        "Sign in",
                        id="login-btn",
                        style={
                            "width": "100%",
                            "height": "42px",
                            "backgroundColor": "#635bff",
                            "border": "none",
                            "borderRadius": "8px",
                            "fontWeight": "500",
                            "marginBottom": "12px"
                        }
                    ),

                    html.Div("or",
                        style={"margin": "10px 0", "color": "#9ca3af", "fontSize": "13px"}
                    ),

                    dbc.Button(
                        "Create account",
                        id="signup-btn",
                        outline=True,
                        style={
                            "width": "100%",
                            "height": "42px",
                            "borderRadius": "8px",
                            "fontWeight": "500"
                        }
                    ),

                    html.Div(
                        id="auth-message",
                        style={"marginTop": "15px", "fontSize": "14px"}
                    ),
                ]
            ),

            # ✅ Modal OUTSIDE card but inside page
            dbc.Modal(
                [
                    dbc.ModalHeader("Create Account"),
                    dbc.ModalBody([
                        dbc.Input(id="signup-email", placeholder="Email", className="mb-2"),
                        dbc.Input(id="signup-password", type="password", placeholder="Password"),
                    ]),
                    dbc.ModalFooter(
                        dbc.Button("Create Account", id="confirm-signup", color="success")
                    ),
                ],
                id="signup-modal",
                is_open=False,
            )
        ]
    )

# PAYMENT PAGE
def payment_page():
    return html.Div([
        html.H2("Complete Payment to Access Dashboard"),
        html.Button("Pay ₹500", id="pay-btn"),
        html.Div(id="payment-msg"),
    ])
def navbar():
    return dbc.NavbarSimple(
        children=[
            dbc.NavItem(dbc.NavLink("Home", href="/home")),
            dbc.NavItem(dbc.NavLink("Bar Charts", href="/bar-charts")),
            dbc.NavItem(dbc.NavLink("Treemaps", href="/treemaps")),
            dbc.NavItem(dbc.NavLink("Pie Chart", href="/pie-chart")),
            dbc.NavItem(dbc.NavLink("3D Surface Plots", href="/3d-surface")),
            dbc.NavItem(dbc.NavLink("Map", href="/rr-map")),
            dbc.NavItem(dbc.NavLink("Logout", href="/logout"))
        ],
        brand="Weather Dashboard",
        color="dark",
        dark=True,
        className="mb-4"
    )

def home_page():
    return html.Div([
        navbar(),
        html.H2("Welcome to Weather Dashboard"),
        html.P("Select a tab to visualize weather data.")
    ])

def bar_charts_page():
    return html.Div([navbar(), create_bar_layout()])

def treemaps_page():
    return html.Div([navbar(), create_treemap_layout()])

def pie_chart_page():
    return html.Div([navbar(), create_pie_layout()])

def surface_plots_page():
    return html.Div([navbar(), create_surface_layout()])

def rr_page():
    return html.Div([navbar(), create_map_layout()])

# ---------------------- ROUTING ----------------------
@server.route("/")
def landing():
    return render_template("landingpage.html")

@server.route("/create-order", methods=["POST"])
def create_order_api():
    order = create_order(50000)
    print("ORDER DEBUGG..." , order)
    return jsonify(order)

@server.route("/verify-payment", methods=["POST"])
def verify_payment_api():
    data = request.json

    if verify_signature(data):
        email = data.get("email")

        if not email:
            return jsonify({"status": "failed"}), 400

        mark_user_paid(email)
        return jsonify({"status": "success"})

    return jsonify({"status": "failed"}), 400

# ---------------------- PAGE ROUTING ----------------------
@app.callback(
    Output("page-content", "children"),
    Input("url", "pathname"),
    Input("current-user", "data")
)
def render_page(path, user):
    if not user["logged_in"]:
        return signup_login_page()

    if user["logged_in"] and not user.get("paid", False):
        return payment_page()

    if path in ["/", "/home"]:
        return home_page()
    if path == "/bar-charts":
        return bar_charts_page()
    if path == "/treemaps":
        return treemaps_page()
    if path == "/pie-chart":
        return pie_chart_page()
    if path == "/3d-surface":
        return surface_plots_page()
    if path == "/rr-map":
        return rr_page()
    if path == "/logout":
        return signup_login_page()

    return home_page()

# ---------------------- AUTH ----------------------
@app.callback(
    Output("signup-modal", "is_open"),
    Input("login-btn", "n_clicks"),
    Input("signup-btn" , "n_clicks"),
    State("email", "value"),
    prevent_initial_call=True
)
def open_signup(login_clicks, signup_clicks, email):
    ctx = dash.callback_context
    button = ctx.triggered[0]["prop_id"].split(".")[0]
    if button == "signup-btn":
        return True
    if button == "login-btn":
        if not email:
            return False
        user = get_user(email)
        if not user:
            return True
    return False


@app.callback(
    Output("auth-message", "children"),
    Output("signup-modal", "is_open"),
    Input("confirm-signup", "n_clicks"),
    State("signup-email", "value"),
    State("signup-password", "value"),
    prevent_initial_call=True  
)
def handle_signup(n,email, password):
    if not email or not password:
        return "Please enter email and password.", True
    if get_user(email):
        return "User already exists. Please login.", True
    create_user(email , password)
    return "Account created successfully! Please login...", False
@app.callback(
    Output("current-user", "data"),
    Output("auth-message", "children"),
    # Input("signup-btn", "n_clicks"),
    Input("login-btn", "n_clicks"),
    State("email", "value"),
    State("password", "value"),
    State("current-user", "data"),
    prevent_initial_call=True
)
def auth(login, email, password, current):
    ctx = dash.callback_context
    button = ctx.triggered[0]["prop_id"].split(".")[0]
    print("BUTTON CLICKED:", button)
    if not email or not password:
        return current, "Please enter email & password"

    # if button == "signup-btn":
    #     if get_user(email):
    #         return current, "User already exists. Please login."

    #     create_user(email, password)
    #     return current , "Account created successfully! Please login..."
        # return {"logged_in": True, "email": email, "paid": False}, "Signup successful!"

    if button == "login-btn":
        user = get_user(email)
        if not user:
            return current, ""
        # if not verify_user(email, password):
        #     return current, "Incorrect login credentials :("
        
        # user_db = get_user(email)
        if not bcrypt.checkpw(password.encode() , user["password"]):
            return current , "Incorrect password"
        return {
            "logged_in": True,
            "email": email,
            "paid": user.get("is_paid", False)
        }, "Login successful!"
    
    
    # print("EMAIL:", email)
    return current, ""

# ---------------------- PAYMENT STATUS REFRESH ----------------------
@app.callback(
    Output("current-user", "data", allow_duplicate=True),
    Input("url", "pathname"),
    State("current-user", "data"),
    prevent_initial_call=True
)
def refresh_payment_status(path, user):
    if user["logged_in"]:
        user_db = get_user(user["email"])
        user["paid"] = user_db.get("is_paid", False)
    return user

# ---------------------- CLIENTSIDE CALLBACK ----------------------
dash.clientside_callback(
    """
    function(data) {
        if (data && data.logged_in) {
            localStorage.setItem("email", data.email);
        }
        return "";
    }
    """,
    Output("dummy-div" , "children"),
    # Output("auth-message", "children", allow_duplicate=True),
    Input("current-user", "data"),
    prevent_initial_call=True
)

# ---------------------- REGISTER ALL CALLBACKS ----------------------
register_bar_callbacks(app)
register_pie_callbacks(app)
register_surface_callbacks(app)
register_treemap_callbacks(app)
register_map_callbacks(app)

# ---------------------- RUN ----------------------
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8050)),
        debug=False
    )