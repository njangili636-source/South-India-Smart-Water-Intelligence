import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import streamlit.components.v1 as components
from datetime import date, timedelta
import hashlib

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="South India Smart Water Intelligence",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# HELPER: SAFE HTML FOR st.markdown
# =====================================================
# st.markdown treats a line indented by 4+ spaces (after a blank line)
# as a Markdown CODE BLOCK. That is what made HTML appear as plain
# text in a white box. This helper removes indentation and blank
# lines so the HTML is always rendered as HTML.

def html_block(markup):
    return "\n".join(
        line.strip()
        for line in markup.strip().splitlines()
        if line.strip()
    )


# =====================================================
# DISTRICT DIRECTORY
# =====================================================

DISTRICTS = {
    "Tamil Nadu": [
        "Ariyalur", "Chengalpattu", "Chennai", "Coimbatore",
        "Cuddalore", "Dharmapuri", "Dindigul", "Erode",
        "Kallakurichi", "Kancheepuram", "Kanniyakumari",
        "Karur", "Krishnagiri", "Madurai", "Mayiladuthurai",
        "Nagapattinam", "Namakkal", "Nilgiris", "Perambalur",
        "Pudukkottai", "Ramanathapuram", "Ranipet", "Salem",
        "Sivaganga", "Tenkasi", "Thanjavur", "Theni",
        "Thoothukudi", "Tiruchirappalli", "Tirunelveli",
        "Tirupathur", "Tiruppur", "Tiruvallur",
        "Tiruvannamalai", "Tiruvarur", "Vellore",
        "Viluppuram", "Virudhunagar"
    ],

    "Telangana": [
        "Adilabad", "Bhadradri Kothagudem", "Hanumakonda",
        "Hyderabad", "Jagtial", "Jangaon",
        "Jayashankar Bhupalpally", "Jogulamba Gadwal",
        "Kamareddy", "Karimnagar", "Khammam",
        "Kumuram Bheem Asifabad", "Mahabubabad",
        "Mahabubnagar", "Mancherial", "Medak",
        "Medchal-Malkajgiri", "Mulugu", "Nagarkurnool",
        "Nalgonda", "Narayanpet", "Nirmal", "Nizamabad",
        "Peddapalli", "Rajanna Sircilla", "Rangareddy",
        "Sangareddy", "Siddipet", "Suryapet",
        "Vikarabad", "Wanaparthy", "Warangal",
        "Yadadri Bhuvanagiri"
    ],

    "Karnataka": [
        "Bagalkot", "Ballari", "Belagavi", "Bengaluru Rural",
        "Bengaluru Urban", "Bidar", "Chamarajanagar",
        "Chikkaballapur", "Chikkamagaluru", "Chitradurga",
        "Dakshina Kannada", "Davanagere", "Dharwad",
        "Gadag", "Hassan", "Haveri", "Kalaburagi",
        "Kodagu", "Kolar", "Koppal", "Mandya", "Mysuru",
        "Raichur", "Ramanagara", "Shivamogga", "Tumakuru",
        "Udupi", "Uttara Kannada", "Vijayanagara",
        "Vijayapura", "Yadgir"
    ],

    "Andhra Pradesh": [
        "Alluri Sitharama Raju", "Anakapalli",
        "Anantapuramu", "Annamayya", "Bapatla",
        "Chittoor", "Dr. B. R. Ambedkar Konaseema",
        "East Godavari", "Eluru", "Guntur", "Kakinada",
        "Krishna", "Kurnool", "Markapuram", "Nandyal",
        "NTR", "Palnadu", "Parvathipuram Manyam",
        "Polavaram", "Prakasam",
        "Sri Potti Sriramulu Nellore",
        "Sri Sathya Sai", "Srikakulam", "Tirupati",
        "Visakhapatnam", "Vizianagaram",
        "West Godavari", "YSR Kadapa"
    ]
}

# =====================================================
# CSS DESIGN
# =====================================================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(circle at 15% 20%, #102c70 0%, transparent 35%),
        radial-gradient(circle at 90% 15%, #500b72 0%, transparent 35%),
        linear-gradient(135deg, #07133f, #10105e, #190638);
    color: white;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 1rem;
    max-width: 1500px;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #07143d, #10104f, #21043c);
    border-right: 1px solid #00d9ff;
}

/* Sidebar text */
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: white !important;
}

/* State and district dropdown */
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    border: 1px solid #00d9ff !important;
    border-radius: 10px !important;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] span,
section[data-testid="stSidebar"] div[data-baseweb="select"] input {
    color: #172033 !important;
    -webkit-text-fill-color: #172033 !important;
    opacity: 1 !important;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] svg {
    fill: #172033 !important;
    color: #172033 !important;
}

/* Dropdown menu */
div[data-baseweb="popover"] {
    background-color: white !important;
}

div[data-baseweb="popover"] * {
    color: #172033 !important;
}

/* Forecast radio buttons */
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    color: white !important;
}

/* Main headings */
h1, h2, h3, h4, p {
    color: white;
}

.main-title {
    font-size: 42px;
    font-weight: 900;
    color: white;
    letter-spacing: 1px;
}

.subtitle {
    font-size: 17px;
    color: #c4d8ff;
}

.eyebrow {
    color: #5df4ff;
    letter-spacing: 5px;
    font-weight: bold;
    font-size: 13px;
}

