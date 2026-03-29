import streamlit as st
import pandas as pd
import os
import time
import base64
from streamlit_autorefresh import st_autorefresh
from PIL import Image

st.set_page_config(layout="wide", page_title="IPL Auction Live", initial_sidebar_state="expanded")

# Global Scrolling Header
st.markdown("""
<div style="position: fixed; top: 0; left: 0; width: 100%; background: rgba(0,0,0,0.7); border-bottom: 2px solid #ffd700; color: #ffd700; font-size: 24px; font-weight: bold; font-family: 'Impact', sans-serif; letter-spacing: 2px; text-align: center; z-index: 100000; padding: 5px;">
    <marquee scrollamount="10">ARTIFICIAL INTELLIGENCE AND DATA SCIENCE</marquee>
</div>
""", unsafe_allow_html=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_logo_base64(path):
    """Cache the logo conversion to base64 to avoid repeating on every rerun."""
    if not os.path.isfile(path):
        return ""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

@st.cache_data
def safe_image_path(rel_path):
    """Resolve relative player image paths with fallback and caching."""
    if not rel_path:
        return ""
    img_path = os.path.normpath(os.path.join(BASE_DIR, rel_path))
    if os.path.isfile(img_path) and os.path.getsize(img_path) > 0:
        return img_path

    base, ext = os.path.splitext(img_path)
    alt_exts = [".png", ".jpg", ".jpeg", ".webp"]
    for alt_ext in alt_exts:
        alt_path = base + alt_ext
        if os.path.isfile(alt_path) and os.path.getsize(alt_path) > 0:
            return alt_path

    placeholder = os.path.join(BASE_DIR, "images", "placeholder.png")
    if os.path.isfile(placeholder) and os.path.getsize(placeholder) > 0:
        return placeholder

    return ""

# Currency scaling (crore-based auction)
CRORE = 10_000_000
UNIT_MULTIPLIER = 100_000  # convert existing base-price units into crore-scale in rupees
START_PURSE = 20_000 * UNIT_MULTIPLIER  # 20,000 units => 200 crore
BID_STEP = 20 * UNIT_MULTIPLIER  # 20 units => 0.2 crore
MAX_PURSE = START_PURSE

# ------------------ LOGIN SYSTEM ------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

def login():
    # Attempt to load the College Logo
    logo_path = os.path.join(BASE_DIR, "images", "college_logo.png")
    encoded_logo = load_logo_base64(logo_path)
    
    if encoded_logo:
        logo_html = f'<div style="position: fixed; top: 45px; left: 25px; z-index: 10000;"><img src="data:image/png;base64,{encoded_logo}" width="170" style="filter: drop-shadow(0px 4px 6px rgba(0,0,0,0.6)); border-radius: 8px;"></div>'
    else:
        # Fallback if the logo doesn't exist yet, instructing the user
        logo_html = '<div style="position: fixed; top: 15px; left: 25px; z-index: 10000; color: gold; border: 2px dashed gold; padding: 15px; border-radius: 8px; font-weight: bold; background: rgba(0,0,0,0.5);">⚠️ Save college logo here:<br><code>images/college_logo.png</code></div>'

    # Extravagant Login UI Inject
    st.markdown(f"""
    <style>
    /* Full animated background for login */
    .stApp {{
        background: linear-gradient(-45deg, #020617, #1e1b4b, #001f3f, #040f1f) !important;
        background-size: 400% 400% !important;
        animation: gradientBG 15s ease infinite !important;
    }}
    @keyframes gradientBG {{
        0% {{ background-position: 0% 50%; }}
        50% {{ background-position: 100% 50%; }}
        100% {{ background-position: 0% 50%; }}
    }}

    /* Hide standard top header and block navigation */
    [data-testid="stHeader"] {{ display: none; }}
    [data-testid="collapsedControl"] {{ display: none; }}

    /* Glassmorphism Card Effect */
    [data-testid="block-container"] {{
        max-width: 500px !important;
        margin-top: 15vh !important;
        padding: 50px 40px !important;
        background: rgba(255, 255, 255, 0.03) !important;
        backdrop-filter: blur(25px) !important;
        -webkit-backdrop-filter: blur(25px) !important;
        border: 1px solid rgba(255, 215, 0, 0.2) !important;
        border-radius: 30px !important;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.9), 0 0 40px rgba(0, 86, 166, 0.6) !important;
    }}

    /* Inputs */
    .stTextInput > div > div > input {{
        background-color: rgba(0,0,0,0.5) !important;
        color: #fff !important;
        border: 1px solid rgba(255,215,0,0.3) !important;
        border-radius: 12px !important;
        padding: 15px !important;
        font-size: 18px !important;
        transition: all 0.3s ease !important;
        box-shadow: inset 0 2px 5px rgba(0,0,0,0.5) !important;
    }}
    .stTextInput > div > div > input:focus {{
        border: 1px solid #ffd700 !important;
        box-shadow: 0 0 15px rgba(255,215,0,0.5) !important;
    }}
    .stTextInput label {{
        color: #ffd700 !important;
        font-size: 18px !important;
        font-weight: 700 !important;
        letter-spacing: 1px;
        text-shadow: 0 2px 4px rgba(0,0,0,0.8);
    }}

    /* Login Button */
    div.stButton > button {{
        background: linear-gradient(90deg, #ff8c00, #ffd700) !important;
        color: #000 !important;
        font-size: 24px !important;
        font-family: 'Impact', sans-serif !important;
        letter-spacing: 3px !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 18px !important;
        width: 100% !important;
        margin-top: 25px !important;
        box-shadow: 0 8px 25px rgba(255, 215, 0, 0.4) !important;
        transition: all 0.3s ease !important;
    }}
    div.stButton > button:hover {{
        transform: translateY(-4px) scale(1.03) !important;
        box-shadow: 0 12px 30px rgba(255, 215, 0, 0.8) !important;
        color: #000 !important;
    }}

    /* Glowing text heading */
    .login-heading {{
        text-align: center;
        color: white;
        font-size: 55px;
        font-family: 'Impact', sans-serif;
        font-weight: 900;
        letter-spacing: 4px;
        margin-bottom: 35px;
        line-height: 1.1;
        /* Cinematic 3D lighting effect */
        text-shadow: 
            0 0 15px rgba(255,215,0,0.6), 
            0px 5px 8px rgba(0,0,0,0.9);
    }}
    .login-subtitle {{
        font-size: 20px;
        color: #ffd700;
        letter-spacing: 6px;
        display: block;
        margin-top: 8px;
        text-shadow: 0 2px 5px rgba(0,0,0,0.8);
    }}
    </style>
    {logo_html}
    <div class='login-heading'>IPL AUCTION<span class='login-subtitle'>SECURE PORTAL</span></div>
    """, unsafe_allow_html=True)

    user = st.text_input("👤 OPERATOR ID")
    pwd = st.text_input("🔒 PASSCODE", type="password")
    
    if st.button("INITIATE PROTOCOL"):
        if user != "" and pwd != "":
            st.session_state.logged_in = True
            st.session_state.username = user
            st.rerun()
        else:
            st.error("⚠️ Access Denied: Invalid Credentials")

if not st.session_state.logged_in:
    login()
    st.stop()

if "custom_images" not in st.session_state:
    st.session_state.custom_images = {}

# ------------------ TEAM LOGOS ------------------
@st.cache_data
def fetch_active_logos():
    logos_dict = {}
    logos_dir = os.path.join(BASE_DIR, "logos")
    if os.path.isdir(logos_dir):
        for fname in os.listdir(logos_dir):
            name, ext = os.path.splitext(fname)
            if ext.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                # Always split by '_' so things like 'csk_new' or 'mi_v2' evaluate as just 'CSK' or 'MI'
                team_code = name.split('_')[0].strip().upper()
                logos_dict[team_code] = os.path.join(logos_dir, fname)

    # defaults for known teams if logos folder missing or incomplete
    for k, file_name in {
        "SRH":"srh.png", "CSK":"csk.png", "MI":"mi.png", "RCB":"rcb.png"
    }.items():
        if k not in logos_dict:
            candidate = os.path.join(logos_dir, file_name)
            if os.path.isfile(candidate):
                logos_dict[k] = candidate
    return logos_dict

team_logos = fetch_active_logos()

# ------------------ TEAMS ------------------
if "teams" not in st.session_state:
    st.session_state.teams = {
        "SRH": {"name":"Sunrisers Hyderabad","purse":START_PURSE,"players":[],"color":"#ff4b00"},
        "CSK": {"name":"Chennai Super Kings","purse":START_PURSE,"players":[],"color":"#fddb00"},
        "MI": {"name":"Mumbai Indians","purse":START_PURSE,"players":[],"color":"#0056a6"},
        "RCB": {"name":"Royal Challengers Bengaluru","purse":START_PURSE,"players":[],"color":"#d50032"}
    }

# ------------------ FUNCTIONS ------------------
def update_budget(team, price):
    st.session_state.teams[team]["purse"] -= price

def add_player(team, player):
    st.session_state.teams[team]["players"].append(player)

def next_player(players):
    # move to next player and reset per-player auction state
    st.session_state.index += 1
    st.session_state.history = []
    if st.session_state.index < len(players):
        st.session_state.price = int(players.iloc[st.session_state.index]["base_price"]) * UNIT_MULTIPLIER
        st.session_state.winner = None
        st.session_state.sold = False
        st.session_state.timer_start = time.time()
    else:
        st.success("🏆 Auction Finished!")


def place_bid(team):
    if st.session_state.sold:
        st.warning("Auction for current player is over. Press ▶️ Next player.")
        return

    if st.session_state.winner == team:
        st.warning(f"⚠️ {st.session_state.teams[team]['name']} is already the highest bidder!")
        return

    purse = st.session_state.teams[team]["purse"]
    bid = st.session_state.price + BID_STEP

    if purse >= bid:
        st.session_state.price = bid
        st.session_state.winner = team
        st.session_state.timer_start = time.time()
        st.session_state.history.append(
            f"🏏 {st.session_state.teams[team]['name']} bids ₹{bid:,} ({bid/CRORE:.2f} Cr)"
        )
        st.success(f"Bid accepted: {st.session_state.teams[team]['name']} ₹{bid:,}")
    else:
        st.error(f"{st.session_state.teams[team]['name']} cannot bid ₹{bid:,} ({bid/CRORE:.2f} Cr) - insufficient purse.")


# ------------------ PAGE CONFIG ------------------
# (Page config dynamically loaded at script top to ensure UI loads correctly)

# ------------------ UI STYLE ------------------
st.markdown("""
<style>
/* Make standard top header transparent so the sidebar expander arrow remains clickable without overlapping ugly white backgrounds */
[data-testid="stHeader"] { 
    background-color: transparent !important; 
    z-index: 100001 !important;
}

/* Push main content down so it clears the marquee header */
.block-container {
    padding-top: 50px !important;
}

/* Rich Blue Stage Background */
.stApp {
    background: linear-gradient(180deg, rgba(4,15,31,1) 0%, rgba(11,29,58,1) 30%, rgba(2,6,23,1) 100%) !important;
    color: white;
    z-index: 1;
}

.stApp::before {
    content: "";
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    z-index: -2;
    background: 
        radial-gradient(ellipse at 15% 40%, rgba(0, 86, 166, 0.6) 0%, transparent 40%),
        radial-gradient(ellipse at 85% 40%, rgba(0, 86, 166, 0.6) 0%, transparent 40%),
        radial-gradient(circle at 50% 60%, rgba(255, 215, 0, 0.15) 0%, transparent 60%);
}

.stApp::after {
    content: "";
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    z-index: -1;
    pointer-events: none;
    background: repeating-linear-gradient(
        90deg,
        rgba(255, 255, 255, 0.01) 0%,
        rgba(255, 255, 255, 0.01) 5%,
        transparent 5%,
        transparent 10%
    );
}

/* Decorative left corner accent on page */
.page-left-corner {
    content: "";
    position: fixed;
    top: 0;
    left: 0;
    width: 110px;
    height: 110px;
    background: linear-gradient(135deg, #ffd700 0%, #ff8c00 100%);
    clip-path: polygon(0 0, 100% 0, 0 100%);
    z-index: 1;
    pointer-events: none;
}

/* Optional subtle clean background if user chooses to disable heavy theme */
.stApp.bg-disable {
    background: #010a18 !important;
}

/* 3D IPL Logo Title */
.title {
    text-align: center;
    font-size: 80px;
    font-family: 'Impact', sans-serif;
    color: #1a4da1; /* Deep Blue Text */
    font-weight: 900;
    letter-spacing: 5px;
    /* Massive 3D Gold Stroke and Drop Shadow */
    text-shadow: 
        -2px -2px 0 #ffd700, 2px -2px 0 #ffd700, -2px 2px 0 #ffd700, 2px 2px 0 #ffd700,
        0px 2px 0 #b8860b, 0px 4px 0px #b8860b, 0px 6px 0px #b8860b, 0px 8px 0px #8b6508,
        0px 15px 30px rgba(0,0,0,0.8);
    margin-top: -20px;
    padding-bottom: 30px;
    transform: perspective(500px) rotateX(10deg);
}

/* Stage Podium Player Card */
.player-card {
    background: linear-gradient(145deg, #0f172a 0%, #020617 100%);
    padding:40px;
    border-radius:20px;
    text-align:center;
    box-shadow: 
        0 0 40px rgba(0, 86, 166, 0.6), /* Blue stage glow */
        inset 0 0 30px rgba(255, 215, 0, 0.15);
    position:relative;
    border: 4px solid #ffd700;
    z-index: 2;
    margin-bottom: 40px; /* Space for podium base */
}

/* The solid gold base of the podium */
.player-card:after {
    content:"";
    position:absolute;
    bottom:-34px;
    left:5%;
    width:90%;
    height:30px;
    background: linear-gradient(90deg, #8b6508, #ffd700, #8b6508);
    border-radius: 0 0 20px 20px;
    z-index:-1;
    box-shadow: 0 15px 30px rgba(0,0,0,0.9);
}

div.stButton > button {
    height:60px;
    font-size:22px !important;
    font-weight:bold;
    border-radius:12px;
    background: linear-gradient(180deg, #1a4da1 0%, #0b1f48 100%);
    color: white !important;
    border: 2px solid #ffd700;
    transition: all 0.3s;
    box-shadow: 0 5px 15px rgba(0,0,0,0.5);
    width: 100%;
}

div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(255, 215, 0, 0.5);
    background: linear-gradient(180deg, #2563eb 0%, #1e3a8a 100%);
    color: gold !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class='page-left-corner'></div>
<div class='laser laser-left'></div>
<div class='laser laser-right'></div>
""", unsafe_allow_html=True)

# Header logo block (absolute top left)
header_logo_path = os.path.join(BASE_DIR, "images", "college_logo.png")

header_logo_html = ""
encoded = load_logo_base64(header_logo_path)
if encoded:
    header_logo_html = f'<div style="position: fixed; top: 45px; left: 25px; z-index: 10000;"><img src="data:image/png;base64,{encoded}" alt="College Logo" width="170" style="filter: drop-shadow(0px 4px 6px rgba(0,0,0,0.6)); border-radius: 8px;" /></div>'

st.markdown(f"""
{header_logo_html}
<div style="display:flex; align-items:center; justify-content:center; margin-top:40px; margin-bottom:24px;">
  <h1 class='title'>🏏 IPL AUCTION LIVE</h1>
</div>
""", unsafe_allow_html=True)

# 👤 USER DISPLAY
st.write(f"👤 Logged in as: **{st.session_state.username}**")

# ------------------ BACKGROUND TOGGLE ------------------
bg_enabled = st.sidebar.checkbox("Enable fancy background", value=True)
if not bg_enabled:
    st.markdown("<style>.stApp { background: #010a18 !important; } .stApp::before, .stApp::after { background: none !important; }</style>", unsafe_allow_html=True)

# ------------------ AUTO REFRESH ------------------
# keep timer and bidding alive with regular refresh
# set default False to reduce lag in interactive bidding scenarios
auto_refresh = st.sidebar.checkbox("Auto-refresh auction", value=False)
refresh_interval = st.sidebar.number_input(
    "Refresh interval (ms)",
    min_value=500,
    max_value=10000,
    value=3000,
    step=500,
    help="Set higher values to reduce lag on slow machines"
)
if auto_refresh:
    st_autorefresh(interval=refresh_interval, key="auction")

# ------------------ LOAD PLAYERS ------------------
@st.cache_data
def load_players():
    return pd.read_csv(os.path.join(BASE_DIR, "players.csv"))

players = load_players()

# Guard against index going out of bounds after CSV updates or auction end.
if "index" not in st.session_state:
    st.session_state.index = 0
    st.session_state.winner = None
    st.session_state.sold = False
    st.session_state.timer_start = time.time()
    st.session_state.history = []

if st.session_state.index >= len(players):
    st.session_state.index = 0
    st.session_state.winner = None
    st.session_state.sold = False
    st.session_state.timer_start = time.time()

# Ensure safe access in case players is empty
if len(players) == 0:
    st.error("No players found in players.csv")
    st.stop()

player = players.iloc[st.session_state.index]

# reset player-specific bidding state when moving to a new player
if "player_start_index" not in st.session_state or st.session_state.player_start_index != st.session_state.index:
    st.session_state.player_start_index = st.session_state.index
    st.session_state.price = int(player["base_price"]) * UNIT_MULTIPLIER
    st.session_state.winner = None
    st.session_state.sold = False
    st.session_state.timer_start = time.time()
    st.session_state.history = []

# ensure price exists for continuation cases
if "price" not in st.session_state:
    st.session_state.price = int(player["base_price"]) * UNIT_MULTIPLIER

# ------------------ ALL PLAYER IMAGES (VERIFY VALUES FROM CSV) ------------------
if st.sidebar.checkbox("Show All Player Images Map", value=False):
    with st.expander("🎯 All Player Images (verify CSV mapping)", expanded=True):
        image_cols = st.columns(5)
        max_show = min(25, len(players))
        for j, row in players.head(max_show).iterrows():
            img_rel_path = str(row.get("image", "")).strip()
            img_path = os.path.normpath(os.path.join(BASE_DIR, img_rel_path)) if img_rel_path else ""
            col = image_cols[j % 5]
            if img_path and os.path.isfile(img_path) and os.path.getsize(img_path) > 0:
                col.image(img_path, width=100, caption=row.get("name", ""))
            else:
                col.write(f"⚠️ Missing: {row.get('name','')}\n{img_rel_path}")
        if len(players) > max_show:
            st.info(f"Showing first {max_show} players. Add more in CSV or adjust load logic.")

# ------------------ SIDEBAR (LEFT SIDE BUTTONS & INFO) ------------------
st.sidebar.markdown("<h2 style='text-align:center; color:gold;'>📊 Dashboard</h2>", unsafe_allow_html=True)

with st.sidebar.expander("🏆 Squad Results", expanded=True):
    for t in st.session_state.teams:
        st.markdown(f"**{st.session_state.teams[t]['name']}**")
        for p in st.session_state.teams[t]["players"]:
            st.write(f"• {p}")

with st.sidebar.expander("🥇 Leaderboard", expanded=True):
    leaderboard = []
    for t in st.session_state.teams:
        team_data = st.session_state.teams[t]
        leaderboard.append({
            "Team": team_data["name"],
            "Players": len(team_data["players"]),
            "Purse": team_data["purse"]
        })

    df = pd.DataFrame(leaderboard)
    df = df.sort_values(by=["Players", "Purse"], ascending=[False, False]).reset_index(drop=True)
    df.index = df.index + 1
    # st.dataframe warnings can be ignored
    st.dataframe(df, use_container_width=True)

st.write("---")

# ------------------ MAIN ACTION AREA (MOVED UP) ------------------
left, center, right = st.columns([1,7,2])

# ------------------ AUTO REFRESH FOR TIMER ------------------
# Completely dismantled the st_autorefresh loop here. It causes unfixable WebSocket collisions 
# and extreme bid lag. We now rely exclusively on a pure JavaScript client-side injection clock.
import streamlit.components.v1 as components

# ------------------ PLAYER CARD (MIDDLE BIGGER) ------------------
with center:
    st.markdown("<div class='player-card'>", unsafe_allow_html=True)
    st.markdown(f"<h1 style='font-size: 45px;'>{player['name']}</h1>", unsafe_allow_html=True)

    # Load player image safely
    img_rel_path = player.get("image", "").strip()
    img_path = safe_image_path(img_rel_path)
    if img_path:
        try:
            st.image(img_path, width=450, caption=player['name'])
        except Exception:
            st.warning("📷 Player photo encountered an error while rendering")
    else:
        st.warning(f"📷 Player photo not found for {player['name']} (expected: {img_rel_path})")

    st.markdown(f"<small>Debug: image path={img_path}</small>", unsafe_allow_html=True)
    st.markdown(
        f"<h2 style='color: gold; text-shadow: 0 0 10px gold;'>💰 Current Price: ₹{st.session_state.price:,} ({st.session_state.price/CRORE:.2f} Cr)</h2>",
        unsafe_allow_html=True
    )

    # ------------------ ZERO-LAG JAVASCRIPT TIMER ------------------
    total_time = 15  # seconds
    elapsed = int(time.time() - st.session_state.timer_start)
    time_left = max(0, total_time - elapsed)
    
    # 1. Provide the structural container for JS to inject the visual clock into
    st.markdown(f"""
    <div style="display:flex;justify-content:center; margin-top: 20px;">
      <div id="active-js-timer" style="
        width:160px; height:160px; border-radius:50%;
        background: conic-gradient(gold 360deg,#1e293b 0deg);
        display:flex; align-items:center; justify-content:center;
        font-size:48px; font-weight:bold; color:white;
        box-shadow: 0 0 20px gold; transition: all 0.2s;
      ">
        {time_left}s
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Manual override for the auctioneer so they don't have to wait 15 seconds manually if bidding stops
    if st.button("🔨 Force Close Bidding", key="force_close_bid", use_container_width=True):
        st.session_state.timer_start -= 20
        # Trigger an immediate UI refresh so the finalization logic below catches it instantly!
        if hasattr(st, "rerun"): st.rerun()
        else: st.experimental_rerun()

    # 2. Inject transparent Javascript to smoothly animate the clock down without ANY Python lag
    if not st.session_state.sold and time_left > 0:
        js_code = f"""
        <script>
            // Break out of the Streamlit iframe sandbox to grab the parent HTML document
            const parentDoc = window.parent.document;
            const timerElement = parentDoc.getElementById("active-js-timer");
            let timeLeft = {time_left};
            const totalTime = {total_time};

            if (timerElement) {{
                const timerInterval = setInterval(function() {{
                    timeLeft -= 1;
                    if (timeLeft < 0) timeLeft = 0;
                    
                    // Visually update the seconds number
                    timerElement.innerText = timeLeft + "s";
                    
                    // Visually shrink the golden gradient circle
                    const progressDeg = Math.floor((timeLeft / totalTime) * 360);
                    timerElement.style.background = `conic-gradient(gold ${{progressDeg}}deg, #1e293b 0deg)`;
                    
                    // Flash red intensely during the final 5 seconds to build pressure
                    if (timeLeft <= 5) {{
                        timerElement.style.color = "red";
                        timerElement.style.textShadow = "0 0 10px red";
                        timerElement.style.boxShadow = "0 0 20px red";
                    }}
                    
                    // When time runs out, formally strike the gavel by securely reloading the app
                    if (timeLeft <= 0) {{
                        clearInterval(timerInterval);
                        window.parent.location.reload();
                    }}
                }}, 1000);
            }}
        </script>
        """
        components.html(js_code, height=0, width=0)

    # ------------------ BID / SOLD LOGIC ------------------
    if not st.session_state.sold:
        if time_left == 0:
            # Time's up -> finalize auction
            if st.session_state.winner:
                winner = st.session_state.winner
                price = st.session_state.price
                add_player(winner, player["name"])
                update_budget(winner, price)
                st.session_state.history.append(
                    f"{player['name']} SOLD to {st.session_state.teams[winner]['name']} ₹{price:,} ({price/CRORE:.2f} Cr)"
                )

                st.markdown(f"""
                <div style="text-align:center;font-size:45px;color:gold; margin-top:20px; text-shadow: 0 0 20px gold;">
                🔨 SOLD to {st.session_state.teams[winner]['name']} for ₹{price:,} ({price/CRORE:.2f} Cr)
                </div>
                """, unsafe_allow_html=True)
            else:
                st.warning("❌ No bids received")
            st.session_state.sold = True
            st.session_state.sold_time = time.time()
            # Force UI to immediately reflect the new squad and budget in the sidebar
            if hasattr(st, "rerun"):
                st.rerun()
            else:
                st.experimental_rerun()

    else:
        # Auction finished for this player -> show next player button
        st.markdown("<h3 style='margin-top:20px;'>⏸ Bidding closed.</h3>", unsafe_allow_html=True)

        if st.button("▶️ Fetch Next Player", key="next_player_now"):
            next_player(players)
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# ------------------ LIVE BIDS ------------------
with right:
    st.subheader("📢 Live Actions")
    for h in st.session_state.history[::-1]:
        st.info(h)


# ------------------ TEAM PANEL (MOVED DOWN) ------------------
st.write("---")
st.markdown("<h2 style='text-align:center; color:gold;'>🏟 Auction Tables</h2>", unsafe_allow_html=True)
teams_data = st.session_state.teams
team_order = ["SRH", "MI", "CSK", "RCB"] # Strict ordering as requested
team_cols = st.columns(4)

for i, team in enumerate(team_order):
    if team in teams_data:
        with team_cols[i]:
            logo = team_logos.get(team, "")
            if logo and os.path.isfile(logo) and os.path.getsize(logo) > 0:
                st.image(logo, width=140) # Ensure consistent display size
            else:
                st.info(f"🏆 {team}")

            st.markdown(f"### {teams_data[team]['name']}")
            purse = teams_data[team]["purse"]
            percent = purse / MAX_PURSE
            st.write(f"💰 ₹{purse:,} ({purse/CRORE:.2f} Cr)")
            st.progress(min(1.0, max(0.0, percent)))

            # Action button to bid
            st.button(
                f"Raise Paddle {team}",
                key=f"bid_{team}",
                on_click=place_bid,
                kwargs={"team": team}
            )

# Show current leader info
if st.session_state.winner:
    st.markdown(
        f"<p style='text-align:center; color:#ffd700; font-size:18px;'>Current leader: <strong>{teams_data[st.session_state.winner]['name']}</strong> with ₹{st.session_state.price:,} ({st.session_state.price/CRORE:.2f} Cr)</p>",
        unsafe_allow_html=True
    )
else:
    st.markdown(
        f"<p style='text-align:center; color:#ffd700; font-size:18px;'>No bids yet. Base price is ₹{st.session_state.price}</p>",
        unsafe_allow_html=True
    )

if st.button("▶️ Next player", key="manual_next_player"):
    next_player(players)
    # Support different Streamlit versions:
    if hasattr(st, "rerun"):
        st.rerun()
    elif hasattr(st, "experimental_rerun"):
        st.experimental_rerun()
    else:
        st.stop()