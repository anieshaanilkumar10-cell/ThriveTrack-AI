import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import date, datetime, timedelta
from wellness_model import train_model, predict_wellness
from database import init_db, save_assessment, get_history, get_habits, mark_habit, get_habit_log, get_streak
from recommendations import make_recommendations

st.set_page_config(page_title="ThriveTrack AI", page_icon="🌿", layout="wide")
init_db()
model, metrics = train_model()

st.markdown("""
<style>
    .main {background: #f7f9fc;}
    .hero {padding: 1.4rem 1.6rem; border-radius: 18px; background: linear-gradient(120deg,#173b68,#5965a8); color:white;}
    .hero h1 {color:white; margin:0;}
    .hero p {color:#e8edff; margin:.35rem 0 0 0;}
    div[data-testid="stMetric"] {background:white; padding:14px; border-radius:14px; border:1px solid #e9edf5;}
    .small-note {color:#64748b; font-size: .85rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>🌿 ThriveTrack AI</h1><p>Your adaptive student wellness and recovery companion</p></div>', unsafe_allow_html=True)
st.caption("A student self-reflection and habit-support prototype. It is not a medical or mental-health diagnostic tool.")

page = st.sidebar.radio("Navigate", ["Dashboard", "Wellness Assessment", "Daily Habits & Streaks", "Progress & Model"])

if page == "Dashboard":
    st.subheader("Your wellness overview")
    history = get_history()
    streak = get_streak()
    habits = get_habits()
    today_log = get_habit_log(date.today().isoformat())
    done = sum(1 for h in habits if today_log.get(h, 0))
    c1,c2,c3 = st.columns(3)
    c1.metric("Current overall streak", f"{streak} days 🔥")
    c2.metric("Today's habits completed", f"{done}/{len(habits)}")
    c3.metric("Saved assessments", len(history))
    if history:
        latest = history[0]
        st.info(f"Latest assessment: **{latest['risk_level']}** · {latest['created_at']}")
        df = pd.DataFrame(history)
        df["date"] = pd.to_datetime(df["created_at"]).dt.date
        st.plotly_chart(px.line(df.sort_values("date"), x="date", y="wellness_score", markers=True,
                                title="Your wellness balance trend", labels={"wellness_score":"Wellness balance score","date":"Date"}),
                        use_container_width=True)
    else:
        st.markdown("### Start with a wellness check-in")
        st.write("Enter a few details about your day to receive a non-clinical wellness pattern assessment and practical suggestions.")
        st.write("Choose **Wellness Assessment** from the left menu to begin.")
    st.markdown("### Today's gentle reminders")
    st.write("• Take a short movement break after a long study session.")
    st.write("• Make time for a calming activity before bedtime.")
    st.write("• Choose a realistic goal rather than trying to complete everything.")
    st.caption("Prototype reminders appear in the app when you open it. Background push notifications are not enabled in this local version.")

elif page == "Wellness Assessment":
    st.subheader("Daily wellness check-in")
    st.write("Enter information about a typical recent day. Use your own judgement; there are no right or wrong answers.")
    with st.form("assessment_form"):
        col1,col2 = st.columns(2)
        with col1:
            sleep = st.slider("Sleep last night (hours)", 0.0, 12.0, 7.0, 0.5)
            study = st.slider("Study / academic work (hours)", 0.0, 16.0, 5.0, 0.5)
            exercise = st.slider("Physical activity (minutes)", 0, 180, 30, 5)
            stress = st.slider("Perceived stress (1 = low, 10 = high)", 1, 10, 5)
        with col2:
            screen = st.slider("Non-study screen time (hours)", 0.0, 12.0, 3.0, 0.5)
            breaks = st.slider("Number of study breaks", 0, 12, 3)
            mood = st.slider("How positive is your mood? (1 = low, 10 = high)", 1, 10, 6)
            deadline = st.selectbox("Academic pressure today", ["Low", "Moderate", "High"])
        submitted = st.form_submit_button("Analyze my wellbeing", type="primary", use_container_width=True)
    if submitted:
        pressure = {"Low":0, "Moderate":1, "High":2}[deadline]
        data = {"sleep_hours":sleep, "study_hours":study, "exercise_minutes":exercise,
                "stress_level":stress, "screen_hours":screen, "study_breaks":breaks,
                "mood_score":mood, "deadline_pressure":pressure}
        result = predict_wellness(model, data)
        st.session_state["last_result"] = (data, result)
        save_assessment(data, result)
        st.success("Your check-in has been saved.")
        a,b,c = st.columns(3)
        a.metric("Pattern category", result["risk_level"])
        b.metric("Wellness balance", f"{result['wellness_score']}/100")
        c.metric("Model confidence", f"{result['confidence']:.0%}")
        st.progress(result["wellness_score"]/100)
        st.markdown("### What this may mean")
        st.write(result["explanation"])
        st.markdown("### Recommendations for you")
        for rec in make_recommendations(data, result):
            st.markdown(f"- {rec}")
        st.caption("The category is an educational model output trained on synthetic demonstration data. It does not assess or diagnose a health condition.")

elif page == "Daily Habits & Streaks":
    st.subheader("Small steps, steady progress")
    st.write("Tick off habits you completed today. The app stores your check-ins locally.")
    habits = get_habits()
    today = date.today().isoformat()
    log = get_habit_log(today)
    streak = get_streak()
    st.metric("Overall consistency streak", f"{streak} days 🔥")
    st.markdown("### Today's wellness habits")
    updated = {}
    for habit in habits:
        updated[habit] = st.checkbox(habit, value=bool(log.get(habit, 0)), key=f"habit_{today}_{habit}")
    if st.button("Save today's habits", type="primary"):
        for habit, done in updated.items():
            mark_habit(today, habit, done)
        st.success("Today's habit progress saved!")
        st.rerun()
    st.markdown("### Reminder ideas")
    st.info("Study break: pause briefly after a focused study block.\n\nMovement: add a short walk or stretch when convenient.\n\nWind-down: set a gentle reminder to prepare for sleep.")
    st.caption("This local prototype displays reminder suggestions when opened; it does not send notifications while the app is closed.")
    st.markdown("### Weekly challenge")
    st.write("Complete at least one recovery-supporting habit on five different days this week. Rest and flexibility count; missed days are not failures.")

elif page == "Progress & Model":
    st.subheader("Progress and model evaluation")
    history = get_history()
    if history:
        df = pd.DataFrame(history)
        df["created_at"] = pd.to_datetime(df["created_at"])
        st.plotly_chart(px.line(df.sort_values("created_at"), x="created_at", y="wellness_score", markers=True,
                                title="Wellness balance over time"), use_container_width=True)
        st.dataframe(df[["created_at","risk_level","wellness_score","sleep_hours","study_hours","stress_level"]].rename(
            columns={"created_at":"Date","risk_level":"Pattern category","wellness_score":"Balance score",
                     "sleep_hours":"Sleep (h)","study_hours":"Study (h)","stress_level":"Stress"}), use_container_width=True)
    else:
        st.info("Complete an assessment to begin building your progress history.")
    st.markdown("### Machine learning validation")
    st.write("Random Forest classification evaluated on a held-out portion of a generated demonstration dataset.")
    m1,m2,m3,m4 = st.columns(4)
    m1.metric("Accuracy", f"{metrics['accuracy']:.2%}")
    m2.metric("Precision (macro)", f"{metrics['precision']:.2%}")
    m3.metric("Recall (macro)", f"{metrics['recall']:.2%}")
    m4.metric("F1-score (macro)", f"{metrics['f1']:.2%}")
    st.warning("Important limitation: the training labels are generated from transparent example rules because no validated, labelled student-wellbeing dataset was supplied. These scores measure agreement with those synthetic rules, not real-world clinical accuracy.")
    st.markdown("### Project innovation")
    st.write("ThriveTrack combines academic workload indicators with recovery habits, then connects the assessment to adaptive suggestions, daily habit tracking and consistency feedback.")

st.sidebar.markdown("---")
st.sidebar.caption("ThriveTrack AI · Mini Project Prototype")
