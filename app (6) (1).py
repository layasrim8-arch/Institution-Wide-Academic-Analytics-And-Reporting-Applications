"""
Institution-wide Academic Analytics and Reporting Application
A professional Streamlit dashboard with login, analytics, and reporting features.
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
import io
from datetime import datetime, timedelta
import random

# ─────────────────────────────────────────────
# PAGE CONFIG (must be first Streamlit call)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="AcademIQ Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# GLOBAL CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

/* ── Root Variables ── */
:root {
    --bg-deep:    #0a0e1a;
    --bg-card:    #111827;
    --bg-hover:   #1a2235;
    --accent-1:   #6366f1;   /* indigo */
    --accent-2:   #22d3ee;   /* cyan   */
    --accent-3:   #f59e0b;   /* amber  */
    --accent-err: #f43f5e;   /* rose   */
    --accent-ok:  #10b981;   /* emerald*/
    --text-main:  #e2e8f0;
    --text-muted: #64748b;
    --border:     rgba(99,102,241,0.18);
    --radius:     14px;
    --shadow:     0 8px 32px rgba(0,0,0,0.45);
}

/* ── Global reset ── */
html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif !important;
    background-color: var(--bg-deep) !important;
    color: var(--text-main) !important;
}

/* ── Hide default Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1120 0%, #111827 100%) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text-main) !important; }

/* ── Sidebar radio buttons as nav ── */
[data-testid="stSidebar"] .stRadio > div {
    gap: 6px !important;
    flex-direction: column !important;
}
[data-testid="stSidebar"] .stRadio label {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 10px 16px !important;
    cursor: pointer;
    transition: all 0.2s ease;
    width: 100%;
    display: block !important;
}
[data-testid="stSidebar"] .stRadio label:hover {
    background: var(--bg-hover) !important;
    border-color: var(--border) !important;
}

/* ── Metric cards ── */
[data-testid="metric-container"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    padding: 20px 24px !important;
    box-shadow: var(--shadow) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
[data-testid="metric-container"]:hover {
    transform: translateY(-3px);
    box-shadow: 0 14px 40px rgba(99,102,241,0.2) !important;
}
[data-testid="stMetricValue"] { color: var(--accent-2) !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: var(--text-muted) !important; font-size: 0.82rem !important; }
[data-testid="stMetricDelta"] { font-size: 0.78rem !important; }

/* ── Card container ── */
.card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 28px 32px;
    box-shadow: var(--shadow);
    margin-bottom: 18px;
    transition: transform 0.2s ease;
}
.card:hover { transform: translateY(-2px); }

/* ── Section heading ── */
.section-title {
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--text-main);
    margin-bottom: 4px;
}
.section-sub {
    font-size: 0.85rem;
    color: var(--text-muted);
    margin-bottom: 20px;
}

/* ── Dashboard banner ── */
.dash-header {
    background: linear-gradient(135deg, #1a1f35 0%, #111827 60%, #0d1525 100%);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 28px 36px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
}
.dash-header::before {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 180px; height: 180px;
    background: radial-gradient(circle, rgba(99,102,241,0.25) 0%, transparent 70%);
    pointer-events: none;
}
.dash-header h1 {
    font-size: 2rem; font-weight: 700;
    background: linear-gradient(90deg, var(--accent-1), var(--accent-2));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin: 0 0 4px 0;
}
.dash-header p { color: var(--text-muted); margin: 0; font-size: 0.9rem; }

/* ── Alert badges ── */
.badge-red   { background: rgba(244,63,94,0.15);  color: #f43f5e; border: 1px solid rgba(244,63,94,0.3);  border-radius: 6px; padding: 2px 10px; font-size: 0.78rem; font-weight: 600; }
.badge-green { background: rgba(16,185,129,0.15); color: #10b981; border: 1px solid rgba(16,185,129,0.3); border-radius: 6px; padding: 2px 10px; font-size: 0.78rem; font-weight: 600; }
.badge-blue  { background: rgba(99,102,241,0.15); color: #818cf8; border: 1px solid rgba(99,102,241,0.3); border-radius: 6px; padding: 2px 10px; font-size: 0.78rem; font-weight: 600; }

/* ── Dataframe ── */
[data-testid="stDataFrame"] { border-radius: var(--radius) !important; overflow: hidden; }
.stDataFrame { background: var(--bg-card) !important; }

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, var(--accent-1), #4f46e5) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 10px 24px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 15px rgba(99,102,241,0.35) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(99,102,241,0.5) !important;
}

/* ── Select / input ── */
.stSelectbox > div > div, .stTextInput > div > div > input {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text-main) !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Login card ── */
.login-wrap {
    max-width: 420px;
    margin: 60px auto 0;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 44px 40px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.6);
}
.login-logo { font-size: 2.8rem; text-align: center; margin-bottom: 6px; }
.login-title { text-align: center; font-size: 1.5rem; font-weight: 700; margin-bottom: 2px; }
.login-sub   { text-align: center; color: var(--text-muted); font-size: 0.85rem; margin-bottom: 28px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# MATPLOTLIB DARK THEME (applied globally)
# ─────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor":  "#111827",
    "axes.facecolor":    "#111827",
    "axes.edgecolor":    "#1e293b",
    "axes.labelcolor":   "#94a3b8",
    "xtick.color":       "#64748b",
    "ytick.color":       "#64748b",
    "text.color":        "#e2e8f0",
    "grid.color":        "#1e293b",
    "grid.linestyle":    "--",
    "grid.alpha":        0.6,
    "font.family":       "DejaVu Sans",
    "legend.facecolor":  "#1a2235",
    "legend.edgecolor":  "#1e293b",
})
PALETTE = ["#6366f1", "#22d3ee", "#f59e0b", "#10b981", "#f43f5e", "#a78bfa", "#fb923c", "#34d399"]

# ─────────────────────────────────────────────
# SAMPLE DATASET
# ─────────────────────────────────────────────
@st.cache_data
def generate_dataset():
    random.seed(42)
    np.random.seed(42)

    departments = ["Computer Science", "Mechanical", "Electronics", "Civil", "Business"]
    subjects    = ["Mathematics", "Physics", "Programming", "English", "Data Science"]

    n = 120
    names_pool = [
        "Aarav Shah","Ananya Iyer","Arjun Mehta","Bhavna Patel","Chirag Nair",
        "Deepika Sharma","Divya Menon","Farhan Ahmed","Geetha Rao","Harsh Gupta",
        "Ishaan Verma","Jaya Krishnan","Kabir Singh","Lavanya Das","Mohan Kumar",
        "Nandita Pillai","Omkar Joshi","Priya Suresh","Rajan Bose","Sneha Raut",
        "Tarun Malhotra","Uma Chandran","Vikram Reddy","Yashika Saxena","Zara Khan",
        "Aditya Kaur","Bhavesh Tiwari","Charu Bajaj","Dhruv Choudhury","Esha Pawar",
        "Faiz Qureshi","Gauri Naik","Hemant Bhatt","Isha Desai","Jay Kulkarni",
        "Kaveri Hegde","Lokesh Pandey","Meera Venkat","Naveen Sinha","Pooja Tripathi",
        "Rohan Sawant","Shalini Nayak","Tanika Ghosh","Ujjwal Misra","Vandana Seth",
        "Wasim Shaikh","Ximena D'Souza","Yamini Subramaniam","Zubin Puri","Aarti Lal",
    ]
    # generate more names by cycling
    all_names = [names_pool[i % len(names_pool)] + (" Jr." if i >= len(names_pool) else "") for i in range(n)]

    rows = []
    for i in range(n):
        dept = random.choice(departments)
        year = random.randint(1, 4)
        marks = {s: int(np.clip(np.random.normal(68, 15), 20, 100)) for s in subjects}
        avg   = round(np.mean(list(marks.values())), 1)
        att   = int(np.clip(np.random.normal(78, 12), 40, 100))
        rows.append({
            "Student ID":   f"STU{1000+i}",
            "Name":         all_names[i],
            "Department":   dept,
            "Year":         year,
            "Attendance %": att,
            **marks,
            "Average Marks": avg,
            "Grade": "A" if avg >= 85 else ("B" if avg >= 70 else ("C" if avg >= 55 else "F")),
        })

    df = pd.DataFrame(rows)

    # Attendance monthly trend (last 6 months)
    months = [(datetime.now() - timedelta(days=30*i)).strftime("%b %Y") for i in range(5, -1, -1)]
    trend  = pd.DataFrame({
        "Month": months,
        "Average Attendance %": [round(np.random.uniform(72, 88), 1) for _ in months],
    })

    return df, subjects, departments, trend

df, SUBJECTS, DEPARTMENTS, TREND_DF = generate_dataset()

# ─────────────────────────────────────────────
# AUTH – USER REGISTRY
# ─────────────────────────────────────────────
USERS = {
    "admin":   {"password": "admin123",   "role": "Admin",   "display": "Administrator"},
    "student": {"password": "student123", "role": "Student", "display": "Student View"},
}

# ─────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────
for key, val in [("logged_in", False), ("username", ""), ("role", ""), ("page", "Student Performance")]:
    if key not in st.session_state:
        st.session_state[key] = val

# ─────────────────────────────────────────────
# HELPER – Figure to Streamlit
# ─────────────────────────────────────────────
def render_fig(fig):
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

def card(content_fn, **kwargs):
    """Wrap content in a styled card div."""
    st.markdown('<div class="card">', unsafe_allow_html=True)
    content_fn(**kwargs)
    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# LOGIN PAGE
# ─────────────────────────────────────────────
def show_login():
    st.markdown("""
    <div class="login-wrap">
        <div class="login-logo">🎓</div>
        <div class="login-title">AcademIQ Analytics</div>
        <div class="login-sub">Institution-wide Academic Intelligence Platform</div>
    </div>
    """, unsafe_allow_html=True)

    # Centre-align the form using columns
    _, col, _ = st.columns([1, 1.2, 1])
    with col:
        st.markdown("<br>", unsafe_allow_html=True)
        username = st.text_input("👤 Username", placeholder="admin  or  student")
        password = st.text_input("🔒 Password", type="password", placeholder="Enter password")
        st.markdown("<br>", unsafe_allow_html=True)
        login_btn = st.button("Sign In →", use_container_width=True)

        if login_btn:
            user = USERS.get(username.strip().lower())
            if user and user["password"] == password:
                st.session_state.logged_in = True
                st.session_state.username  = username
                st.session_state.role      = user["role"]
                st.rerun()
            else:
                st.error("❌ Invalid credentials. Try admin/admin123 or student/student123")

        st.markdown("""
        <div style="text-align:center; margin-top:18px; color:#64748b; font-size:0.78rem;">
        Demo: <b style="color:#818cf8">admin</b> / admin123 &nbsp;|&nbsp; <b style="color:#818cf8">student</b> / student123
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SIDEBAR NAV
# ─────────────────────────────────────────────
def show_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="padding: 20px 0 10px; text-align:center;">
            <span style="font-size:2.2rem;">🎓</span>
            <div style="font-size:1.1rem; font-weight:700; margin-top:6px;">AcademIQ</div>
            <div style="font-size:0.75rem; color:#64748b;">Analytics Platform</div>
        </div>
        <hr style="margin:14px 0;">
        """, unsafe_allow_html=True)

        pages = {
            "📊 Student Performance":   "Student Performance",
            "📅 Attendance Tracking":   "Attendance Tracking",
            "🏛️ Department Comparison": "Department Comparison",
            "📄 Report Generation":     "Report Generation",
        }
        choice = st.radio("Navigation", list(pages.keys()), label_visibility="collapsed")
        st.session_state.page = pages[choice]

        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown(f"""
        <div style="padding:12px 16px; background:rgba(99,102,241,0.08); border-radius:10px; border:1px solid rgba(99,102,241,0.2);">
            <div style="font-size:0.75rem; color:#64748b;">Signed in as</div>
            <div style="font-weight:600; color:#e2e8f0;">{'👑 ' if st.session_state.role=='Admin' else '🎓 '}{st.session_state.username}</div>
            <div style="font-size:0.72rem; color:#6366f1;">{st.session_state.role}</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 Logout", use_container_width=True):
            for k in ["logged_in","username","role","page"]:
                del st.session_state[k]
            st.rerun()

        st.markdown(f"""
        <div style="position:fixed; bottom:20px; left:0; width:250px; text-align:center; color:#334155; font-size:0.7rem;">
            AcademIQ v1.0 · {datetime.now().strftime("%d %b %Y")}
        </div>
        """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DASHBOARD HEADER
# ─────────────────────────────────────────────
def dash_header(title, subtitle):
    st.markdown(f"""
    <div class="dash-header">
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# PAGE 1 – STUDENT PERFORMANCE
# ─────────────────────────────────────────────
def page_student_performance():
    dash_header("📊 Student Performance", "Detailed analytics on marks, grades, and top performers")

    # ── Search & Filter ──
    with st.container():
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1:
            search = st.text_input("🔍 Search by name", placeholder="Type student name…")
        with c2:
            dept_filter = st.selectbox("🏛️ Filter by Department", ["All"] + DEPARTMENTS)
        with c3:
            grade_filter = st.selectbox("🎖️ Grade", ["All", "A", "B", "C", "F"])

    filtered = df.copy()
    if search:
        filtered = filtered[filtered["Name"].str.contains(search, case=False)]
    if dept_filter != "All":
        filtered = filtered[filtered["Department"] == dept_filter]
    if grade_filter != "All":
        filtered = filtered[filtered["Grade"] == grade_filter]

    st.markdown("<br>", unsafe_allow_html=True)

    # ── KPI Metrics ──
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("👥 Total Students",  len(filtered))
    m2.metric("📈 Average Marks",   f"{filtered['Average Marks'].mean():.1f}" if len(filtered) else "—")
    m3.metric("🏆 Top Score",        f"{filtered['Average Marks'].max():.1f}" if len(filtered) else "—")
    m4.metric("🎓 Pass Rate",        f"{(filtered['Grade'] != 'F').mean()*100:.1f}%" if len(filtered) else "—")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts row ──
    col_bar, col_pie = st.columns(2)

    with col_bar:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📚 Subject-wise Average Marks</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Mean score per subject across filtered students</div>', unsafe_allow_html=True)
        if len(filtered):
            avgs = filtered[SUBJECTS].mean()
            fig, ax = plt.subplots(figsize=(6, 3.8))
            bars = ax.bar(SUBJECTS, avgs, color=PALETTE[:len(SUBJECTS)], edgecolor="none", width=0.55)
            ax.bar_label(bars, fmt="%.1f", color="#e2e8f0", fontsize=9, padding=4)
            ax.set_ylim(0, 105)
            ax.axhline(50, color="#f43f5e", linewidth=1, linestyle="--", alpha=0.6)
            ax.set_ylabel("Avg Marks")
            ax.grid(axis="y")
            plt.xticks(rotation=15, ha="right", fontsize=9)
            plt.tight_layout()
            render_fig(fig)
        else:
            st.info("No data for selected filters.")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_pie:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">🎖️ Grade Distribution</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Proportion of students per grade band</div>', unsafe_allow_html=True)
        if len(filtered):
            grade_counts = filtered["Grade"].value_counts()
            fig, ax = plt.subplots(figsize=(5, 3.8))
            wedge_colors = {"A": "#10b981", "B": "#6366f1", "C": "#f59e0b", "F": "#f43f5e"}
            colors = [wedge_colors.get(g, "#94a3b8") for g in grade_counts.index]
            wedges, texts, autotexts = ax.pie(
                grade_counts, labels=grade_counts.index,
                colors=colors, autopct="%1.1f%%",
                startangle=140, pctdistance=0.82,
                wedgeprops={"edgecolor": "#0a0e1a", "linewidth": 2},
            )
            for at in autotexts:
                at.set_fontsize(9)
                at.set_color("#e2e8f0")
            centre = plt.Circle((0, 0), 0.55, fc="#111827")
            ax.add_patch(centre)
            ax.text(0, 0, f"{len(filtered)}\nStudents", ha="center", va="center",
                    fontsize=10, color="#e2e8f0", fontweight="bold")
            plt.tight_layout()
            render_fig(fig)
        else:
            st.info("No data.")
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Top Performers ──
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🏆 Top 10 Performers</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Ranked by average marks</div>', unsafe_allow_html=True)
    if len(filtered):
        top10 = filtered.nlargest(10, "Average Marks")[["Student ID","Name","Department","Year","Average Marks","Grade"]].reset_index(drop=True)
        top10.index += 1
        st.dataframe(top10, use_container_width=True)
    else:
        st.info("No students match the filters.")
    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# PAGE 2 – ATTENDANCE TRACKING
# ─────────────────────────────────────────────
def page_attendance():
    dash_header("📅 Attendance Tracking", "Monitor attendance rates and identify at-risk students")

    c1, c2 = st.columns(2)
    with c1:
        dept_filter = st.selectbox("🏛️ Department", ["All"] + DEPARTMENTS)
    with c2:
        threshold = st.slider("⚠️ Alert threshold (%)", 50, 90, 75)

    filt = df.copy()
    if dept_filter != "All":
        filt = filt[filt["Department"] == dept_filter]

    st.markdown("<br>", unsafe_allow_html=True)

    # KPI row
    below = filt[filt["Attendance %"] < threshold]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("👥 Students",           len(filt))
    m2.metric("📊 Avg Attendance",      f"{filt['Attendance %'].mean():.1f}%")
    m3.metric(f"⚠️ Below {threshold}%", len(below), delta=f"-{len(below)} at risk", delta_color="inverse")
    m4.metric("✅ Good Standing",        len(filt) - len(below))

    st.markdown("<br>", unsafe_allow_html=True)

    col_line, col_hist = st.columns(2)

    with col_line:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📈 Monthly Attendance Trend</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(6, 3.6))
        ax.plot(TREND_DF["Month"], TREND_DF["Average Attendance %"],
                marker="o", color="#6366f1", linewidth=2.5, markersize=7)
        ax.fill_between(range(len(TREND_DF)), TREND_DF["Average Attendance %"],
                         alpha=0.12, color="#6366f1")
        ax.axhline(threshold, color="#f43f5e", linewidth=1.5, linestyle="--", label=f"Threshold {threshold}%")
        ax.set_xticks(range(len(TREND_DF)))
        ax.set_xticklabels(TREND_DF["Month"], rotation=15, ha="right", fontsize=8)
        ax.set_ylabel("Attendance %")
        ax.set_ylim(60, 100)
        ax.legend(fontsize=8)
        ax.grid(axis="y")
        plt.tight_layout()
        render_fig(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_hist:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📊 Attendance Distribution</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(6, 3.6))
        ax.hist(filt["Attendance %"], bins=15, color="#22d3ee", edgecolor="#0a0e1a", alpha=0.85)
        ax.axvline(threshold, color="#f43f5e", linewidth=2, linestyle="--", label=f"Threshold")
        ax.set_xlabel("Attendance %")
        ax.set_ylabel("Students")
        ax.legend(fontsize=8)
        ax.grid(axis="y")
        plt.tight_layout()
        render_fig(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    # At-risk table
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">🚨 Students Below {threshold}% Attendance</div>', unsafe_allow_html=True)
    if len(below):
        show = below[["Student ID","Name","Department","Year","Attendance %"]].sort_values("Attendance %").reset_index(drop=True)
        show.index += 1
        # colour attendance column red
        styled = show.style.applymap(
            lambda v: "color: #f43f5e; font-weight: 600;" if isinstance(v, (int, float)) and v < threshold else "",
            subset=["Attendance %"]
        )
        st.dataframe(styled, use_container_width=True)
    else:
        st.success(f"🎉 All students are above {threshold}% attendance!")
    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# PAGE 3 – DEPARTMENT COMPARISON
# ─────────────────────────────────────────────
def page_department():
    dash_header("🏛️ Department Comparison", "Benchmarking performance metrics across all departments")

    dept_stats = df.groupby("Department").agg(
        Students=("Student ID", "count"),
        Avg_Marks=("Average Marks", "mean"),
        Pass_Rate=("Grade", lambda x: (x != "F").mean() * 100),
        Avg_Attendance=("Attendance %", "mean"),
    ).round(1).reset_index()

    # KPI cards for each dept
    cols = st.columns(len(DEPARTMENTS))
    for i, row in dept_stats.iterrows():
        with cols[i]:
            st.metric(row["Department"].replace(" ", "\n"), f"{row['Avg_Marks']}",
                      delta=f"{row['Pass_Rate']}% pass")

    st.markdown("<br>", unsafe_allow_html=True)

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📊 Avg Marks & Pass Rate by Department</div>', unsafe_allow_html=True)
        fig, ax1 = plt.subplots(figsize=(6.5, 4))
        x = np.arange(len(dept_stats))
        w = 0.4
        bars = ax1.bar(x - w/2, dept_stats["Avg_Marks"], w, label="Avg Marks", color="#6366f1", edgecolor="none")
        ax2 = ax1.twinx()
        ax2.bar(x + w/2, dept_stats["Pass_Rate"], w, label="Pass Rate %", color="#22d3ee", edgecolor="none", alpha=0.85)
        ax1.set_xticks(x)
        ax1.set_xticklabels([d.split()[0] for d in dept_stats["Department"]], fontsize=9)
        ax1.set_ylabel("Avg Marks", color="#6366f1")
        ax2.set_ylabel("Pass Rate %", color="#22d3ee")
        ax1.set_ylim(0, 110)
        ax2.set_ylim(0, 115)
        ax1.grid(axis="y", alpha=0.4)
        lines1, lbs1 = ax1.get_legend_handles_labels()
        lines2, lbs2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, lbs1 + lbs2, fontsize=8, loc="lower right")
        plt.tight_layout()
        render_fig(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_b:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">👥 Student Count & Attendance</div>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(6.5, 4))
        x = np.arange(len(dept_stats))
        ax.bar(x, dept_stats["Students"], color=PALETTE[:len(dept_stats)], edgecolor="none", width=0.5)
        for i, (s, a) in enumerate(zip(dept_stats["Students"], dept_stats["Avg_Attendance"])):
            ax.text(i, s + 0.3, f"Att: {a}%", ha="center", fontsize=8, color="#94a3b8")
        ax.set_xticks(x)
        ax.set_xticklabels([d.split()[0] for d in dept_stats["Department"]], fontsize=9)
        ax.set_ylabel("Student Count")
        ax.grid(axis="y", alpha=0.4)
        plt.tight_layout()
        render_fig(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    # Subject heatmap by department
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">🔥 Subject Performance Heatmap</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Average marks per subject per department</div>', unsafe_allow_html=True)
    heat_data = df.groupby("Department")[SUBJECTS].mean().round(1)
    fig, ax = plt.subplots(figsize=(10, 3.5))
    sns.heatmap(heat_data, annot=True, fmt=".1f", cmap="coolwarm",
                linewidths=0.5, linecolor="#0a0e1a", ax=ax,
                cbar_kws={"shrink": 0.7}, annot_kws={"fontsize": 9})
    ax.set_xlabel("")
    ax.set_ylabel("")
    plt.xticks(rotation=15, ha="right", fontsize=9)
    plt.yticks(rotation=0, fontsize=9)
    plt.tight_layout()
    render_fig(fig)
    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# PAGE 4 – REPORT GENERATION
# ─────────────────────────────────────────────
def page_reports():
    dash_header("📄 Report Generation", "Generate and download individual or batch student reports")

    col_sel, col_dept = st.columns([2, 2])
    with col_dept:
        dept_r = st.selectbox("🏛️ Filter Department", ["All"] + DEPARTMENTS)
    filt_r = df if dept_r == "All" else df[df["Department"] == dept_r]

    with col_sel:
        student_name = st.selectbox("👤 Select Student", sorted(filt_r["Name"].unique()))

    stu = filt_r[filt_r["Name"] == student_name].iloc[0]

    st.markdown("<br>", unsafe_allow_html=True)

    # Profile card
    st.markdown(f"""
    <div class="card" style="display:flex; gap:32px; align-items:flex-start;">
        <div style="font-size:4rem; line-height:1;">🎓</div>
        <div>
            <div style="font-size:1.5rem; font-weight:700; color:#e2e8f0;">{stu['Name']}</div>
            <div style="color:#64748b; font-size:0.85rem; margin:4px 0 12px;">{stu['Student ID']} &nbsp;·&nbsp; Year {stu['Year']}</div>
            <div style="display:flex; gap:10px; flex-wrap:wrap;">
                <span class="badge-blue">🏛️ {stu['Department']}</span>
                <span class="{'badge-green' if stu['Grade'] != 'F' else 'badge-red'}">Grade {stu['Grade']}</span>
                <span class="{'badge-red' if stu['Attendance %'] < 75 else 'badge-green'}">📅 {stu['Attendance %']}% Attendance</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Marks breakdown
    col_marks, col_radar = st.columns(2)

    with col_marks:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">📚 Subject-wise Marks</div>', unsafe_allow_html=True)
        marks_df = pd.DataFrame({"Subject": SUBJECTS, "Marks": [stu[s] for s in SUBJECTS]})
        fig, ax = plt.subplots(figsize=(5.5, 3.5))
        colors_ = ["#10b981" if m >= 75 else ("#f59e0b" if m >= 50 else "#f43f5e") for m in marks_df["Marks"]]
        bars = ax.barh(marks_df["Subject"], marks_df["Marks"], color=colors_, edgecolor="none", height=0.55)
        ax.bar_label(bars, fmt="%d", color="#e2e8f0", fontsize=9, padding=4)
        ax.axvline(50, color="#f43f5e", linewidth=1, linestyle="--", alpha=0.5)
        ax.set_xlim(0, 110)
        ax.set_xlabel("Marks")
        ax.grid(axis="x", alpha=0.4)
        plt.tight_layout()
        render_fig(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_radar:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">🕸️ Performance Radar</div>', unsafe_allow_html=True)
        cats  = SUBJECTS
        vals  = [stu[s] for s in cats]
        N     = len(cats)
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        vals_r = vals + [vals[0]]
        angles += angles[:1]

        fig, ax = plt.subplots(figsize=(5, 4), subplot_kw={"polar": True})
        ax.set_facecolor("#111827")
        fig.patch.set_facecolor("#111827")
        ax.plot(angles, vals_r, color="#6366f1", linewidth=2)
        ax.fill(angles, vals_r, color="#6366f1", alpha=0.25)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(cats, color="#94a3b8", fontsize=9)
        ax.set_ylim(0, 100)
        ax.set_yticks([25, 50, 75, 100])
        ax.set_yticklabels(["25", "50", "75", "100"], color="#64748b", fontsize=7)
        ax.grid(color="#1e293b")
        ax.spines["polar"].set_color("#1e293b")
        plt.tight_layout()
        render_fig(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    # Detailed info table
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">📋 Full Academic Record</div>', unsafe_allow_html=True)
    detail = pd.DataFrame({
        "Field":  ["Student ID","Name","Department","Year","Attendance %","Average Marks","Grade"] + SUBJECTS,
        "Value":  [str(stu[f]) for f in ["Student ID","Name","Department","Year","Attendance %","Average Marks","Grade"]] + [str(stu[s]) for s in SUBJECTS]
    })
    st.dataframe(detail, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Download buttons
    col_d1, col_d2, _ = st.columns([1, 1, 2])
    with col_d1:
        csv_single = pd.DataFrame([stu]).to_csv(index=False)
        st.download_button(
            "⬇️ Download This Student",
            csv_single,
            file_name=f"{stu['Student ID']}_{stu['Name'].replace(' ','_')}_report.csv",
            mime="text/csv",
        )
    with col_d2:
        csv_all = filt_r.to_csv(index=False)
        st.download_button(
            "⬇️ Download Full Dataset",
            csv_all,
            file_name=f"academic_report_{dept_r}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
        )

# ─────────────────────────────────────────────
# MAIN ROUTER
# ─────────────────────────────────────────────
def main():
    if not st.session_state.logged_in:
        show_login()
        return

    show_sidebar()

    page = st.session_state.page
    with st.spinner("Loading…"):
        if page == "Student Performance":
            page_student_performance()
        elif page == "Attendance Tracking":
            page_attendance()
        elif page == "Department Comparison":
            page_department()
        elif page == "Report Generation":
            page_reports()


if __name__ == "__main__":
    main()
