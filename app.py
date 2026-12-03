"""Aware Rockets - a phishing-awareness training game.

Run with:   streamlit run app.py
"""

from __future__ import annotations

import html
import importlib
import os
import time

import streamlit as st

import api_client
import detector
import facts
import game_logic as gl
import mascot
import stats as pstats

# After an update, a hosted Streamlit app can keep an OLDER copy of a helper file in memory while the
# newer app.py is already running (that shows up as an AttributeError/TypeError). If a helper is
# missing something this file needs, reload it from disk so everything matches.
for _module, _needs in ((gl, ("flag_choices", "FLAG_CHOICES")), (facts, ("pick",)), (mascot, ("html",)),
                        (pstats, ("is_local_host",)), (api_client, ("detect",)), (detector, ("HIGH",))):
    if not all(hasattr(_module, _n) for _n in _needs):
        importlib.reload(_module)

# ---- Branding: change these two lines to rename the game --------------------
APP_NAME = "Aware Rockets"
APP_TAGLINE = "Phishing Awareness Training"
# -----------------------------------------------------------------------------

st.set_page_config(page_title=APP_NAME, page_icon="🚀", layout="wide",
                   initial_sidebar_state="collapsed")

NAVY, CARD, EDGE, GOLD, SOFT = "#0B1530", "#111E42", "#243566", "#F5B700", "#9FB0D6"
VERDICT_COLORS = {"Low Risk": "#2EA043", "High Risk": "#E5484D", "Check incomplete": "#8A94A6"}
AUTH_COLORS = {"pass": "#2EA043", "fail": "#E5484D", "none": "#8A94A6"}

CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
  .stApp, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp button, .stApp input, .stApp textarea,
  [data-testid="stMetricValue"] { font-family: 'Poppins', system-ui, sans-serif; }
  [data-testid="stIconMaterial"], .material-symbols-rounded { font-family: 'Material Symbols Rounded' !important; }
  footer, #MainMenu { visibility: hidden; }
  .block-container { padding-top: 4rem; max-width: 1180px; }

  /* ---------- hero ---------- */
  .hero { position: relative; overflow: hidden; text-align: center; padding: 46px 24px 40px;
          border: 1px solid __EDGE__; border-radius: 22px; margin-bottom: 22px;
          background:
            radial-gradient(2px 2px at 12% 28%, #fff9 50%, transparent 52%),
            radial-gradient(2px 2px at 78% 18%, #fff8 50%, transparent 52%),
            radial-gradient(1.5px 1.5px at 62% 70%, #fff7 50%, transparent 52%),
            radial-gradient(1.5px 1.5px at 30% 78%, #fff7 50%, transparent 52%),
            radial-gradient(2px 2px at 90% 62%, #fff8 50%, transparent 52%),
            linear-gradient(135deg, #17296a 0%, __NAVY__ 70%); }
  .hero .rocket { font-size: 3.2rem; display: inline-block; animation: float 3.2s ease-in-out infinite; }
  .hero h1 { margin: 6px 0 4px; font-size: 2.6rem; font-weight: 800; letter-spacing: .5px; }
  .hero h1 span { color: __GOLD__; }
  .hero p { color: #C7D3F0; margin: 0 auto; max-width: 620px; }
  @keyframes float { 0%,100% { transform: translateY(0) rotate(-4deg); } 50% { transform: translateY(-10px) rotate(4deg); } }

  .step-title { font-weight: 700; font-size: 1.15rem; margin: 18px 0 8px; }
  .step-title b { background: __GOLD__; color: __NAVY__; border-radius: 999px; padding: 2px 11px; margin-right: 10px; }

  /* ---------- role cards ---------- */
  .role-card { background: __CARD__; border: 2px solid __EDGE__; border-radius: 18px; padding: 20px 16px;
               text-align: center; min-height: 168px; transition: all .15s ease; }
  .role-card.sel { border-color: __GOLD__; box-shadow: 0 0 0 4px #F5B70030; transform: translateY(-3px); }
  .role-card .ri { font-size: 2.3rem; }
  .role-card .rt { font-weight: 700; font-size: 1.15rem; margin: 4px 0; }
  .role-card .rb { color: __SOFT__; font-size: .88rem; }

  /* ---------- tiles ---------- */
  .stat, .tile { text-align: center; background: __CARD__; border: 1px solid __EDGE__; border-radius: 16px; padding: 16px; }
  .stat b { display: block; font-size: 1.8rem; color: __GOLD__; }
  .stat span, .tile span { color: __SOFT__; font-size: .85rem; }
  .tile .ti { font-size: 1.8rem; }
  .tile b { display: block; margin: 2px 0 4px; }
  .rank { background: __CARD__; border: 1px solid #F5B70055; border-radius: 14px; padding: 14px 18px; margin-top: 14px; }
  .rank b { color: __GOLD__; }
  .brand { font-size: 1.3rem; white-space: nowrap; font-weight: 800; color: __GOLD__; letter-spacing: .5px; }
  .brand-sub { color: __SOFT__; margin-top: -6px; margin-bottom: 8px; }

  /* ---------- HUD + rocket tracker ---------- */
  .hud { display: flex; align-items: center; gap: 18px; flex-wrap: wrap; justify-content: space-between;
         background: __CARD__; border: 1px solid __EDGE__; border-radius: 18px; padding: 24px 22px 14px; margin-bottom: 6px; }
  .hud-who { font-weight: 700; }
  .hud-who small { display: block; color: __SOFT__; font-weight: 400; }
  .hud-score { text-align: right; font-weight: 700; }
  .hud-score b { color: __GOLD__; font-size: 1.5rem; }
  .hud-score small { display: block; color: __SOFT__; font-weight: 400; }
  .track { display: flex; align-items: center; justify-content: center; flex: 1; min-width: 260px; padding-top: 10px; }
  .node { position: relative; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center;
          justify-content: center; font-weight: 700; background: #16254f; border: 2px solid #2b3d78; color: __SOFT__; }
  .node + .node { margin-left: 34px; }
  .node + .node::before { content: ""; position: absolute; left: -36px; top: 50%; width: 34px; height: 2px; background: #2b3d78; }
  .node.ok { background: #12351f; border-color: #2EA043; color: #7ee2a0; }
  .node.miss { background: #3a1620; border-color: #E5484D; color: #ff9aa2; }
  .node.now { border-color: __GOLD__; color: __GOLD__; animation: pulse 1.6s infinite; }
  .node .rk { position: absolute; top: -27px; font-size: 1.25rem; }
  @keyframes pulse { 0% { box-shadow: 0 0 0 0 #F5B70080; } 70% { box-shadow: 0 0 0 12px #F5B70000; } 100% { box-shadow: 0 0 0 0 #F5B70000; } }
  .level-tag { color: __SOFT__; font-size: .85rem; text-transform: uppercase; letter-spacing: 1.2px; margin: 8px 2px; }

  /* ---------- email window ---------- */
  .mail { background: #fff; color: #1b2433; border-radius: 14px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,.4); }
  .mail-bar { background: #DDE3F0; padding: 9px 14px; display: flex; align-items: center; gap: 7px; }
  .mail-bar .d { width: 11px; height: 11px; border-radius: 50%; display: inline-block; }
  .mail-bar .t { margin-left: 10px; font-size: .78rem; color: #5a6783; font-weight: 600; }
  .mail-head { display: flex; gap: 14px; align-items: flex-start; padding: 16px 20px; background: #F3F5FA; border-bottom: 1px solid #d9deea; }
  .avatar { flex: 0 0 44px; height: 44px; border-radius: 50%; background: #5b6b94; color: #fff; display: flex;
            align-items: center; justify-content: center; font-weight: 700; font-size: 1.15rem; }
  .mail-meta .subj { font-size: 1.1rem; font-weight: 700; margin-bottom: 3px; }
  .mail-meta .from { font-size: .9rem; color: #38445e; word-break: break-word; }
  .mail-meta .to { font-size: .8rem; color: #7a869e; }
  .mail-body { padding: 20px; white-space: pre-wrap; line-height: 1.6; font-size: .96rem; }
  .mail-links { padding: 0 20px 20px; }
  .mail-links span { display: inline-block; background: #1a56db; color: #fff; border-radius: 8px; padding: 7px 14px;
                     margin: 0 8px 8px 0; font-size: .88rem; cursor: default; }

  /* ---------- panels, chips ---------- */
  .panel-title { font-weight: 700; font-size: 1.05rem; margin: 2px 0 6px; }
  .pill { display: inline-block; padding: 3px 12px; border-radius: 999px; font-weight: 700; font-size: .85rem; }
  .vs { text-align: center; background: __CARD__; border: 1px solid __EDGE__; border-radius: 14px; padding: 12px 6px; }
  .vs small { color: __SOFT__; display: block; margin-top: 6px; font-size: .75rem; }
  .vs .pill { white-space: nowrap; font-size: .8rem; padding: 3px 9px; }
  .banner { border-radius: 16px; padding: 16px 18px; margin-bottom: 12px; border: 1px solid; }
  .banner.ok { background: #12351f; border-color: #2EA043; }
  .banner.bad { background: #3a1620; border-color: #E5484D; }
  .banner.pip { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .banner.pip .bn { flex: 1 1 160px; min-width: 0; }
  .fact-card { background: linear-gradient(135deg, __CARD__, #16275a); border: 1px solid __GOLD__; border-radius: 18px;
               padding: 20px 24px; margin: 14px 0 18px; animation: fact-in .5s ease-out; }
  .fact-card .fk { color: __GOLD__; font-weight: 700; letter-spacing: .04em; margin-bottom: 6px; }
  .fact-card .ft { font-size: 1.12rem; line-height: 1.55; }
  .load-status { color: __SOFT__; text-align: center; margin: 4px 0 2px; }
  @keyframes fact-in { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
  .ask { display: flex; align-items: center; gap: 6px; margin-top: 10px; flex-wrap: wrap; }
  .ask .panel-title { font-size: 1.3rem; margin: 0; }
  .ask small { color: __SOFT__; display: block; }
  [class*="st-key-flags_"] button { white-space: normal; height: auto; max-width: 100%; text-align: left; }
  .site-footer { text-align: center; color: __SOFT__; font-size: .85rem; margin: 40px 0 8px; padding-top: 14px;
                 border-top: 1px solid __EDGE__; }
  .pip svg { display: block; max-width: 100%; height: auto; overflow: visible;
             filter: drop-shadow(0 0 2px rgba(130,160,255,.7)); }
  .pip.think svg { animation: pip-sway 3.2s ease-in-out infinite; transform-origin: 40% 95%; }
  .pip.happy svg { animation: pip-hop .55s ease-out 3; transform-origin: 40% 95%; }
  .pip.sad svg { animation: pip-shake .5s ease-in-out 2; transform-origin: 40% 95%; }
  @keyframes pip-sway { 0%,100% { transform: rotate(-2deg); } 50% { transform: rotate(2deg); } }
  @keyframes pip-hop { 0%,100% { transform: translateY(0); } 40% { transform: translateY(-12px); } }
  @keyframes pip-shake { 0%,100% { transform: translateX(0); } 25% { transform: translateX(-4px); } 75% { transform: translateX(4px); } }
  @media (prefers-reduced-motion: reduce) { .pip svg { animation: none !important; } }
  .banner h3 { margin: 0 0 4px; font-size: 1.25rem; }
  .chip { display: inline-block; background: #0B1530; border: 1px solid __EDGE__; border-radius: 999px;
          padding: 2px 11px; margin: 4px 6px 0 0; font-size: .82rem; }
  .chip.plus { color: #7ee2a0; border-color: #2EA04388; }
  .chip.minus { color: #ffb36b; border-color: #E3A00888; }

  /* ---------- big verdict buttons ---------- */
  [class*="st-key-verdict_low"] button, [class*="st-key-verdict_high"] button {
      height: 68px; border: none !important; border-radius: 16px; transition: transform .12s ease, box-shadow .12s ease; }
  [class*="st-key-verdict_low"] button { background: linear-gradient(135deg, #1c7c36, #2EA043) !important; }
  [class*="st-key-verdict_high"] button { background: linear-gradient(135deg, #bb3238, #E5484D) !important; }
  [class*="st-key-verdict_low"] button:hover, [class*="st-key-verdict_high"] button:hover {
      transform: translateY(-3px); box-shadow: 0 8px 20px rgba(0,0,0,.45); }
  [class*="st-key-verdict_low"] button p, [class*="st-key-verdict_high"] button p {
      color: #fff !important; font-size: 1.2rem; font-weight: 700; }
  [data-testid="stBaseButton-primary"] p { color: __NAVY__ !important; font-weight: 700; }
  [data-testid="stBaseButton-primary"]:disabled { background: #1a2a5a !important; border: 1px dashed #3b4f8f !important; }
  [data-testid="stBaseButton-primary"]:disabled p { color: __SOFT__ !important; }

  /* let the red-flag chips wrap onto several lines instead of scrolling sideways */
  [data-testid="stButtonGroup"] > div:not([data-testid="stWidgetLabel"]) {
      display: flex !important; flex-wrap: wrap !important; overflow: visible !important; gap: 6px; }

  @media (max-width: 760px) {
    .hero h1 { font-size: 2rem; }
    .node + .node { margin-left: 18px; }
    .node + .node::before { left: -20px; width: 18px; }
  }
</style>
"""
for _k, _v in (("__NAVY__", NAVY), ("__CARD__", CARD), ("__EDGE__", EDGE), ("__GOLD__", GOLD), ("__SOFT__", SOFT)):
    CSS = CSS.replace(_k, _v)
st.markdown(CSS, unsafe_allow_html=True)

esc = html.escape


# ---------------------------------------------------------------------------
# Session state and actions
# ---------------------------------------------------------------------------
def init_state() -> None:
    st.session_state.setdefault("screen", "home")
    st.session_state.setdefault("game", None)
    st.session_state.setdefault("role", None)
    st.session_state.setdefault("detections", {})    # question id -> DetectionResult
    st.session_state.setdefault("recorded", False)   # has this game been added to the profile?
    st.session_state.setdefault("stats_before", None)
    st.session_state.setdefault("stats_after", None)
    st.session_state.setdefault("flash", None)


def choose_role(role: str) -> None:
    st.session_state.role = role


def hosted() -> bool:
    """True when running on a shared online host rather than on this computer."""
    try:
        return not pstats.is_local_host(st.context.headers.get("Host", ""))
    except Exception:    # very old Streamlit or no request context: behave like a local run
        return False


def load_profile() -> dict:
    if hosted():
        return dict(st.session_state.get("profile") or pstats.EMPTY)
    return pstats.load_stats()


def save_profile(profile: dict) -> None:
    if hosted():
        st.session_state["profile"] = dict(profile)
    else:
        pstats.save_stats(profile)


def clear_round_widgets() -> None:
    for key in list(st.session_state.keys()):
        if key.startswith(("flags_", "tool_", "hint_")):
            del st.session_state[key]


def start_game() -> None:
    role = st.session_state.get("role")
    if role not in gl.ROLES:
        return
    clear_round_widgets()
    name = (st.session_state.get("player_name") or "").strip()
    st.session_state.game = gl.new_game(role=role, name=name)
    st.session_state.detections = {}
    st.session_state.recorded = False
    st.session_state.screen = "loading"      # fake loading screen with "Did you know?" first


def change_role() -> None:
    st.session_state.role = None
    st.session_state.screen = "home"


def go_home() -> None:
    st.session_state.screen = "home"
    st.session_state.flash = None


def home_button(key: str) -> None:
    left, _ = st.columns([1, 4])
    with left:
        st.button("🏠 Home", key=key, on_click=go_home, use_container_width=True)


def use_hint(index: int) -> None:
    st.session_state[f"hint_{index}"] = True


def answer(choice: str) -> None:
    game: gl.GameState = st.session_state.game
    q, i = game.current, game.index
    flags = st.session_state.get(f"flags_{i}") or []
    tools = [t for t in ("headers", "links") if st.session_state.get(f"tool_{i}_{t}")]
    det = api_client.detect(q)
    st.session_state.detections[q["id"]] = det
    result = game.submit(choice, det.verdict, flags, bool(st.session_state.get(f"hint_{i}")), tools)
    if result is not None:   # a repeated click is ignored automatically
        if result.correct:
            streak = game.streak
            st.session_state.flash = ("🎯", f"Correct! +{result.points}" + (f"  ·  🔥 {streak} in a row" if streak > 1 else ""))
        else:
            st.session_state.flash = ("💥", "Not quite. Read the explanation to learn why.")


def take_action(choice: str) -> None:
    game: gl.GameState = st.session_state.game
    result = game.submit_action(choice)
    if result is not None and result.action_correct:
        st.session_state.flash = ("🧭", f"Smart move! +{gl.ACTION_BONUS}")


def next_round() -> None:
    game: gl.GameState = st.session_state.game
    game.next_round()
    if game.finished:
        st.session_state.screen = "results"


# ---------------------------------------------------------------------------
# Small HTML helpers
# ---------------------------------------------------------------------------
def pill(verdict: str) -> str:
    color = VERDICT_COLORS.get(verdict, "#8A94A6")
    return (f'<span class="pill" style="background:{color}22;color:{color};'
            f'border:1px solid {color}">{esc(verdict)}</span>')


def auth_chip(name: str, value: str) -> str:
    color = AUTH_COLORS.get(value, "#8A94A6")
    return (f'<span class="pill" style="background:{color}22;color:{color};border:1px solid {color};'
            f'margin-right:8px">{name}: {esc(value.upper())}</span>')


def role_label(role: str) -> str:
    info = gl.ROLES[role]
    return f"{info['icon']} {info['label']}"


# ---------------------------------------------------------------------------
# Sidebar (collapsed by default) and profile
# ---------------------------------------------------------------------------
def sidebar() -> None:
    with st.sidebar:
        st.markdown(f'<div class="brand">🚀 {esc(APP_NAME)}</div>'
                    f'<div class="brand-sub">{esc(APP_TAGLINE)}</div>', unsafe_allow_html=True)
        st.button("🏠 Home", on_click=go_home, use_container_width=True)
        profile = load_profile()
        st.caption(f"🎖️ Rank: **{pstats.rank_for(profile['xp'])}** · {profile['xp']} XP")
        game = st.session_state.get("game")
        if game is not None and st.session_state.get("screen") == "play":
            st.caption(f"🚀 This mission so far: **{game.total_points} pts**  \nYour XP is updated when the mission ends.")
        st.divider()
        st.caption("Part of the Protect Rockets project")


def profile_panel() -> None:
    profile = load_profile()
    xp = profile["xp"]
    nxt = pstats.next_rank(xp)
    extra = f" · {nxt[1]} XP to <b>{nxt[0]}</b>" if nxt else " · top rank reached!"
    st.markdown(f'<div class="rank">🎖️ Your rank: <b>{pstats.rank_for(xp)}</b> · {xp} XP{extra}</div>',
                unsafe_allow_html=True)
    if hosted():
        st.caption("This online version keeps your rank for this visit only. "
                   "Run it on your own computer to save it between sessions.")
    if profile["games_played"]:
        a, b, c, d = st.columns(4)
        a.metric("Missions flown", profile["games_played"])
        b.metric("Best score", profile["best_score"])
        c.metric("Lifetime accuracy", f"{pstats.lifetime_accuracy(profile):.0%}")
        d.metric("🔥 Streak (best)", f"{profile['current_streak']} ({profile['best_streak']})")


# ---------------------------------------------------------------------------
# Home
# ---------------------------------------------------------------------------
def home_screen() -> None:
    st.markdown(
        f"""<div class="hero"><div class="rocket">🚀</div>
        <h1>Aware <span>Rockets</span></h1>
        <p>Can you spot the phish? Investigate suspicious emails, make the call and protect your campus inbox.</p>
        </div>""", unsafe_allow_html=True)

    st.markdown('<div class="step-title"><b>1</b>Who&#39;s playing?</div>', unsafe_allow_html=True)
    cols = st.columns(3)
    chosen = st.session_state.role
    for col, (key, info) in zip(cols, gl.ROLES.items()):
        with col:
            sel = chosen == key
            st.markdown(
                f'<div class="role-card {"sel" if sel else ""}"><div class="ri">{info["icon"]}</div>'
                f'<div class="rt">{esc(info["label"])}</div><div class="rb">{esc(info["blurb"])}</div></div>',
                unsafe_allow_html=True)
            st.button("✓ Selected" if sel else "Choose", key=f"role_{key}", on_click=choose_role,
                      args=(key,), type="primary" if sel else "secondary", use_container_width=True)

    st.markdown('<div class="step-title"><b>2</b>Launch</div>', unsafe_allow_html=True)
    if chosen:
        st.caption(f"You will get emails written for a **{gl.ROLES[chosen]['label'].lower()}**.")
    else:
        st.caption("Choose who you are above to get emails that fit your campus life.")
    _, mid, _ = st.columns([1, 1.2, 1])
    with mid:
        st.button("🚀 Launch mission", key="launch", type="primary", on_click=start_game,
                  disabled=chosen is None, use_container_width=True)

    st.markdown('<div class="step-title">How the mission works</div>', unsafe_allow_html=True)
    t1, t2, t3, t4 = st.columns(4)
    for col, icon, title, text in (
            (t1, "🔎", "Investigate", "Open the toolkit: check the headers and see where links really go."),
            (t2, "⚖️", "Decide", "Is the email Low Risk or High Risk? Tap the red flags for bonus points."),
            (t3, "🧭", "Act", "Spot a threat? Choose the smart next move to earn extra points."),
            (t4, "🎖️", "Rank up", f"Earn XP and climb from Cadet to Commander. Max {len(gl.ROUND_PLAN) * gl.POINTS_PER_CORRECT} points per mission, plus bonuses.")):
        col.markdown(f'<div class="tile"><div class="ti">{icon}</div><b>{title}</b><span>{text}</span></div>',
                     unsafe_allow_html=True)
    profile_panel()


# ---------------------------------------------------------------------------
# Play: HUD, email window, toolkit
# ---------------------------------------------------------------------------
def hud(game: gl.GameState) -> None:
    nodes = []
    for i in range(game.total_rounds):
        if i < len(game.results):
            cls, label = ("ok", "✓") if game.results[i].correct else ("miss", "✗")
            nodes.append(f'<div class="node {cls}">{label}</div>')
        elif i == game.index:
            nodes.append(f'<div class="node now"><span class="rk">🚀</span>{i + 1}</div>')
        else:
            nodes.append(f'<div class="node">{i + 1}</div>')
    who = role_label(game.role)
    sub = f"<small>Call sign: {esc(game.player_name)}</small>" if game.player_name else "<small>Mission in progress</small>"
    st.markdown(
        f"""<div class="hud"><div class="hud-who">{who}{sub}</div>
        <div class="track">{''.join(nodes)}</div>
        <div class="hud-score"><b>{game.total_points}</b> pts<small>🔥 Streak {game.streak}</small></div></div>""",
        unsafe_allow_html=True)


def email_window(q: dict, game: gl.GameState) -> None:
    initial = esc((q["sender_name"].strip() or "?")[0].upper())
    links = "".join(f'<span>{esc(l["text"])}</span>' for l in q["links"])
    links_html = f'<div class="mail-links">{links}</div>' if links else ""
    me = esc(game.player_name) if game.player_name else "me"
    st.markdown(
        f"""<div class="mail">
        <div class="mail-bar"><span class="d" style="background:#ff5f57"></span><span class="d" style="background:#febc2e"></span><span class="d" style="background:#28c840"></span><span class="t">Inbox · Northfield University</span></div>
        <div class="mail-head"><div class="avatar">{initial}</div><div class="mail-meta">
          <div class="subj">{esc(q["subject"])}</div>
          <div class="from"><b>{esc(q["sender_name"])}</b> &lt;{esc(q["sender_email"])}&gt;</div>
          <div class="to">to {me}</div></div></div>
        <div class="mail-body">{esc(q["body"])}</div>{links_html}</div>""", unsafe_allow_html=True)


def headers_panel(q: dict) -> None:
    st.markdown(f"**From:** `{q['sender_email']}`")
    st.markdown(f"**Reply-To:** `{q.get('reply_to') or q['sender_email']}`")
    auth = q.get("auth", {})
    st.markdown("**Authentication:** " + "".join(
        auth_chip(k.upper(), auth.get(k, "none")) for k in ("spf", "dkim", "dmarc")), unsafe_allow_html=True)
    st.caption("SPF, DKIM and DMARC test whether the sending server is allowed to send for that domain. "
               "A FAIL is a strong warning sign. A PASS only proves the email came from that domain, "
               "so an attacker's own look-alike domain can pass too.")


def links_panel(q: dict) -> None:
    for l in q["links"]:
        st.write(f"Shown as: **{l['text']}**")
        st.code(l["url"], language=None)   # plain text, never a clickable link


def toolkit(q: dict, game: gl.GameState) -> None:
    i = game.index
    st.markdown('<div class="panel-title">🧰 Investigation toolkit</div>', unsafe_allow_html=True)
    if st.toggle("📨 Check sender & headers", key=f"tool_{i}_headers"):
        headers_panel(q)
    if q["links"]:
        if st.toggle("🔗 Inspect links (real destinations)", key=f"tool_{i}_links"):
            links_panel(q)
    else:
        st.caption("🔗 This email has no links to inspect.")

    if st.session_state.get(f"hint_{i}"):
        st.info(gl.HINTS.get(q["focus"], gl.HINTS["language"]))
    else:
        st.button(f"💡 Need a hint? (−{gl.HINT_COST} pts)", key=f"hintbtn_{i}",
                  on_click=use_hint, args=(i,))

    st.pills(f"🚩 Tap the red flags you can see (optional, up to +{gl.BONUS_MAX_PER_ROUND} bonus)",
             options=gl.flag_choices(q), format_func=gl.FLAG_OPTIONS.get,
             selection_mode="multi", key=f"flags_{i}")


def verdict_row(game: gl.GameState) -> None:
    st.markdown(
        f'<div class="ask">{mascot.html("think", 185)}'
        '<div><div class="panel-title">What do you think?</div>'
        '<small>Is this email Low Risk or High Risk?</small></div></div>',
        unsafe_allow_html=True)
    a, b = st.columns(2, gap="medium")
    i = game.index
    a.button("🟢 Low Risk", key=f"verdict_low_{i}", on_click=answer, args=("Low Risk",), use_container_width=True)
    b.button("🔴 High Risk", key=f"verdict_high_{i}", on_click=answer, args=("High Risk",), use_container_width=True)


# ---------------------------------------------------------------------------
# Feedback after answering
# ---------------------------------------------------------------------------
def flags_summary(result: gl.RoundResult) -> None:
    if not result.correct:
        return
    label = gl.FLAG_OPTIONS
    if not result.flags_true:
        if result.flags_selected:
            st.warning("🚩 This email is legitimate, so there were no warning signs to find. No spotter bonus this time.")
        else:
            st.success(f"🔎 Spotter bonus +{result.bonus}: you correctly saw no warning signs.")
        return
    parts = []
    if result.flags_hit:
        parts.append("✅ Spotted: " + ", ".join(label[f] for f in result.flags_hit))
    if result.flags_missed:
        parts.append("⚠️ Missed: " + ", ".join(label[f] for f in result.flags_missed))
    if result.flags_wrong:
        parts.append("❌ Not actually present: " + ", ".join(label[f] for f in result.flags_wrong))
    st.markdown(f"**🔎 Spotter bonus: +{result.bonus} / {gl.BONUS_MAX_PER_ROUND}**  \n" + "  \n".join(parts))


def smart_move(q: dict, game: gl.GameState, result: gl.RoundResult) -> None:
    if not result.action_offered:
        return
    st.markdown("---")
    if not result.action:
        st.markdown(f"**🧭 Smart move: you spotted a threat. What do you do next?** (+{gl.ACTION_BONUS} points)")
        for n, option in enumerate(gl.action_choices(q)):
            st.button(option, key=f"act_{game.index}_{n}", on_click=take_action, args=(option,),
                      use_container_width=True)
    elif result.action_correct:
        st.success(f"🧭 Smart move! +{gl.ACTION_BONUS}. Reporting it protects everyone else on campus too.")
    else:
        st.error(f"🧭 Not the safest choice. Never click, reply to or forward a suspicious email: "
                 f"**{gl.CORRECT_ACTION.lower()}**.")
    st.markdown("---")


def points_chips(result: gl.RoundResult) -> str:
    chips = []
    if result.points:
        chips.append(f'<span class="chip plus">+{result.points} correct call</span>')
    if result.hint_used and result.correct:
        chips.append(f'<span class="chip minus">−{gl.HINT_COST} hint</span>')
    if result.bonus:
        chips.append(f'<span class="chip plus">+{result.bonus} spotter</span>')
    if result.action_bonus:
        chips.append(f'<span class="chip plus">+{result.action_bonus} smart move</span>')
    return "".join(chips)


def feedback_main(q: dict, game: gl.GameState) -> None:
    """Shown right under the email, exactly where the Low/High buttons were."""
    result = game.results[game.index]
    det: detector.DetectionResult = st.session_state.detections[q["id"]]

    if result.correct:
        msg = "Nice catch!" if q["answer"] == "High Risk" else "Good call, this one is genuine."
        st.markdown(f'<div class="banner ok pip">{mascot.html("happy", 165)}'
                    f'<div class="bn"><h3>✅ {msg}</h3>{points_chips(result)}</div></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="banner bad pip">{mascot.html("sad", 165)}'
                    f'<div class="bn"><h3>❌ Not quite</h3>The correct answer was <b>{q["answer"]}</b>.</div></div>',
                    unsafe_allow_html=True)

    a, b, c = st.columns(3)
    a.markdown(f'<div class="vs">{pill(result.player)}<small>You</small></div>', unsafe_allow_html=True)
    b.markdown(f'<div class="vs">{pill(det.verdict)}<small>Detector</small></div>', unsafe_allow_html=True)
    c.markdown(f'<div class="vs">{pill(q["answer"])}<small>Correct</small></div>', unsafe_allow_html=True)

    if not det.complete:
        st.warning(f"Detector check incomplete: {det.message}")
    elif det.verdict == q["answer"] and not result.correct:
        st.info("The detector got this one right.")
    elif det.verdict != q["answer"] and result.correct:
        st.info("🏆 You beat the detector on this one. Rule-based tools can miss subtle cases.")
    elif det.verdict != q["answer"]:
        st.info("Both you and the detector missed this one.")

    smart_move(q, game, result)

    last = game.index == game.total_rounds - 1
    st.button("🏁 See results" if last else "Next email ➜", key="next", type="primary", on_click=next_round,
              use_container_width=True)


def feedback_details(q: dict, game: gl.GameState) -> None:
    """Explanation, warning signs and detector notes (right-hand column)."""
    result = game.results[game.index]
    det: detector.DetectionResult = st.session_state.detections[q["id"]]
    st.markdown("**Why?**")
    st.write(q["explanation"])
    if q["red_flags"]:
        st.markdown("**Warning signs in this email:**")
        for flag in q["red_flags"]:
            st.markdown(f"- {flag}")
    else:
        st.markdown("**Warning signs:** none, this one is legitimate.")
    flags_summary(result)

    if det.findings:
        with st.expander(f"🛡️ What the detector noticed (score {det.score})"):
            for f in det.findings:
                pts = f" (+{f.points})" if f.points else ""
                st.markdown(f"- **{f.label}**{pts}: {f.detail}" if f.detail else f"- **{f.label}**{pts}")


def play_screen() -> None:
    game: gl.GameState | None = st.session_state.game
    if game is None or game.finished:
        st.session_state.screen = "home" if game is None else "results"
        st.rerun()
    q = game.current
    home_button("home_play")
    hud(game)
    st.markdown(f'<div class="level-tag">Email {game.index + 1} of {game.total_rounds} · {q["level"].title()}</div>',
                unsafe_allow_html=True)

    flash = st.session_state.flash
    if flash:
        st.toast(flash[1], icon=flash[0])
        st.session_state.flash = None

    left, right = st.columns([3, 2], gap="large")
    with left:
        email_window(q, game)
        if not game.answered_current:
            verdict_row(game)
        else:
            feedback_main(q, game)
    with right:
        if not game.answered_current:
            toolkit(q, game)
        else:
            feedback_details(q, game)


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
def record_profile(game: gl.GameState) -> None:
    """Add the finished game to the lifetime profile - exactly once per game."""
    if st.session_state.recorded:
        return
    before = load_profile()
    after = pstats.record_game(before, game)
    save_profile(after)
    st.session_state.stats_before, st.session_state.stats_after = before, after
    st.session_state.recorded = True


def results_screen() -> None:
    game: gl.GameState | None = st.session_state.game
    if game is None:
        st.session_state.screen = "home"
        st.rerun()
    record_profile(game)
    home_button("home_results")
    icon, headline = game.mission_status()
    who = f", {game.player_name}" if game.player_name else ""
    st.markdown(
        f'<div class="hero"><div class="rocket">{icon}</div><h1>Mission <span>complete</span>{esc(who)}</h1>'
        f'<p>{esc(headline)}</p></div>', unsafe_allow_html=True)
    a, b, c, d = st.columns(4)
    for col, big, small in ((a, game.score, "Points"), (b, f"+{game.bonus}", "Bonus points"),
                            (c, f"{game.accuracy:.0%}", "Accuracy"),
                            (d, f"{game.correct_count}/{game.total_rounds}", "Correct")):
        col.markdown(f'<div class="stat"><b>{big}</b><span>{small}</span></div>', unsafe_allow_html=True)
    st.write("")
    st.progress(game.accuracy, text="Email classification accuracy")

    det_correct = sum(r.detector_correct for r in game.results)
    st.caption(f"You: {game.correct_count}/{game.total_rounds} correct · "
               f"Detector: {det_correct}/{game.total_rounds} correct")

    before, after = st.session_state.stats_before, st.session_state.stats_after
    if before and after:
        old_rank, new_rank = pstats.rank_for(before["xp"]), pstats.rank_for(after["xp"])
        msg = f"🎖️ +{game.total_points} XP · Rank: **{new_rank}** ({after['xp']} XP) · " \
              f"🔥 Streak: {after['current_streak']} (best {after['best_streak']})"
        if new_rank != old_rank:
            msg = f"🎉 **Rank up! {old_rank} → {new_rank}**  \n" + msg
        st.success(msg)

    checked, total = game.link_check_rate
    habits = []
    if total:
        habits.append(f"🔗 You used the link inspector on {checked} of {total} emails with links. "
                      "Checking where a link really goes is one of the best habits to build.")
    if game.hints_used:
        habits.append(f"💡 Hints used: {game.hints_used} (−{gl.HINT_COST} points each).")
    for h in habits:
        st.caption(h)

    st.info(f"💡 **Learning recommendation:** {game.learning_tip()}")
    st.markdown(f"**{role_label(game.role)} reminders**")
    for tip in game.role_tips():
        st.markdown(f"- {tip}")

    missed = [r for r in game.results if not r.correct]
    if missed:
        st.subheader("Threats and emails you missed")
        bank = {q["id"]: q for q in game.rounds}
        for r in missed:
            q = bank[r.question_id]
            with st.expander(f"{q['subject']}  (you said {r.player}, correct: {r.correct_answer})"):
                st.write(q["explanation"])

    d1, d2, d3 = st.columns(3)
    d1.download_button("⬇ Download results (CSV)", game.to_csv(), "aware_rockets_results.csv",
                       "text/csv", use_container_width=True)
    d2.button("🔁 Play again", key="again", type="primary", on_click=start_game, use_container_width=True)
    d3.button("🔀 Change role", key="change_role", on_click=change_role, use_container_width=True)
    if game.accuracy == 1.0:
        st.balloons()


# (target %, share of the total time, status line): 0-30, 30-60, 60-75, then 75-100
LOAD_STAGES = ((30, .24, "Loading your inbox..."), (60, .27, "Writing the emails..."),
               (75, .27, "Hiding the red flags..."), (100, .22, "Almost ready for liftoff..."))


def load_seconds() -> float:
    try:
        return max(0.0, float(os.environ.get("PHISHGUARD_LOAD_SECONDS", "9")))
    except ValueError:
        return 9.0


def loading_screen() -> None:
    """A short, deliberately fake loading screen. Shows one 'Did you know?' fact the whole time."""
    role = st.session_state.get("role")
    if st.session_state.get("game") is None or role not in gl.ROLES:
        st.session_state.screen = "home"
        st.rerun()
    total = load_seconds()
    home_button("home_loading")
    st.markdown(
        f'<div class="hero"><div class="rocket">🚀</div><h1>Preparing your <span>mission</span></h1>'
        f'<p>{esc(gl.ROLES[role]["label"])} mission</p></div>', unsafe_allow_html=True)
    last = st.session_state.get("last_fact")
    shuffled = facts.pick(role, 10)             # works with any version of facts.py
    fact = next((f for f in shuffled if f != last), shuffled[0])   # never the same fact twice in a row
    st.session_state.last_fact = fact
    st.markdown(
        f'<div class="fact-card"><div class="fk">💡 DID YOU KNOW?</div><div class="ft">{esc(fact)}</div></div>',
        unsafe_allow_html=True)
    status = st.empty()
    bar = st.progress(0, text="0%")
    for _ in range(30):          # blank out leftover home-screen widgets (Streamlit keeps them until the run ends)
        st.empty()
    done = 0
    for target, share, label in LOAD_STAGES:
        status.markdown(f'<div class="load-status">{label}</div>', unsafe_allow_html=True)
        steps = target - done
        for pct in range(done + 1, target + 1):
            if total:
                time.sleep(total * share / steps)
            bar.progress(pct, text=f"{pct}%")
        done = target
    st.session_state.screen = "play"
    st.rerun()


def main() -> None:
    init_state()
    screen = st.session_state.screen
    if screen == "results" and st.session_state.game is not None:
        record_profile(st.session_state.game)    # before the sidebar so its rank is up to date
    sidebar()
    if screen == "loading":
        loading_screen()
    elif screen == "play":
        play_screen()
    elif screen == "results":
        results_screen()
    else:
        home_screen()
    st.markdown('<div class="site-footer">Created · © 2026 by Aryan Rajguru</div>', unsafe_allow_html=True)


main()
