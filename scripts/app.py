import sys
import os
from pathlib import Path

# Add parent directory to path to import db.py
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from db import *

st.set_page_config(page_title="GATE CSE Tracker", layout="wide")

init_db()

# Sidebar Navigation
st.sidebar.title("📚 GATE CSE Tracker")
page = st.sidebar.radio("Navigate", ["Dashboard", "Daily Entry", "Subject Tracker", "Mock Test Tracker", "Weak Area Analyzer"])

SUBJECTS = ["Maths", "DBMS", "OS", "CN", "DS", "Algo", "C", "Digital Logic", "COA", "TOC", "Compiler"]
DIFFICULTY = ["Easy", "Medium", "Hard"]

# ============= DASHBOARD PAGE =============
if page == "Dashboard":
    st.title("📊 Dashboard")
    
    logs = get_all_daily_logs()
    if logs:
        df = pd.DataFrame(logs, columns=["ID", "Date", "Subject", "Topic", "Hours", "Attempted", "Correct", "Accuracy", "Difficulty"])
        df["Date"] = pd.to_datetime(df["Date"])
        df = df.sort_values("Date", ascending=False)
        
        # Calculate streak
        def calculate_streak():
            unique_dates = sorted(df["Date"].unique(), reverse=True)
            streak = 0
            today = pd.Timestamp(datetime.now().date())
            for i, d in enumerate(unique_dates):
                expected_date = today - timedelta(days=i)
                if d.date() == expected_date.date():
                    streak += 1
                else:
                    break
            return streak
        
        streak = calculate_streak()
        
        # Metrics Row 1
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("🔥 Study Streak", f"{streak} days")
        col2.metric("📊 Total Hours", f"{df['Hours'].sum():.1f}h")
        col3.metric("📚 Total PYQs", int(df['Attempted'].sum()))
        col4.metric("🎯 Avg Accuracy", f"{df['Accuracy'].mean():.1f}%")
        
        # Weekly Stats
        st.divider()
        st.subheader("📈 Weekly Performance")
        df["Week"] = df["Date"].dt.strftime("%Y-W%U")
        weekly_stats = df.groupby("Week").agg({
            "Hours": "sum",
            "Attempted": "sum",
            "Accuracy": "mean"
        }).round(2)
        
        week_col1, week_col2, week_col3 = st.columns(3)
        if len(weekly_stats) > 0:
            latest_week = weekly_stats.iloc[-1]
            week_col1.metric("This Week Hours", f"{latest_week['Hours']:.1f}h", delta=f"{latest_week['Hours']:.1f}h")
            week_col2.metric("This Week PYQs", int(latest_week['Attempted']))
            week_col3.metric("This Week Accuracy", f"{latest_week['Accuracy']:.1f}%")
        
        # Date range filter
        st.divider()
        st.subheader("🔍 Filter & Analysis")
        col_filter1, col_filter2, col_filter3 = st.columns(3)
        
        with col_filter1:
            view_type = st.radio("View Type", ["All Time", "Last 7 Days", "Last 30 Days", "This Month"], horizontal=True)
        
        if view_type == "Last 7 Days":
            df_filtered = df[df["Date"] >= (pd.Timestamp(datetime.now()) - timedelta(days=7))]
        elif view_type == "Last 30 Days":
            df_filtered = df[df["Date"] >= (pd.Timestamp(datetime.now()) - timedelta(days=30))]
        elif view_type == "This Month":
            df_filtered = df[df["Date"].dt.month == datetime.now().month]
        else:
            df_filtered = df
        
        # Subject Performance Leaderboard
        st.subheader("🏆 Subject Performance Leaderboard")
        subject_perf = df_filtered.groupby("Subject").agg({
            "Accuracy": "mean",
            "Attempted": "sum",
            "Hours": "sum"
        }).round(2).sort_values("Accuracy", ascending=False)
        
        subject_perf["Rank"] = range(1, len(subject_perf) + 1)
        subject_perf["Status"] = subject_perf["Accuracy"].apply(
            lambda x: "🟢 Strong" if x >= 75 else ("🟡 Average" if x >= 60 else "🔴 Weak")
        )
        
        display_subject = subject_perf.reset_index()[["Rank", "Subject", "Accuracy", "Attempted", "Hours", "Status"]]
        st.dataframe(display_subject, width='stretch', hide_index=True)
        
        # Charts
        st.divider()
        st.subheader("📊 Accuracy Trend")
        st.plotly_chart(px.line(df_filtered, x="Date", y="Accuracy", title="Accuracy Over Time", markers=True), width='stretch')
        
        col_chart1, col_chart2 = st.columns(2)
        with col_chart1:
            st.subheader("📚 PYQs Per Subject")
            subject_pyqs = df_filtered.groupby("Subject")["Attempted"].sum().sort_values(ascending=False)
            st.plotly_chart(px.bar(subject_pyqs, title="PYQs Attempted"), width='stretch')
        
        with col_chart2:
            st.subheader("⏱️ Study Time Distribution")
            subject_hours = df_filtered.groupby("Subject")["Hours"].sum()
            st.plotly_chart(px.pie(values=subject_hours.values, names=subject_hours.index, title="Hours by Subject"), width='stretch')
        
        # Study Goal Progress
        st.divider()
        st.subheader("🎯 Daily Study Goals")
        daily_target = 2.0  # hours
        accuracy_target = 75.0  # percent
        
        goal_col1, goal_col2 = st.columns(2)
        
        with goal_col1:
            avg_daily_hours = df_filtered.groupby("Date")["Hours"].sum().mean()
            progress = min(100, (avg_daily_hours / daily_target) * 100)
            st.metric("Daily Hours Goal", f"{avg_daily_hours:.1f}h / {daily_target}h", delta=f"{progress:.0f}%")
            st.progress(progress / 100)
        
        with goal_col2:
            current_acc = df_filtered["Accuracy"].mean()
            acc_progress = (current_acc / accuracy_target) * 100
            st.metric("Accuracy Goal", f"{current_acc:.1f}% / {accuracy_target}%", delta=f"{acc_progress:.0f}%")
            st.progress(min(100, acc_progress) / 100)
    else:
        st.info("No data yet. Start by adding a daily entry!")

