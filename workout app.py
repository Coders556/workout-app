import json
import os
import time
import streamlit as st

# ---------------------------------------------------------
# 1. PAGE CONFIG & ANIMATED CSS STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="Puchu's Animated Glow Up 🌸", page_icon="🌸", layout="centered"
)

st.markdown(
    """
<style>
    .stApp {
        background: linear-gradient(135deg, #fffec7 0%, #fed6e3 100%);
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    .glass-card {
        background: rgba(255, 255, 255, 0.75);
        backdrop-filter: blur(12px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.9);
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(235, 120, 150, 0.2);
    }
    .main-title {
        color: #d85a7f;
        text-align: center;
        font-size: 30px;
        font-weight: 800;
        margin-bottom: 5px;
    }
    .timer-display {
        font-size: 48px;
        font-weight: bold;
        color: #d85a7f;
        text-align: center;
        margin: 15px 0;
    }
    .stat-box {
        background: #ffffff;
        border-radius: 12px;
        padding: 12px;
        text-align: center;
        border: 1px solid #fecdd3;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 2. LOCAL DATA STORAGE
# ---------------------------------------------------------
DATA_FILE = "puchu_progress.json"


def load_progress():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"completed_days": []}


def save_progress(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)


progress_data = load_progress()

# ---------------------------------------------------------
# 3. EXERCISE DATABASE WITH ANIMATION URLS & TIMINGS
# ---------------------------------------------------------
# Online Embeddable Animations/GIFs for Exercises
EXERCISES_DB = {
    "Wall Push-ups": {
        "anim": "https://media4.giphy.com/media/v1.Y2lkPTc5MGI3NjExMjk0bmNpdzR4dmcwM3pzaHY4MmM4MjJoOHFmY2t3NnhyeGw2MHNoeSZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/2yuPBGrg5DagENk59X/giphy.gif",
        "type": "reps",
        "reps": 10,
        "sec_per_rep": 3,
        "desc": "Tones pectoral base for natural breast lift.",
    },
    "Cobra Pose Stretch": {
        "anim": "https://media0.giphy.com/media/v1.Y2lkPTc5MGI3NjExMHV0OHBjbDF5N3g3dWpvOHU2bjFyY2I0djlwZDBxNGFrMXF4aTd3OCZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/wtCA84LS1CfOYIfjvs/giphy.gif",
        "type": "time",
        "duration": 45,
        "desc": "Opens chest and corrects upper-back posture.",
    },
    "Wall Angels": {
        "anim": "https://media2.giphy.com/media/v1.Y2lkPTc5MGI3NjExdmNzNXEyb2Vrc2ViaGc1cnhlNGZ0dm1nZmYxNzd0NWJ6Y3piaWJqZSZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/KxsUEz603HDEx347x7/giphy.gif",
        "type": "reps",
        "reps": 12,
        "sec_per_rep": 2.5,
        "desc": "Pulls shoulders back for an instant posture lift.",
    },
    "Stomach Vacuums": {
        "anim": "https://www.kathysmith.com/wp-content/uploads/2015/10/cat5.gif",
        "type": "time",
        "duration": 30,
        "desc": "Tapers waistline to highlight hipbones.",
    },
    "Side-Lying Leg Lifts": {
        "anim": "https://i0.wp.com/post.healthline.com/wp-content/uploads/2019/07/Side-lying-leg-raises.gif?h=840",
        "type": "reps",
        "reps": 15,
        "sec_per_rep": 2,
        "desc": "Tones side glutes for curvy hourglass hips.",
    },
    "Glute Bridges": {
        "anim": "https://media0.giphy.com/media/v1.Y2lkPTc5MGI3NjExMmN1NXRhcWw4dnBmYzZhZHh3dmNqeDJudHMyMWx6cnZieGowOGp4aSZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/WS7BHNWdQq0yuWpHPY/giphy.gif",
        "type": "reps",
        "reps": 12,
        "sec_per_rep": 2.5,
        "desc": "Lifts lower body without muscle soreness.",
    },
}

# Day Schedule Mapping
DAY_SCHEDULE = {
    1: ["Wall Push-ups", "Cobra Pose Stretch", "Wall Angels"],
    2: ["Stomach Vacuums", "Side-Lying Leg Lifts", "Glute Bridges"],
}

# ---------------------------------------------------------
# 4. APP STATE MANAGEMENT
# ---------------------------------------------------------
if "current_ex_idx" not in st.session_state:
    st.session_state.current_ex_idx = 0
if "is_running" not in st.session_state:
    st.session_state.is_running = False
if "paused" not in st.session_state:
    st.session_state.paused = False

# ---------------------------------------------------------
# 5. UI HEADER & STATS
# ---------------------------------------------------------
st.markdown(
    "<div class='main-title'>Ready to glow today, Puchu? 🌸</div>",
    unsafe_allow_html=True,
)
st.caption("✨ Live Interactive Workout Player with Animations & Timers")

selected_day = st.selectbox(
    "Select Day:",
    options=list(range(1, 31)),
    format_func=lambda x: f"Day {x} Workout",
)
today_list = DAY_SCHEDULE.get(
    (selected_day % 2) if (selected_day % 2) != 0 else 2,
    ["Wall Push-ups", "Stomach Vacuums", "Cobra Pose Stretch"],
)

# Total Stats Calculation
total_ex_count = len(today_list)
total_est_seconds = 0
for ex_name in today_list:
    item = EXERCISES_DB[ex_name]
    if item["type"] == "reps":
        total_est_seconds += int(item["reps"] * item["sec_per_rep"])
    else:
        total_est_seconds += item["duration"]

col_a, col_b, col_c = st.columns(3)
with col_a:
    st.markdown(
        f"<div class='stat-box'><b>Exercises</b><br>{total_ex_count} Items</div>",
        unsafe_allow_html=True,
    )
with col_b:
    st.markdown(
        f"<div class='stat-box'><b>Total Time</b><br>~{total_est_seconds // 60}m {total_est_seconds % 60}s</div>",
        unsafe_allow_html=True,
    )
with col_c:
    st.markdown(
        f"<div class='stat-box'><b>Status</b><br>{'Completed 🎉' if selected_day in progress_data['completed_days'] else 'Pending'}</div>",
        unsafe_allow_html=True,
    )

st.divider()

# ---------------------------------------------------------
# 6. ANIMATED WORKOUT PLAYER
# ---------------------------------------------------------
current_idx = st.session_state.current_ex_idx

if current_idx < len(today_list):
    ex_key = today_list[current_idx]
    ex_data = EXERCISES_DB[ex_key]

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader(
        f"Exercise {current_idx + 1} of {len(today_list)}: {ex_key}"
    )
    st.write(f"💡 *Goal:* {ex_data['desc']}")

    col_anim, col_controls = st.columns([1.2, 1])

    with col_anim:
        st.image(ex_data["anim"], use_container_width=True)


    with col_controls:
        if ex_data["type"] == "reps":
            st.metric(
                label="Target Repetitions", value=f"{ex_data['reps']} Reps"
            )
            st.caption(
                f"Pace: ~{ex_data['sec_per_rep']}s per rep (Human rhythm)"
            )
            total_time_needed = int(ex_data["reps"] * ex_data["sec_per_rep"])
        else:
            st.metric(
                label="Target Duration", value=f"{ex_data['duration']} Seconds"
            )
            total_time_needed = ex_data["duration"]

        st.write("---")

        # Player Controls (Start / Pause / Rest / Skip)
        btn1, btn2 = st.columns(2)
        with btn1:
            if not st.session_state.is_running:
                if st.button("▶️ Start Set", use_container_width=True):
                    st.session_state.is_running = True
                    st.session_state.paused = False
                    st.rerun()
            else:
                if st.button("⏸️ Pause/Rest", use_container_width=True):
                    st.session_state.paused = not st.session_state.paused

        with btn2:
            if st.button("⏭️ Next Exercise", use_container_width=True):
                st.session_state.current_ex_idx += 1
                st.session_state.is_running = False
                st.rerun()

    # Active Live Counter Loop
    if st.session_state.is_running:
        timer_placeholder = st.empty()

        for remaining in range(total_time_needed, -1, -1):
            while st.session_state.paused:
                timer_placeholder.markdown(
                    "<div class='timer-display' style='color:#f59e0b;'>⏸️ Resting... Take your time</div>",
                    unsafe_allow_html=True,
                )
                time.sleep(1)

            if ex_data["type"] == "reps":
                current_rep = int(
                    (total_time_needed - remaining) / ex_data["sec_per_rep"]
                )
                timer_placeholder.markdown(
                    f"<div class='timer-display'>Rep {min(current_rep, ex_data['reps'])} / {ex_data['reps']}</div>",
                    unsafe_allow_html=True,
                )
            else:
                timer_placeholder.markdown(
                    f"<div class='timer-display'>⏱️ {remaining}s</div>",
                    unsafe_allow_html=True,
                )

            time.sleep(1)

        st.session_state.is_running = False
        st.session_state.current_ex_idx += 1
        st.success("Set Complete! Great job 🌸")
        time.sleep(1.5)
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

else:
    # All Workout Exercises Completed
    st.balloons()
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.header("🎉 Workout Completed!")
    st.write(
        f"Puchu has successfully completed all exercises for Day {selected_day}!"
    )

    if selected_day not in progress_data["completed_days"]:
        progress_data["completed_days"].append(selected_day)
        save_progress(progress_data)

    if st.button("🔄 Restart Workout Session"):
        st.session_state.current_ex_idx = 0
        st.session_state.is_running = False
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)