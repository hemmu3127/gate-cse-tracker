import pandas as pd
from datetime import datetime, timedelta
from io import BytesIO
import json
from typing import Dict, List


class ReportGenerator:
    """Generate comprehensive study reports and summaries."""
    
    def __init__(self):
        self.report_data = {}
    
    def generate_monthly_report(self, logs_df: pd.DataFrame, month: int, year: int) -> Dict:
        """
        Generate monthly performance report.
        
        Args:
            logs_df: DataFrame with study logs
            month: Month number (1-12)
            year: Year
            
        Returns:
            Dictionary with report data
        """
        
        # Filter by month
        logs_df = logs_df.copy()
        logs_df["Date"] = pd.to_datetime(logs_df["Date"])
        monthly_df = logs_df[
            (logs_df["Date"].dt.month == month) & 
            (logs_df["Date"].dt.year == year)
        ]
        
        if len(monthly_df) == 0:
            return {"error": "No data for this month"}
        
        report = {
            "period": f"{datetime(year, month, 1).strftime('%B %Y')}",
            "summary": {
                "total_hours": float(monthly_df["Hours"].sum()),
                "total_pyqs": int(monthly_df["Attempted"].sum()),
                "total_correct": int(monthly_df["Correct"].sum()),
                "avg_accuracy": float(monthly_df["Accuracy"].mean()),
                "total_sessions": len(monthly_df),
                "study_days": monthly_df["Date"].dt.date.nunique(),
            },
            "subject_wise": self._get_subject_analysis(monthly_df),
            "difficulty_wise": self._get_difficulty_analysis(monthly_df),
            "daily_breakdown": self._get_daily_breakdown(monthly_df),
            "trends": self._get_trends(monthly_df),
            "recommendations": self._generate_recommendations(monthly_df)
        }
        
        return report
    
    def _get_subject_analysis(self, df: pd.DataFrame) -> Dict:
        """Get subject-wise analysis."""
        subject_stats = df.groupby("Subject").agg({
            "Hours": "sum",
            "Attempted": "sum",
            "Correct": "sum",
            "Accuracy": "mean"
        }).round(2)
        
        subject_stats["Status"] = subject_stats["Accuracy"].apply(
            lambda x: "Strong" if x >= 75 else ("Average" if x >= 60 else "Weak")
        )
        
        return subject_stats.to_dict(orient="index")
    
    def _get_difficulty_analysis(self, df: pd.DataFrame) -> Dict:
        """Get difficulty-wise analysis."""
        difficulty_stats = df.groupby("Difficulty").agg({
            "Hours": "sum",
            "Attempted": "sum",
            "Accuracy": "mean"
        }).round(2)
        
        return difficulty_stats.to_dict(orient="index")
    
    def _get_daily_breakdown(self, df: pd.DataFrame) -> Dict:
        """Get daily study breakdown."""
        daily_stats = df.groupby("Date").agg({
            "Hours": "sum",
            "Attempted": "sum",
            "Accuracy": "mean"
        }).round(2)
        
        return daily_stats.to_dict(orient="index")
    
    def _get_trends(self, df: pd.DataFrame) -> Dict:
        """Analyze trends over the period."""
        df_sorted = df.sort_values("Date")
        
        first_week = df_sorted.head(7)
        last_week = df_sorted.tail(7)
        
        trends = {
            "start_accuracy": float(first_week["Accuracy"].mean()),
            "end_accuracy": float(last_week["Accuracy"].mean()),
            "improvement": float(last_week["Accuracy"].mean() - first_week["Accuracy"].mean()),
            "start_hours": float(first_week["Hours"].sum()),
            "end_hours": float(last_week["Hours"].sum()),
            "consistency": float(df.groupby("Date").size().mean())
        }
        
        return trends
    
    def _generate_recommendations(self, df: pd.DataFrame) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        # Check weak subjects
        subject_acc = df.groupby("Subject")["Accuracy"].mean()
        weak_subjects = subject_acc[subject_acc < 60].index.tolist()
        
        if weak_subjects:
            recommendations.append(
                f"⚠️ Focus on weak areas: {', '.join(weak_subjects)}. "
                f"Current accuracy < 60%"
            )
        
        # Check difficulty progression
        difficulty_acc = df.groupby("Difficulty")["Accuracy"].mean()
        if "Hard" in difficulty_acc.index and "Easy" in difficulty_acc.index:
            if difficulty_acc["Hard"] < difficulty_acc["Easy"] - 20:
                recommendations.append(
                    "📈 Hard difficulty is significantly lower than Easy. "
                    "Practice more medium-difficulty problems before hard ones."
                )
        
        # Check consistency
        daily_hours = df.groupby("Date")["Hours"].sum()
        if daily_hours.std() > daily_hours.mean() * 0.5:
            recommendations.append(
                "📅 Maintain consistent daily study routine. "
                f"Current variance is high (avg: {daily_hours.mean():.1f}h)"
            )
        
        # Overall progress
        if len(recommendations) == 0:
            avg_acc = df["Accuracy"].mean()
            if avg_acc >= 75:
                recommendations.append("🌟 Excellent performance! Maintain this pace.")
            elif avg_acc >= 60:
                recommendations.append("👍 Good progress. Focus on weak areas to improve further.")
            else:
                recommendations.append("📚 Increase practice volume and focus on fundamentals.")
        
        return recommendations
    
    def generate_progress_summary(self, logs_df: pd.DataFrame, 
                                 tests_df: pd.DataFrame) -> str:
        """
        Generate text-based progress summary.
        
        Args:
            logs_df: Daily logs DataFrame
            tests_df: Mock tests DataFrame
            
        Returns:
            Formatted summary text
        """
        
        # Handle empty test DataFrame
        if len(tests_df) == 0:
            test_stats = "No mock tests recorded yet\n"
        else:
            test_stats = f"""Total Mock Tests: {len(tests_df)}
Average Score: {tests_df["Score"].mean():.1f}/100
Best Score: {tests_df["Score"].max():.1f}
Average Accuracy: {tests_df["Accuracy"].mean():.1f}%
Average Time: {tests_df["Time (min)"].mean():.0f} minutes
"""
        
        summary = f"""
╔════════════════════════════════════════════════╗
║     GATE CSE STUDY PROGRESS REPORT            ║
║     Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}          ║
╚════════════════════════════════════════════════╝

📊 STUDY STATISTICS
{'─' * 50}
Total Study Hours: {logs_df["Hours"].sum():.1f} hours
Total Sessions: {len(logs_df)}
Total PYQs Attempted: {int(logs_df["Attempted"].sum())}
Overall Accuracy: {logs_df["Accuracy"].mean():.1f}%
Average Session Duration: {logs_df["Hours"].mean():.1f} hours

📈 MOCK TEST PERFORMANCE
{'─' * 50}
{test_stats}

📚 SUBJECT-WISE BREAKDOWN
{'─' * 50}
"""
        
        subject_stats = logs_df.groupby("Subject").agg({
            "Hours": "sum",
            "Accuracy": "mean",
            "Attempted": "sum"
        }).round(2).sort_values("Accuracy", ascending=False)
        
        for subject, row in subject_stats.iterrows():
            status = "🟢 Strong" if row["Accuracy"] >= 75 else ("🟡 Average" if row["Accuracy"] >= 60 else "🔴 Weak")
            summary += f"{subject:15} | {row['Accuracy']:6.1f}% | {row['Hours']:5.1f}h | {status}\n"
        
        summary += f"\n{'─' * 50}\n"
        summary += "✅ Keep practicing! Your progress is tracked and improving.\n"
        
        return summary
    
    def export_to_json(self, report_data: Dict) -> str:
        """Export report as JSON string."""
        return json.dumps(report_data, indent=2, default=str)