# ============= DAILY ENTRY PAGE =============
elif page == "Daily Entry":
    st.title("📝 Daily Study Entry")
    
    logs = get_all_daily_logs()
    today_logs = []
    if logs:
        df = pd.DataFrame(logs, columns=["ID", "Date", "Subject", "Topic", "Hours", "Attempted", "Correct", "Accuracy", "Difficulty"])
        df["Date"] = pd.to_datetime(df["Date"])
        today_logs = df[df["Date"].dt.date == datetime.now().date()]
    
    # Today's Progress Summary
    st.subheader("📊 Today's Progress")
    if len(today_logs) > 0:
        today_col1, today_col2, today_col3, today_col4 = st.columns(4)
        today_col1.metric("Sessions Today", len(today_logs))
        today_col2.metric("Hours Today", f"{today_logs['Hours'].sum():.1f}h")
        today_col3.metric("PYQs Today", int(today_logs['Attempted'].sum()))
        today_col4.metric("Accuracy Today", f"{today_logs['Accuracy'].mean():.1f}%")
        
        st.info(f"✅ Great work! You've completed {len(today_logs)} sessions today.")
    else:
        st.warning("⏳ No sessions recorded yet today. Add your first session!")
    
    st.divider()
    
    # Quick Templates/Presets
    st.subheader("⚡ Quick Entry Templates")
    template_mode = st.radio("Quick Template", ["Custom", "OS Quick", "DBMS Quick", "Algo Quick", "CN Quick"], horizontal=True)
    
    templates = {
        "OS Quick": {"subject": "OS", "topic": "Processes", "hours": 1.0, "pyqs": 5},
        "DBMS Quick": {"subject": "DBMS", "topic": "SQL Queries", "hours": 1.0, "pyqs": 5},
        "Algo Quick": {"subject": "Algo", "topic": "DP", "hours": 1.5, "pyqs": 8},
        "CN Quick": {"subject": "CN", "topic": "TCP/IP", "hours": 1.0, "pyqs": 5}
    }
    
    col1, col2 = st.columns(2)
    with col1:
        date = st.date_input("Date", datetime.now())
        
        if template_mode != "Custom":
            template = templates[template_mode]
            subject = st.selectbox("Subject", SUBJECTS, index=SUBJECTS.index(template["subject"]))
            topic = st.text_input("Topic", value=template["topic"])
            hours = st.number_input("Hours Studied", min_value=0.0, step=0.5, value=template["hours"])
        else:
            subject = st.selectbox("Subject", SUBJECTS)
            topic = st.text_input("Topic", placeholder="e.g., Processes, Deadlock, etc.")
            hours = st.number_input("Hours Studied", min_value=0.0, step=0.5)
    
    with col2:
        if template_mode != "Custom":
            pyqs_attempted = st.number_input("PYQs Attempted", min_value=0, step=1, value=template["pyqs"])
        else:
            pyqs_attempted = st.number_input("PYQs Attempted", min_value=0, step=1)
        
        pyqs_correct = st.number_input("PYQs Correct", min_value=0, step=1)
        difficulty = st.selectbox("Difficulty", DIFFICULTY)
    
    # Auto-calculate accuracy
    if pyqs_attempted > 0:
        accuracy = (pyqs_correct / pyqs_attempted) * 100
        st.info(f"📊 Calculated Accuracy: **{accuracy:.1f}%**")
    
    if st.button("💾 Save Entry", width='stretch'):
        if subject and topic and pyqs_attempted > 0:
            add_daily_log(str(date), subject, topic, hours, pyqs_attempted, pyqs_correct, difficulty)
            st.success("✅ Entry saved successfully!")
            st.balloons()
        else:
            st.error("❌ Please fill all fields (PYQs attempted must be > 0)")
    
    st.divider()
    
    # Recent Topics for Quick Reference
    st.subheader("📚 Recent Topics (Quick Reference)")
    if logs:
        df = pd.DataFrame(logs, columns=["ID", "Date", "Subject", "Topic", "Hours", "Attempted", "Correct", "Accuracy", "Difficulty"])
        recent_topics = df.groupby(["Subject", "Topic"]).agg({"Accuracy": "mean", "Attempted": "sum"}).reset_index()
        recent_topics = recent_topics.drop_duplicates("Topic").head(10)
        
        if len(recent_topics) > 0:
            for idx, row in recent_topics.iterrows():
                col_topic1, col_topic2, col_topic3 = st.columns([2, 1, 1])
                with col_topic1:
                    st.text(f"📌 {row['Subject']} - {row['Topic']}")
                with col_topic2:
                    st.text(f"Accuracy: {row['Accuracy']:.1f}%")
                with col_topic3:
                    st.text(f"Attempts: {int(row['Attempted'])}")
    
    st.divider()
    st.subheader("📋 All Entries")
    logs = get_all_daily_logs()
    if logs:
        df = pd.DataFrame(logs, columns=["ID", "Date", "Subject", "Topic", "Hours", "Attempted", "Correct", "Accuracy", "Difficulty"])
        df["Accuracy"] = df["Accuracy"].round(1)
        
        # Add status column
        df["Status"] = df["Accuracy"].apply(
            lambda x: "🟢 Strong" if x >= 75 else ("🟡 Average" if x >= 60 else "🔴 Weak")
        )
        
        st.dataframe(df[["ID", "Date", "Subject", "Topic", "Hours", "Attempted", "Correct", "Accuracy", "Difficulty", "Status"]], width='stretch', hide_index=True)
        
        st.subheader("🗑️ Delete Entry")
        col_input, col_del = st.columns([2, 1])
        with col_input:
            selected_id = st.number_input("Enter ID to delete", min_value=1, value=1)
        with col_del:
            st.write("")
            if st.button("🗑️ Delete"):
                delete_log(selected_id)
                st.success("✅ Entry deleted!")
                st.rerun()

