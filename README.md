# GATE CSE Preparation Tracker

A modern Streamlit app for tracking your GATE Computer Science Engineering preparation with persistent SQLite database.

## Features

- 📝 **Daily Entry**: Log study sessions with subject, topics, PYQs, and difficulty
- 📊 **Dashboard**: View metrics, accuracy trends, PYQs distribution, and study time breakdown
- 📖 **Subject Tracker**: Performance by subject with Weak/Average/Strong status indicators
- 🧪 **Mock Test Tracker**: Record and visualize mock test scores over time
- 🔍 **Weak Area Analyzer**: Automatically identify topics with <60% accuracy for focused practice
- 📥 **CSV Export**: Download all data for analysis

## Tech Stack

- Python 3.8+
- Streamlit
- Pandas
- SQLite3
- Plotly

## Setup & Installation

1. **Clone or navigate to the project folder**
   ```bash
   cd "GATE App"
   ```

2. **Create a virtual environment (optional but recommended)**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**
   ```bash
   streamlit run app.py
   ```

The app will open at `http://localhost:8501`

## Database

- **daily_logs**: Stores daily study logs with accuracy calculations
- **mock_tests**: Stores mock test records with performance metrics

Database file (`gate_tracker.db`) is created automatically on first run.

## Usage

### Daily Entry
- Add study sessions with subject, topic, hours, PYQs attempted/correct
- Accuracy is auto-calculated
- Delete entries if needed

### Dashboard
- View total hours, PYQs solved, average accuracy
- Track accuracy trends over time
- See subject-wise PYQ distribution
- Check study time distribution

### Subject Tracker
- Performance stats per subject (total PYQs, avg accuracy)
- Status: 🔴 Weak (<60%), 🟡 Average (60-75%), 🟢 Strong (>75%)

### Mock Test Tracker
- Record mock test scores and metrics
- Visualize score trends
- Track silly mistakes and weak areas

### Weak Area Analyzer
- Auto-identifies topics <60% accuracy
- Subject-wise recommendations
- Export data to CSV

## Files

- `app.py`: Main Streamlit application
- `db.py`: SQLite database operations
- `requirements.txt`: Python dependencies
- `gate_tracker.db`: SQLite database (auto-created)

## Tips

- Update regularly for accurate tracking
- Focus on weak areas identified by the analyzer
- Use CSV export for detailed analysis in Excel/Google Sheets
- Review mock test trends monthly

---

**Built for GATE CSE aspirants. Keep grinding! 💪**