/* Metric cards */
.metric-card {
    background: linear-gradient(145deg, #ffffff, #e5faff);
    border: 2px solid #00d9ff;
    border-radius: 25px;
    padding: 24px 18px;
    min-height: 165px;
    box-shadow: 0 0 22px rgba(0, 217, 255, 0.18);
    text-align: center;
}

.metric-label {
    color: #547184 !important;
    font-size: 14px;
    font-weight: bold;
    letter-spacing: 1px;
}

.metric-value {
    color: #007f9e !important;
    font-size: 31px;
    font-weight: 900;
    margin-top: 15px;
}

.metric-note {
    color: #668493 !important;
    font-size: 12px;
    margin-top: 8px;
}

/* Demo notice */
.notice {
    background: rgba(255, 255, 255, 0.10);
    border-left: 5px solid #ffc34a;
    border-radius: 13px;
    padding: 17px;
    color: white;
    margin: 15px 0 22px 0;
}

.section-title {
    color: white;
    font-size: 27px;
    font-weight: bold;
    margin-top: 25px;
}

/* Buttons */
div.stButton > button {
    background: linear-gradient(90deg, #007fae, #00c9e8);
    color: white;
    border: 1px solid #5df4ff;
    border-radius: 12px;
    font-weight: bold;
    width: 100%;
}

div.stButton > button:hover {
    background: linear-gradient(90deg, #00c9e8, #6b4cff);
    color: white;
    border: 1px solid white;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 15px;
}

.stTabs [data-baseweb="tab"] {
    color: white !important;
    font-weight: bold;
}

.stTabs [aria-selected="true"] {
    border-bottom-color: #00e5ff !important;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# HERO: ANIMATED 3D-STYLE METALLIC WATER TAP SCENE
# (rendered with components.html so it is real HTML,
#  never treated as Markdown / code)
# =====================================================

hero_tap_scene = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>

* { box-sizing: border-box; }

html, body {
    margin: 0;
    padding: 0;
    height: 100%;
    background: transparent;
    overflow: hidden;
    font-family: "Segoe UI", Arial, sans-serif;
}

.scene {
    position: relative;
    width: 100%;
    height: 100%;
    overflow: hidden;
    border-radius: 25px;
    background:
        radial-gradient(circle at 82% 30%, rgba(0,220,255,0.20), transparent 45%),
        radial-gradient(circle at 8% 95%, rgba(150,60,255,0.30), transparent 45%),
        linear-gradient(110deg, #071b5a, #30208a, #650c78);
    border: 1px solid #00dfff;
    box-shadow: inset 0 0 45px rgba(0,210,255,0.14);
}

/* ---------- Text ---------- */
.text {
    position: absolute;
    left: 32px;
    top: 28px;
    width: 44%;
    z-index: 5;
    pointer-events: none;
}

.eyebrow {
    color: #5df4ff;
    letter-spacing: 5px;
    font-weight: bold;
    font-size: 13px;
}

.title {
    color: #ffffff;
    font-weight: 900;
    letter-spacing: 1px;
    line-height: 1.15;
    font-size: clamp(24px, 3.6vw, 42px);
    margin-top: 10px;
    text-shadow: 0 0 20px rgba(0,220,255,0.35);
}

.subtitle {
    color: #c4d8ff;
    font-size: clamp(13px, 1.5vw, 17px);
    line-height: 1.5;
    margin-top: 14px;
}

/* ---------- Tap stage ---------- */
.stage {
    position: absolute;
    right: 0;
    bottom: 0;
    width: 58%;
    height: 100%;
    z-index: 2;
}

.stage svg {
    width: 100%;
    height: 100%;
    display: block;
    overflow: visible;
}

/* ---------- Bubbles ---------- */
.bokeh {
    position: absolute;
    border-radius: 50%;
    background: rgba(110,240,255,0.35);
    box-shadow: 0 0 12px rgba(0,230,255,0.6);
    opacity: 0;
    z-index: 1;
    animation: floatUp linear infinite;
}

@keyframes floatUp {
    0%   { transform: translateY(0); opacity: 0; }
    20%  { opacity: 0.8; }
    100% { transform: translateY(-130px); opacity: 0; }
}

/* ---------- SVG animation ---------- */
.stream {
    transform-box: fill-box;
    transform-origin: 50% 0%;
    animation: wobble 1.5s ease-in-out infinite alternate;
}

@keyframes wobble {
    from { transform: scaleX(0.94); }
    to   { transform: scaleX(1.09); }
}

.ripple {
    transform-box: fill-box;
    transform-origin: center;
    opacity: 0;
    animation: rip 2.4s ease-out infinite;
}

@keyframes rip {
    0%   { transform: scale(0.12); opacity: 0.95; }
    70%  { opacity: 0.35; }
    100% { transform: scale(2.4); opacity: 0; }
}

.wave {
    animation: waveShift 5s linear infinite;
}

@keyframes waveShift {
    from { transform: translateX(0); }
    to   { transform: translateX(-80px); }
}

.impact-glow {
    transform-box: fill-box;
    transform-origin: center;
    animation: glowPulse 1.2s ease-in-out infinite alternate;
}

@keyframes glowPulse {
    from { transform: scale(0.85); opacity: 0.55; }
    to   { transform: scale(1.15); opacity: 1; }
}

.foam {
    transform-box: fill-box;
    transform-origin: center;
    animation: foamPulse 0.45s ease-in-out infinite alternate;
}

@keyframes foamPulse {
    from { transform: scale(0.8); opacity: 0.55; }
    to   { transform: scale(1.2); opacity: 0.95; }
}

.twinkle {
    transform-box: fill-box;
    transform-origin: center;
    animation: twinkle 2.8s ease-in-out infinite;
}

@keyframes twinkle {
    0%, 100% { transform: scale(0); opacity: 0; }
    50%      { transform: scale(1); opacity: 1; }
}

/* ---------- Small screens ---------- */
@media (max-width: 640px) {
    .text { width: calc(100% - 48px); left: 24px; top: 20px; }
    .eyebrow { font-size: 11px; letter-spacing: 3px; }
    .subtitle { display: none; }
    .stage { width: 100%; height: 64%; }
}

</style>
</head>

<body>

<div class="scene" id="scene">

    <div class="text">
        <div class="eyebrow">AI • WATER • FUTURE</div>
        <div class="title">💧 South India Smart Water Intelligence</div>
        <div class="subtitle">
            Explore district water supply, daily consumption,
            demand forecasts and smart conservation insights.
        </div>
    </div>

    <div class="stage">

        <svg viewBox="0 0 520 340" preserveAspectRatio="xMidYMax meet"
             xmlns="http://www.w3.org/2000/svg">

            <defs>
                <linearGradient id="metalV" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0"   stop-color="#4b5b70"/>
                    <stop offset="0.18" stop-color="#e9f4ff"/>
                    <stop offset="0.38" stop-color="#ffffff"/>
                    <stop offset="0.60" stop-color="#9bb0c6"/>
                    <stop offset="0.85" stop-color="#52627a"/>
                    <stop offset="1"   stop-color="#2b394d"/>
                </linearGradient>

                <linearGradient id="metalH" x1="0" y1="0" x2="1" y2="0">
                    <stop offset="0"   stop-color="#4b5b70"/>
                    <stop offset="0.20" stop-color="#e9f4ff"/>
                    <stop offset="0.40" stop-color="#ffffff"/>
                    <stop offset="0.65" stop-color="#9bb0c6"/>
                    <stop offset="0.90" stop-color="#52627a"/>
                    <stop offset="1"   stop-color="#2b394d"/>
                </linearGradient>

                <radialGradient id="ballG" cx="0.35" cy="0.30" r="0.80">
                    <stop offset="0"   stop-color="#ffffff"/>
                    <stop offset="0.45" stop-color="#b9cadb"/>
                    <stop offset="1"   stop-color="#3f4f64"/>
                </radialGradient>

                <linearGradient id="waterG" x1="0" y1="0" x2="1" y2="0">
                    <stop offset="0"   stop-color="#37b8ff" stop-opacity="0.75"/>
                    <stop offset="0.45" stop-color="#eaffff" stop-opacity="0.98"/>
                    <stop offset="0.70" stop-color="#6fe6ff" stop-opacity="0.90"/>
                    <stop offset="1"   stop-color="#1c7bff" stop-opacity="0.70"/>
                </linearGradient>

                <linearGradient id="poolG" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0"   stop-color="#18b8f2" stop-opacity="0.95"/>
                    <stop offset="0.35" stop-color="#0b6fcf"/>
                    <stop offset="1"   stop-color="#061f66"/>
                </linearGradient>

                <radialGradient id="glowG">
                    <stop offset="0" stop-color="#8ff6ff" stop-opacity="0.75"/>
                    <stop offset="1" stop-color="#8ff6ff" stop-opacity="0"/>
                </radialGradient>

                <pattern id="streak" width="14" height="46"
                         patternUnits="userSpaceOnUse">
                    <rect x="3" y="2" width="2.2" height="22" rx="1.1"
                          fill="#ffffff" opacity="0.85"/>
                    <rect x="8.5" y="18" width="2" height="24" rx="1"
                          fill="#bff6ff" opacity="0.7"/>
                    <animateTransform attributeName="patternTransform"
                                      type="translate" from="0 0" to="0 46"
                                      dur="0.55s" repeatCount="indefinite"/>
                </pattern>

                <filter id="blur4" x="-100%" y="-10%" width="300%" height="120%">
                    <feGaussianBlur stdDeviation="4"/>
                </filter>
            </defs>

            <!-- ============ POOL ============ -->
            <rect x="-3000" y="288" width="6520" height="500" fill="url(#poolG)"/>
            <rect x="-3000" y="288" width="6520" height="4" fill="#bff8ff" opacity="0.65"/>
            <g id="waves"></g>

            <ellipse class="impact-glow" cx="250" cy="297" rx="95" ry="24"
                     fill="url(#glowG)"/>

            <!-- ============ RIPPLES ============ -->
            <g id="ripples" fill="none" stroke-width="2">
                <ellipse class="ripple" cx="250" cy="297" rx="40" ry="11"
                         stroke="#d8fbff" vector-effect="non-scaling-stroke"
                         style="animation-delay:0s"/>
                <ellipse class="ripple" cx="250" cy="297" rx="40" ry="11"
                         stroke="#6fe6ff" vector-effect="non-scaling-stroke"
                         style="animation-delay:0.6s"/>
                <ellipse class="ripple" cx="250" cy="297" rx="40" ry="11"
                         stroke="#ffffff" vector-effect="non-scaling-stroke"
                         style="animation-delay:1.2s"/>
                <ellipse class="ripple" cx="250" cy="297" rx="40" ry="11"
                         stroke="#37b8ff" vector-effect="non-scaling-stroke"
                         style="animation-delay:1.8s"/>
            </g>

            <!-- ============ WATER STREAM ============ -->
            <g class="stream">
                <path d="M238 168 L262 168 L259 297 L241 297 Z"
                      fill="#7fe9ff" opacity="0.35" filter="url(#blur4)"/>
                <path d="M243 168 L257 168 L255 297 L245 297 Z"
                      fill="url(#waterG)"/>
                <path d="M243 168 L257 168 L255 297 L245 297 Z"
                      fill="url(#streak)"/>
            </g>

            <!-- Foam at the impact point -->
            <ellipse class="foam" cx="250" cy="297" rx="22" ry="6"
                     fill="#ffffff" opacity="0.8"/>

            <!-- Droplets / splashes are generated here -->
            <g id="fx"></g>

            <!-- ============ METALLIC TAP ============ -->
            <g id="tap">

                <!-- wall plate -->
                <rect x="500" y="34" width="30" height="78" rx="9" fill="url(#metalH)"/>
                <rect x="494" y="44" width="10" height="58" rx="4" fill="url(#metalH)"/>

                <!-- horizontal pipe -->
                <rect x="330" y="52" width="170" height="42" rx="6" fill="url(#metalV)"/>

                <!-- goose-neck spout (layered strokes = tube shading) -->
                <path d="M345 73 H292 Q250 73 250 118 V152"
                      fill="none" stroke="#2f3d52" stroke-width="44"
                      stroke-linejoin="round"/>
                <path d="M345 73 H292 Q250 73 250 118 V152"
                      fill="none" stroke="#6f8399" stroke-width="38"
                      stroke-linejoin="round"/>
                <path d="M345 73 H292 Q250 73 250 118 V152"
                      fill="none" stroke="#b9cadb" stroke-width="26"
                      stroke-linejoin="round"/>
                <path d="M345 73 H292 Q250 73 250 118 V152"
                      fill="none" stroke="#f4faff" stroke-width="8"
                      stroke-linejoin="round" opacity="0.9"
                      transform="translate(-5 -5)"/>
                <path d="M345 73 H292 Q250 73 250 118 V152"
                      fill="none" stroke="#1d2938" stroke-width="6"
                      stroke-linejoin="round" opacity="0.35"
                      transform="translate(9 9)"/>

                <!-- collar between pipe and spout -->
                <rect x="338" y="44" width="14" height="58" rx="4" fill="url(#metalH)"/>
                <rect x="352" y="48" width="8" height="50" rx="3" fill="url(#metalH)"/>

                <!-- nozzle -->
                <rect x="229" y="146" width="42" height="24" rx="5" fill="url(#metalH)"/>
                <rect x="229" y="158" width="42" height="3" fill="#2b394d" opacity="0.5"/>
                <rect x="233" y="168" width="34" height="5" rx="2" fill="#3a485a"/>

                <!-- valve body and handle -->
                <rect x="382" y="32" width="46" height="24" rx="5" fill="url(#metalH)"/>
                <rect x="395" y="18" width="20" height="16" fill="url(#metalH)"/>
                <rect x="362" y="6" width="86" height="14" rx="7" fill="url(#metalV)"/>
                <circle cx="364" cy="13" r="10" fill="url(#ballG)"/>
                <circle cx="446" cy="13" r="10" fill="url(#ballG)"/>

                <!-- glints -->
                <g transform="translate(244 108)">
                    <path class="twinkle"
                          d="M0 -9 L2 -2 L9 0 L2 2 L0 9 L-2 2 L-9 0 L-2 -2 Z"
                          fill="#ffffff"/>
                </g>
                <g transform="translate(380 62)">
                    <path class="twinkle" style="animation-delay:1.3s"
                          d="M0 -8 L2 -2 L8 0 L2 2 L0 8 L-2 2 L-8 0 L-2 -2 Z"
                          fill="#ffffff"/>
                </g>

            </g>

        </svg>

    </div>

</div>

<script>
(function () {

    var NS = 'http://www.w3.org/2000/svg';
    var IX = 250;   // x where the water lands
    var IY = 297;   // y of the pool surface at the landing point

    var fx = document.getElementById('fx');
    var waves = document.getElementById('waves');
    var scene = document.getElementById('scene');

    function rnd(a, b) { return a + Math.random() * (b - a); }

    function mk(tag, attrs) {
        var e = document.createElementNS(NS, tag);
        for (var k in attrs) { e.setAttribute(k, attrs[k]); }
        return e;
    }

    function removeNode(e) {
        if (e && e.parentNode) { e.parentNode.removeChild(e); }
    }

    /* ---------- surface waves ---------- */
    var cfg = [
        { y: 306, a: 4, o: 0.60, d: '5s', c: '#a8f4ff' },
        { y: 320, a: 5, o: 0.35, d: '7s', c: '#ffffff' },
        { y: 334, a: 6, o: 0.25, d: '9s', c: '#6fe0ff' }
    ];

    cfg.forEach(function (w) {
        var d = 'M-1300 ' + w.y + ' q20 -' + w.a + ' 40 0';
        for (var i = 0; i < 54; i++) { d += ' t40 0'; }
        var p = mk('path', {
            d: d, fill: 'none', stroke: w.c,
            'stroke-width': 2, opacity: w.o, 'class': 'wave'
        });
        p.style.animationDuration = w.d;
        waves.appendChild(p);
    });

    /* ---------- expanding ripple ring ---------- */
    function ripple(x, y, scale, dur) {
        var e = mk('ellipse', {
            cx: x, cy: y, rx: 7, ry: 2, fill: 'none',
            stroke: '#d8fbff', 'stroke-width': 1.4,
            'vector-effect': 'non-scaling-stroke'
        });
        e.style.transformBox = 'fill-box';
        e.style.transformOrigin = 'center';
        fx.appendChild(e);
        var a = e.animate(
            [
                { transform: 'scale(0.4)', opacity: 0.9 },
                { transform: 'scale(' + scale + ')', opacity: 0 }
            ],
            { duration: dur, easing: 'ease-out' }
        );
        a.onfinish = function () { removeNode(e); };
    }

    /* ---------- falling droplet ---------- */
    function drop() {
        var x = IX + rnd(-14, 14);
        var r = rnd(1.4, 2.8);
        var e = mk('ellipse', {
            cx: 0, cy: 0, rx: r * 0.7, ry: r * 1.35, fill: '#e6fbff'
        });
        fx.appendChild(e);

        var y0 = rnd(176, 200);
        var y1 = IY + rnd(-2, 5);

        var a = e.animate(
            [
                { transform: 'translate(' + x + 'px,' + y0 + 'px)', opacity: 0 },
                { transform: 'translate(' + x + 'px,' + (y0 + (y1 - y0) * 0.12) + 'px)',
                  opacity: 0.95, offset: 0.12 },
                { transform: 'translate(' + x + 'px,' + y1 + 'px)', opacity: 0.95 }
            ],
            { duration: rnd(520, 760), easing: 'cubic-bezier(0.5,0,0.9,0.55)' }
        );

        a.onfinish = function () {
            removeNode(e);
            ripple(x, y1, rnd(3, 5), 900);
        };
    }

    /* ---------- splash particle (parabolic jump) ---------- */
    function splash() {
        var vx = rnd(-46, 46);
        var h = rnd(16, 44);
        var dur = rnd(480, 820);
        var sx = IX + rnd(-6, 6);

        var e = mk('circle', {
            cx: 0, cy: 0, r: rnd(1.1, 2.4),
            fill: Math.random() < 0.5 ? '#ffffff' : '#8ff1ff'
        });
        fx.appendChild(e);

        var frames = [];
        var N = 12;
        for (var i = 0; i <= N; i++) {
            var t = i / N;
            frames.push({
                transform: 'translate(' + (sx + vx * t).toFixed(1) + 'px,' +
                           (IY - 4 * h * t * (1 - t)).toFixed(1) + 'px)',
                opacity: t > 0.85 ? (1 - t) / 0.15 : 1
            });
        }

        var a = e.animate(frames, { duration: dur, easing: 'linear' });
        a.onfinish = function () {
            removeNode(e);
            if (Math.abs(vx) > 20) {
                ripple(sx + vx, IY + rnd(-2, 4), rnd(1.5, 2.5), 600);
            }
        };
    }

    setInterval(function () {
        if (!document.hidden) { drop(); }
    }, 130);

    setInterval(function () {
        if (!document.hidden) {
            splash();
            if (Math.random() < 0.5) { splash(); }
        }
    }, 70);

    /* ---------- floating bubbles in the background ---------- */
    for (var i = 0; i < 14; i++) {
        var b = document.createElement('div');
        b.className = 'bokeh';
        var s = rnd(3, 8);
        b.style.width = s + 'px';
        b.style.height = s + 'px';
        b.style.left = rnd(2, 98) + '%';
        b.style.top = rnd(25, 95) + '%';
        b.style.animationDuration = rnd(6, 12) + 's';
        b.style.animationDelay = '-' + rnd(0, 10) + 's';
        scene.appendChild(b);
    }

})();
</script>

</body>
</html>
"""

# =====================================================
# WATERFALL ANIMATION
# =====================================================

water_animation = """
<!DOCTYPE html>
<html>
<head>
<style>

* {
    box-sizing: border-box;
}

body {
    margin: 0;
    background: transparent;
    overflow: hidden;
}

.water-scene {
    height: 310px;
    width: 100%;
    position: relative;
    overflow: hidden;
    border-radius: 24px;

    background:
        radial-gradient(ellipse at 50% 100%, #075f9d 0%, transparent 65%),
        linear-gradient(120deg, #091b55, #17116a, #39065c);

    border: 1px solid rgba(0,220,255,0.5);
}

.scene-title {
    position: absolute;
    top: 22px;
    left: 28px;
    color: #76f5ff;
    font-family: Arial;
    font-size: 12px;
    font-weight: bold;
    letter-spacing: 4px;
    z-index: 5;
}

.scene-heading {
    position: absolute;
    top: 48px;
    left: 28px;
    color: white;
    font-family: Arial;
    font-size: 27px;
    font-weight: 900;
    z-index: 5;
}

.scene-caption {
    position: absolute;
    top: 88px;
    left: 30px;
    color: #d2e9ff;
    font-family: Arial;
    font-size: 13px;
    z-index: 5;
}

/* Falling water */
.waterfall {
    position: absolute;
    top: 0;
    right: 12%;
    width: 34%;
    height: 230px;

    background: linear-gradient(
        90deg,
        rgba(0,160,255,0.05),
        rgba(100,240,255,0.9),
        rgba(255,255,255,0.95),
        rgba(0,190,255,0.6),
        rgba(0,100,255,0.1)
    );

    filter: blur(5px);
    opacity: 0.85;

    animation: waterfallMove 1.8s linear infinite;
}

.waterfall::before,
.waterfall::after {
    content: "";
    position: absolute;
    width: 100%;
    height: 100%;

    background: repeating-linear-gradient(
        180deg,
        transparent 0px,
        rgba(255,255,255,0.85) 12px,
        rgba(0,190,255,0.2) 25px,
        transparent 40px
    );

    animation: waterLines 1s linear infinite;
}

.waterfall::after {
    opacity: 0.5;
    animation-duration: 1.5s;
    transform: translateX(8px);
}

@keyframes waterfallMove {
    from { background-position: 0 0; }
    to { background-position: 0 100px; }
}

@keyframes waterLines {
    from { background-position: 0 0; }
    to { background-position: 0 150px; }
}

/* Water pool */
.pool {
    position: absolute;
    bottom: 0;
    width: 100%;
    height: 95px;

    background: linear-gradient(
        180deg,
        rgba(0,190,255,0.25),
        rgba(0,100,210,0.8),
        #062b76
    );

    border-radius: 50% 50% 0 0;
    box-shadow: 0 -10px 35px rgba(0,220,255,0.65);
}

.wave {
    position: absolute;
    width: 180%;
    height: 70px;
    left: -40%;
    top: 5px;
    border-radius: 45%;
    border-top: 5px solid rgba(180,250,255,0.95);
    animation: waveMove 5s linear infinite;
}

.wave.two {
    top: 20px;
    border-top: 4px solid rgba(0,210,255,0.9);
    animation-duration: 7s;
}

.wave.three {
    top: 35px;
    border-top: 3px solid rgba(255,255,255,0.6);
    animation-duration: 9s;
}

@keyframes waveMove {
    from { transform: translateX(0) rotate(0deg); }
    to { transform: translateX(25%) rotate(8deg); }
}

/* Droplets */
.drop {
    position: absolute;
    width: 9px;
    height: 15px;

    background: linear-gradient(white, #00cfff, #0066ff);
    border-radius: 70% 30% 70% 30%;
    box-shadow: 0 0 15px #00eaff;

    animation: dropFall 2.5s linear infinite;
}

.drop.one { left: 56%; animation-delay: 0s; }
.drop.two { left: 63%; animation-delay: .8s; }
.drop.three { left: 70%; animation-delay: 1.4s; }
.drop.four { left: 77%; animation-delay: .5s; }

@keyframes dropFall {
    0% {
        top: 110px;
        opacity: 0;
        transform: scale(.5);
    }

    30% {
        opacity: 1;
    }

    100% {
        top: 270px;
        opacity: 0;
        transform: scale(1.2);
    }
}

.glow {
    position: absolute;
    right: 10%;
    top: 18%;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: white;
    box-shadow: 0 0 15px 8px #00dfff;
    animation: glowPulse 2s infinite alternate;
}

@keyframes glowPulse {
    from {
        opacity: .3;
        transform: scale(.7);
    }

    to {
        opacity: 1;
        transform: scale(1.4);
    }
}

</style>
</head>

<body>

<div class="water-scene">

    <div class="scene-title">AI • WATER • FUTURE</div>

    <div class="scene-heading">
        Smart Water Flow
    </div>

    <div class="scene-caption">
        Water movement • Demand • Intelligence
    </div>

    <div class="glow"></div>

    <div class="waterfall"></div>

    <div class="drop one"></div>
    <div class="drop two"></div>
    <div class="drop three"></div>
    <div class="drop four"></div>

    <div class="pool">
        <div class="wave"></div>
        <div class="wave two"></div>
        <div class="wave three"></div>
    </div>

</div>

</body>
</html>
"""

# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.markdown(
    html_block(
        """
        <h1 style="font-size:28px;">💧 Water Intelligence</h1>
        <p style="color:#b9c9ed;">South India • District Analytics</p>
        <hr style="border-color:#263c83;">
        """
    ),
    unsafe_allow_html=True
)

st.sidebar.markdown("### Select State")

state = st.sidebar.selectbox(
    "Choose State",
    list(DISTRICTS.keys()),
    label_visibility="collapsed",
    key="state_select"
)

st.sidebar.markdown("### Select District")

district = st.sidebar.selectbox(
    "Choose District",
    DISTRICTS[state],
    label_visibility="collapsed",
    key="district_select"
)

st.sidebar.markdown("### Data Source")

data_source = st.sidebar.radio(
    "Select data source",
    ["Demonstration data", "Upload my CSV"],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 🔮 Forecast Period")

forecast_days = st.sidebar.radio(
    "Choose forecast duration",
    [7, 14, 30],
    format_func=lambda x: f"{x} Days",
    horizontal=True,
    key="forecast_period"
)

st.sidebar.caption("MLD = Million Litres Per Day")

# =====================================================
# DEMONSTRATION DATA
# =====================================================

def create_demo_data(state_name, district_name):

    seed_text = state_name + district_name

    seed = int(
        hashlib.md5(seed_text.encode()).hexdigest()[:8],
        16
    )

    rng = np.random.default_rng(seed)

    today = date.today()

    dates = pd.date_range(
        end=today - timedelta(days=1),
        periods=90,
        freq="D"
    )

    base = 35 + (seed % 3000) / 100

    trend = np.linspace(0, 3, 90)

    seasonal = 3 * np.sin(
        np.arange(90) * 2 * np.pi / 7
    )

    noise = rng.normal(0, 1.5, 90)

    supplied = base + trend + seasonal + noise

    consumed = supplied * rng.uniform(0.72, 0.86, 90)

    return pd.DataFrame({
        "date": dates,
        "water_supplied_mld": np.maximum(supplied, 1),
        "water_consumed_mld": np.maximum(consumed, 1)
    })

# =====================================================
# LOAD DATA
# =====================================================

df = None
is_demo = data_source == "Demonstration data"

if is_demo:

    df = create_demo_data(state, district)

else:

    uploaded_file = st.sidebar.file_uploader(
        "Upload water consumption CSV",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:

            uploaded = pd.read_csv(uploaded_file)

            required_columns = [
                "date",
                "state",
                "district",
                "water_supplied_mld",
                "water_consumed_mld"
            ]

            missing = [
                col for col in required_columns
                if col not in uploaded.columns
            ]

            if missing:

                st.error(
                    "Missing CSV columns: " + ", ".join(missing)
                )

            else:

                uploaded["date"] = pd.to_datetime(
                    uploaded["date"],
                    errors="coerce"
                )

                uploaded["state"] = uploaded["state"].astype(str).str.strip()
                uploaded["district"] = uploaded["district"].astype(str).str.strip()

                uploaded = uploaded.dropna(subset=["date"])

                selected = uploaded[
                    (uploaded["state"].str.casefold() == state.casefold()) &
                    (uploaded["district"].str.casefold() == district.casefold())
                ].copy()

                if not selected.empty:

                    df = selected[
                        [
                            "date",
                            "water_supplied_mld",
                            "water_consumed_mld"
                        ]
                    ]

                else:

                    st.warning(
                        "No records found for this state and district "
                        "in the uploaded CSV."
                    )

        except Exception as e:

            st.error(f"Could not read CSV: {e}")

# =====================================================
# MAIN HERO  (animated metallic water tap)
# =====================================================

components.html(
    hero_tap_scene,
    height=380,
    scrolling=False
)

# Lower waterfall animation (kept as before)
components.html(
    water_animation,
    height=320,
    scrolling=False
)

# =====================================================
# CHECK DATA
# =====================================================

if df is None or df.empty:

    st.warning(
        "No data is available for this district. "
        "Choose demonstration data or upload a matching CSV."
    )

    st.stop()

df = df.sort_values("date").reset_index(drop=True)

df["water_supplied_mld"] = pd.to_numeric(
    df["water_supplied_mld"],
    errors="coerce"
)

df["water_consumed_mld"] = pd.to_numeric(
    df["water_consumed_mld"],
    errors="coerce"
)

df = df.dropna(
    subset=["water_supplied_mld", "water_consumed_mld"]
)

if df.empty:

    st.error("No valid numeric water records were found.")

    st.stop()

# =====================================================
# DEMO NOTICE
# =====================================================

if is_demo:

    st.markdown(
        html_block(
            """
            <div class="notice">
            <b>DEMONSTRATION DATA:</b>
            These figures are simulated for demonstrating the application.
            They are not official, live or measured district statistics.
            </div>
            """
        ),
        unsafe_allow_html=True
    )

# =====================================================
# DISTRICT HEADING
# =====================================================

st.markdown(
    html_block(
        f"""
        <h1 style="font-size:36px;">
        📍 {district} · {state}
        </h1>
        """
    ),
    unsafe_allow_html=True
)

st.caption(
    f"Data Coverage: {df['date'].min().strftime('%d %b %Y')} "
    f"to {df['date'].max().strftime('%d %b %Y')} "
    f"| {len(df)} daily records"
)

# =====================================================
# METRICS
# =====================================================

avg_supplied = df["water_supplied_mld"].mean()
avg_consumed = df["water_consumed_mld"].mean()

gap = avg_supplied - avg_consumed

utilization = (
    avg_consumed / avg_supplied * 100
    if avg_supplied > 0 else 0
)

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(
        html_block(
            f"""
            <div class="metric-card">
            <div class="metric-label">AVERAGE SUPPLIED</div>
            <div class="metric-value">{avg_supplied:.1f} MLD</div>
            <div class="metric-note">Daily water supplied</div>
            </div>
            """
        ),
        unsafe_allow_html=True
    )

with c2:
    st.markdown(
        html_block(
            f"""
            <div class="metric-card">
            <div class="metric-label">AVERAGE CONSUMED</div>
            <div class="metric-value">{avg_consumed:.1f} MLD</div>
            <div class="metric-note">Recorded consumption</div>
            </div>
            """
        ),
        unsafe_allow_html=True
    )

with c3:
    st.markdown(
        html_block(
            f"""
            <div class="metric-card">
            <div class="metric-label">SUPPLY-USE GAP</div>
            <div class="metric-value">{gap:.1f} MLD</div>
            <div class="metric-note">Supplied minus recorded use</div>
            </div>
            """
        ),
        unsafe_allow_html=True
    )

with c4:
    st.markdown(
        html_block(
            f"""
            <div class="metric-card">
            <div class="metric-label">UTILIZATION</div>
            <div class="metric-value">{utilization:.1f}%</div>
            <div class="metric-note">Consumed divided by supplied</div>
            </div>
            """
        ),
        unsafe_allow_html=True
    )

# =====================================================
# TABS
# =====================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Analytics",
    "🔮 AI Forecast",
    "🧪 What-if Lab",
    "💡 Insights"
])

# =====================================================
# ANALYTICS
# =====================================================

with tab1:

    st.markdown(
        '<div class="section-title">Water Consumption Analytics</div>',
        unsafe_allow_html=True
    )

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df["date"],
        y=df["water_supplied_mld"],
        name="Water Supplied",
        line=dict(color="#00dfff", width=3),
        fill="tozeroy",
        fillcolor="rgba(0,223,255,0.08)"
    ))

    fig.add_trace(go.Scatter(
        x=df["date"],
        y=df["water_consumed_mld"],
        name="Water Consumed",
        line=dict(color="#ff75d8", width=3)
    ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=430,
        xaxis_title="Date",
        yaxis_title="Water (MLD)",
        legend=dict(orientation="h", y=1.12)
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Recent Water Records")

    st.dataframe(
        df.tail(10).sort_values("date", ascending=False),
        use_container_width=True,
        hide_index=True
    )

# =====================================================
# FORECAST
# =====================================================

with tab2:

    st.markdown(
        '<div class="section-title">Water Demand Forecast</div>',
        unsafe_allow_html=True
    )

    st.info(
        f"Selected forecast period: {forecast_days} days"
    )

    history = df["water_consumed_mld"].tail(30).to_numpy()

    recent_average = float(np.mean(history[-7:]))

    if len(history) >= 14:
        previous_average = float(np.mean(history[-14:-7]))
    else:
        previous_average = recent_average

    daily_trend = (recent_average - previous_average) / 7

    daily_trend = np.clip(
        daily_trend,
        -recent_average * 0.02,
        recent_average * 0.02
    )

    future_dates = pd.date_range(
        start=pd.Timestamp(df["date"].max()) + pd.Timedelta(days=1),
        periods=forecast_days,
        freq="D"
    )

    forecast_values = []

    for i in range(forecast_days):
        value = recent_average + daily_trend * (i + 1)
        forecast_values.append(max(value, 0))

    forecast_df = pd.DataFrame({
        "date": future_dates,
        "forecast_consumption_mld": forecast_values
    })

    fig2 = go.Figure()

    fig2.add_trace(go.Scatter(
        x=df["date"].tail(30),
        y=df["water_consumed_mld"].tail(30),
        name="Historical Consumption",
        line=dict(color="#00e5ff", width=3)
    ))

    fig2.add_trace(go.Scatter(
        x=forecast_df["date"],
        y=forecast_df["forecast_consumption_mld"],
        name=f"{forecast_days}-Day Forecast",
        line=dict(color="#ff65cf", width=4, dash="dash"),
        mode="lines+markers"
    ))

    fig2.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=430,
        xaxis_title="Date",
        yaxis_title="Water Consumption (MLD)",
        legend=dict(orientation="h", y=1.12)
    )

    st.plotly_chart(fig2, use_container_width=True)

    a, b, c = st.columns(3)

    with a:
        st.metric("Forecast Duration", f"{forecast_days} Days")

    with b:
        st.metric(
            "Average Forecast",
            f"{np.mean(forecast_values):.2f} MLD"
        )

    with c:
        st.metric(
            "Peak Forecast",
            f"{np.max(forecast_values):.2f} MLD"
        )

    st.caption(
        "Forecast method: trend-based statistical baseline using "
        "recent historical consumption. This is not a trained "
        "machine-learning model."
    )

    csv_forecast = forecast_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇️ Download Forecast CSV",
        data=csv_forecast,
        file_name=f"{district}_water_forecast_{forecast_days}_days.csv",
        mime="text/csv"
    )

# =====================================================
# WHAT-IF LAB
# =====================================================

with tab3:

    st.markdown(
        '<div class="section-title">Water Demand Simulation</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Change the expected water consumption and see "
        "how it affects the district water balance."
    )

    change = st.slider(
        "Change in water consumption (%)",
        min_value=-30,
        max_value=50,
        value=10,
        step=5
    )

    simulated_consumption = avg_consumed * (1 + change / 100)

    simulated_gap = avg_supplied - simulated_consumption

    x1, x2, x3 = st.columns(3)

    x1.metric("Current Consumption", f"{avg_consumed:.2f} MLD")

    x2.metric(
        "Simulated Consumption",
        f"{simulated_consumption:.2f} MLD",
        f"{change:+d}%"
    )

    x3.metric("New Supply-Use Gap", f"{simulated_gap:.2f} MLD")

    if simulated_gap < 0:
        st.error(
            "Warning: Simulated consumption is higher than average supply."
        )
    else:
        st.success(
            "The simulated demand remains within the average supply."
        )

# =====================================================
# INSIGHTS
# =====================================================

with tab4:

    st.markdown(
        '<div class="section-title">Smart Water Conservation Insights</div>',
        unsafe_allow_html=True
    )

    if utilization >= 90:
        st.warning(
            "High utilization: closely monitor daily demand "
            "and plan additional supply capacity."
        )

    elif utilization >= 75:
        st.info(
            "Moderate-to-high utilization: monitor demand "
            "and investigate unusual consumption spikes."
        )

    else:
        st.success(
            "Current recorded utilization is relatively low. "
            "Continue monitoring supply and consumption."
        )

    st.markdown("### Recommendations")

    st.write("💧 Monitor daily water consumption patterns.")
    st.write("📊 Compare weekly and monthly water usage.")
    st.write(
        "🔍 Investigate unusual differences between supply and recorded use."
    )
    st.write("🌱 Encourage water conservation practices.")
    st.write("📅 Use demand forecasts to support supply planning.")

    st.caption(
        "The supply-use gap is not automatically proof of physical leakage. "
        "It can also include unbilled use, measurement errors and other losses."
    )

# =====================================================
# FOOTER
# =====================================================

st.markdown("---")

st.markdown(
    html_block(
        """
        <div style="text-align:center; color:#b7d8ff; padding:15px;">
        💧 South India Smart Water Intelligence<br>
        AI • Water Analytics • Forecasting • Conservation
        </div>
        """
    ),
    unsafe_allow_html=True
)