# ============= SUBJECT TRACKER PAGE =============
elif page == "Subject Tracker":
    st.title("📖 Subject Performance")
    
    logs = get_all_daily_logs()
    if logs:
        df = pd.DataFrame(logs, columns=["ID", "Date", "Subject", "Topic", "Hours", "Attempted", "Correct", "Accuracy", "Difficulty"])
        
        subject_stats = df.groupby("Subject").agg({
            "Attempted": "sum",
            "Accuracy": "mean",
            "Hours": "sum"
        }).round(2)
        
        subject_stats["Status"] = subject_stats["Accuracy"].apply(
            lambda x: "🔴 Weak" if x < 60 else ("🟡 Average" if x < 75 else "🟢 Strong")
        )
        
        st.dataframe(subject_stats, width='stretch')
        
        st.subheader("Weak Areas (< 60% accuracy)")
        weak = subject_stats[subject_stats["Accuracy"] < 60].sort_values("Accuracy")
        if len(weak) > 0:
            st.warning(f"Focus on: {', '.join(weak.index.tolist())}")
        else:
            st.success("No weak areas! 🎉")
    else:
        st.info("No data yet.")

# ============= MOCK TEST TRACKER PAGE =============
elif page == "Mock Test Tracker":
    st.title("🧪 Mock Test Tracker")
    
    # Goal Setting
    st.subheader("🎯 Performance Goals")
    goal_col1, goal_col2, goal_col3 = st.columns(3)
    with goal_col1:
        target_score = st.number_input("Target Score (/100)", min_value=0.0, max_value=100.0, step=1.0, value=85.0)
    with goal_col2:
        target_accuracy = st.number_input("Target Accuracy (%)", min_value=0.0, max_value=100.0, step=1.0, value=80.0)
    with goal_col3:
        target_time = st.number_input("Target Time (minutes)", min_value=0, step=10, value=180)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    with col1:
        test_date = st.date_input("Test Date", datetime.now(), key="test_date")
        score = st.number_input("Score (out of 100)", min_value=0.0, max_value=100.0, step=0.5)
        accuracy = st.number_input("Accuracy (%)", min_value=0.0, max_value=100.0, step=0.5)
    
    with col2:
        time_taken = st.number_input("Time Taken (minutes)", min_value=0, step=10)
        weak_subjects = st.text_input("Weak Subjects (comma-separated)", placeholder="e.g., OS, DBMS, Algo")
        silly_mistakes = st.number_input("Silly Mistakes", min_value=0, step=1)
    
    if st.button("💾 Save Mock Test", width='stretch'):
        if score >= 0 and accuracy >= 0 and time_taken >= 0:
            add_mock_test(str(test_date), score, accuracy, time_taken, weak_subjects, silly_mistakes)
            
            # Performance feedback
            score_status = "✅ Excellent!" if score >= target_score else ("⚠️ Below target" if score < target_score - 5 else "👍 On track")
            accuracy_status = "✅ Excellent!" if accuracy >= target_accuracy else ("⚠️ Below target" if accuracy < target_accuracy - 5 else "👍 On track")
            time_status = "⚡ Good!" if time_taken <= target_time else "⏱️ Slower than target"
            
            st.success(f"✅ Mock test saved! {score_status} {accuracy_status} {time_status}")
            st.balloons()
        else:
            st.error("❌ Please enter valid values")
    
    st.divider()
    
    tests = get_all_mock_tests()
    if tests:
        df_tests = pd.DataFrame(tests, columns=["ID", "Date", "Score", "Accuracy", "Time (min)", "Weak Subjects", "Silly Mistakes"])
        df_tests["Date"] = pd.to_datetime(df_tests["Date"])
        df_tests = df_tests.sort_values("Date", ascending=False)
        
        # Calculate advanced metrics
        avg_score = df_tests['Score'].mean()
        best_score = df_tests['Score'].max()
        worst_score = df_tests['Score'].min()
        avg_accuracy = df_tests['Accuracy'].mean()
        avg_mistakes = df_tests['Silly Mistakes'].mean()
        score_std = df_tests['Score'].std() if len(df_tests) > 1 else 0
        
        # Score improvement
        if len(df_tests) > 1:
            latest_score = df_tests.iloc[0]['Score']
            oldest_score = df_tests.iloc[-1]['Score']
            improvement = ((latest_score - oldest_score) / oldest_score * 100) if oldest_score > 0 else 0
        else:
            improvement = 0
        
        # Performance rating
        if avg_score >= 85:
            rating = "🌟 Excellent"
        elif avg_score >= 75:
            rating = "⭐ Very Good"
        elif avg_score >= 65:
            rating = "👍 Good"
        elif avg_score >= 50:
            rating = "📈 Average"
        else:
            rating = "⚠️ Needs Work"
        
        # Consistency score
        consistency = max(0, 100 - score_std * 5)
        
        # Goal Progress
        st.subheader("🎯 Goal Progress")
        goal_progress_col1, goal_progress_col2, goal_progress_col3 = st.columns(3)
        
        with goal_progress_col1:
            score_progress = (avg_score / target_score) * 100
            st.metric("Score Goal", f"{avg_score:.1f} / {target_score}", delta=f"{score_progress:.0f}%")
            st.progress(min(100, score_progress) / 100)
        
        with goal_progress_col2:
            accuracy_progress = (avg_accuracy / target_accuracy) * 100
            st.metric("Accuracy Goal", f"{avg_accuracy:.1f}% / {target_accuracy}%", delta=f"{accuracy_progress:.0f}%")
            st.progress(min(100, accuracy_progress) / 100)
        
        with goal_progress_col3:
            time_status = "⚡ Within target" if avg_score <= target_time else "⏱️ Over target"
            st.metric("Time Efficiency", f"{avg_score:.0f} min avg", delta=time_status)
        
        st.divider()
        
        # Metrics Row 1
        st.subheader("📊 Performance Metrics")
        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
        
        metric_col1.metric("Avg Score", f"{avg_score:.1f}/100")
        metric_col2.metric("Best Score", f"{best_score:.1f}")
        metric_col3.metric("Avg Accuracy", f"{avg_accuracy:.1f}%")
        metric_col4.metric("Total Tests", len(df_tests))
        
        # Metrics Row 2
        metric_col5, metric_col6, metric_col7, metric_col8 = st.columns(4)
        
        metric_col5.metric("📈 Improvement", f"{improvement:.1f}%", delta=f"{improvement:.1f}%" if improvement > 0 else "")
        metric_col6.metric("🎯 Rating", rating)
        metric_col7.metric("🔄 Consistency", f"{consistency:.1f}%")
        metric_col8.metric("❌ Avg Mistakes", f"{avg_mistakes:.1f}")
        
        # Prediction
        st.divider()
        st.subheader("🔮 Performance Prediction")
        if len(df_tests) >= 3:
            recent_scores = df_tests['Score'].head(3).mean()
            trend = "📈 Improving" if improvement > 0 else ("📉 Declining" if improvement < -5 else "➡️ Stable")
            st.info(f"Based on recent tests: **{recent_scores:.1f}/100** | Trend: {trend}")
        
        st.divider()
        
        st.subheader("📈 Score & Accuracy Trend")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df_tests["Date"], y=df_tests["Score"], mode='lines+markers', name="Score", line=dict(color="blue", width=2)))
        fig.add_trace(go.Scatter(x=df_tests["Date"], y=df_tests["Accuracy"], mode='lines+markers', name="Accuracy (%)", line=dict(color="green", width=2)))
        fig.add_hline(y=target_score, line_dash="dash", line_color="red", annotation_text=f"Target: {target_score}")
        fig.update_layout(title="Score & Accuracy Over Time (with Goals)", xaxis_title="Date", yaxis_title="Value", hovermode="x unified", height=400)
        st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("⏱️ Time vs Performance")
        fig_scatter = px.scatter(df_tests, x="Time (min)", y="Score", color="Accuracy", size="Accuracy", title="Time vs Score", hover_data=["Date"])
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        st.subheader("❌ Silly Mistakes Trend")
        fig_mistakes = px.bar(df_tests, x="Date", y="Silly Mistakes", title="Mistakes Per Test", hover_data=["Score"])
        st.plotly_chart(fig_mistakes, use_container_width=True)
        
        st.divider()
        st.subheader("📋 All Mock Tests")
        display_df = df_tests.copy()
        display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
        display_df["Score Status"] = display_df["Score"].apply(lambda x: "🟢" if x >= target_score else "🟡" if x >= target_score - 10 else "🔴")
        
        st.dataframe(display_df[["ID", "Date", "Score", "Accuracy", "Time (min)", "Score Status", "Weak Subjects", "Silly Mistakes"]], width='stretch', hide_index=True)
        
        st.subheader("🗑️ Delete Test")
        col_input, col_del = st.columns([2, 1])
        with col_input:
            test_id_to_delete = st.number_input("Enter Test ID to delete", min_value=1, value=1)
        with col_del:
            st.write("")
            if st.button("🗑️ Delete"):
                delete_mock_test(test_id_to_delete)
                st.success("✅ Test deleted!")
                st.rerun()
        
        st.divider()
        st.subheader("🔴 Weak Subjects")
        weak_subject_list = []
        for weak in df_tests["Weak Subjects"].dropna():
            if weak.strip():
                weak_subject_list.extend([s.strip() for s in weak.split(",")])
        
        if weak_subject_list:
            weak_count = pd.Series(weak_subject_list).value_counts().reset_index()
            weak_count.columns = ["Subject", "Frequency"]
            st.dataframe(weak_count, width='stretch', hide_index=True)
            st.warning(f"🎯 Focus: {', '.join(weak_count['Subject'].head(3).tolist())}")
        
        st.divider()
        col_csv1, col_csv2 = st.columns(2)
        with col_csv1:
            csv_data = display_df.to_csv(index=False)
            st.download_button(label="📥 Export CSV", data=csv_data, file_name="mock_tests.csv", mime="text/csv")
        
        with col_csv2:
            report = f"Mock Tests: {len(df_tests)} | Avg: {avg_score:.1f} | Best: {best_score:.1f} | Rating: {rating}"
            st.download_button(label="📋 Export Report", data=report, file_name="mock_report.txt", mime="text/plain")
    else:
        st.info("No mock tests yet. Add your first test!")

# ============= WEAK AREA ANALYZER PAGE =============
elif page == "Weak Area Analyzer":
    st.title("🔍 Weak Area Analyzer")
    
    logs = get_all_daily_logs()
    
    if logs:
        df = pd.DataFrame(logs, columns=["ID", "Date", "Subject", "Topic", "Hours", "Attempted", "Correct", "Accuracy", "Difficulty"])
        
        st.subheader("📊 Overall Statistics")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Hours", f"{df['Hours'].sum():.1f}h")
        col2.metric("Total PYQs", int(df['Attempted'].sum()))
        col3.metric("Overall Accuracy", f"{df['Accuracy'].mean():.1f}%")
        col4.metric("Sessions", len(df))
        
        st.divider()
        st.subheader("🔴 Weak Topics (<60% Accuracy)")
        weak_topics = df[df["Accuracy"] < 60].sort_values("Accuracy")
        
        if len(weak_topics) > 0:
            weak_display = weak_topics[["Subject", "Topic", "Accuracy", "Attempted"]].drop_duplicates("Topic")
            st.dataframe(weak_display, width='stretch', hide_index=True)
            
            st.subheader("📋 Subject-wise Analysis")
            weak_subjects_list = weak_topics["Subject"].unique()
            weak_analysis = []
            for subject in weak_subjects_list:
                subject_weak = weak_topics[weak_topics["Subject"] == subject]
                avg_acc = subject_weak["Accuracy"].mean()
                topics_count = len(subject_weak["Topic"].unique())
                weak_analysis.append({
                    "Subject": subject,
                    "Accuracy": f"{avg_acc:.1f}%",
                    "Weak Topics": topics_count,
                    "Status": "🔴 Critical" if avg_acc < 50 else "🟡 Warning"
                })
            
            weak_df = pd.DataFrame(weak_analysis)
            st.dataframe(weak_df, width='stretch', hide_index=True)
            
            st.subheader("🎯 Recommendations")
            for subject in weak_subjects_list:
                avg_acc = weak_topics[weak_topics["Subject"] == subject]["Accuracy"].mean()
                st.warning(f"**{subject}**: {avg_acc:.1f}% - Focus immediately!")
        else:
            st.success("✅ No weak areas! Excellent progress!")
        
        st.divider()
        export_data = df.copy()
        export_data["Date"] = export_data["Date"].astype(str)
        export_data["Status"] = export_data["Accuracy"].apply(lambda x: "🟢 Strong" if x >= 75 else ("🟡 Average" if x >= 60 else "🔴 Weak"))
        
        col_exp1, col_exp2 = st.columns(2)
        with col_exp1:
            csv = export_data.to_csv(index=False)
            st.download_button(label="📥 Export Logs", data=csv, file_name="daily_logs.csv", mime="text/csv")
        with col_exp2:
            summary = f"Total Study: {df['Hours'].sum():.1f}h | PYQs: {int(df['Attempted'].sum())} | Accuracy: {df['Accuracy'].mean():.1f}%"
            st.download_button(label="📋 Export Summary", data=summary, file_name="summary.txt", mime="text/plain")
    else:
        st.info("No data yet.")

# Footer
st.divider()
st.caption("🎯 GATE CSE Preparation Tracker | Enhanced with Productivity Features 💪")
