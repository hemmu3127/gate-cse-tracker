# Render Deployment Guide - GATE CSE Tracker

## Prerequisites
- GitHub account with your repository pushed
- Render account (https://render.com)

## Step-by-Step Deployment

### 1. Push Code to GitHub
```bash
git add .
git commit -m "Prepare for Render deployment"
git push origin main
```

### 2. Create Render Account & Connect GitHub
- Visit https://render.com and sign up
- Go to Dashboard → Connect repository
- Select your GATE App repository
- Authorize Render to access your GitHub

### 3. Deploy on Render
**Option A: Using render.yaml (Recommended)**
1. In Render Dashboard, click "New +"
2. Select "Web Service"
3. Connect GitHub repository (GATE App)
4. Render will auto-detect render.yaml config
5. Click "Create Web Service"

**Option B: Manual Configuration**
1. In Render Dashboard, click "New +"
2. Select "Web Service"
3. Connect GitHub repository (GATE App)
4. Fill in the settings:
   - **Name:** gate-cse-tracker
   - **Environment:** Python 3.11
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `streamlit run scripts/app.py --server.port=$PORT --server.address=0.0.0.0`
   - **Plan:** Free (or Paid)
5. Add Environment Variables:
   - `STREAMLIT_SERVER_HEADLESS`: true
   - `STREAMLIT_SERVER_ENABLECORS`: false
6. Click "Create Web Service"

### 4. Initial Deployment
- Render will build and deploy your app automatically
- Check the "Events" tab for build logs
- Once deployment completes, your app URL will be: `https://gate-cse-tracker.onrender.com`

### 5. Database Persistence
**Important:** By default, Render deploys on ephemeral file systems where data is lost on redeploy.

**Option A: Simple (suitable for testing)**
- SQLite database is stored locally
- Data persists between requests during a session
- Data resets when the app restarts (new deployment)

**Option B: Production (Recommended)**
To persist data permanently, add a PostgreSQL database:
1. In Render Dashboard → "New +"
2. Select "PostgreSQL"
3. Configure database settings
4. Get connection string
5. Update db.py to use PostgreSQL instead of SQLite:
   ```python
   import psycopg2
   # Connect to PostgreSQL instead of SQLite
   ```

Or use Render Disk:
1. In Web Service → Settings → Disk
2. Mount directory (e.g., `/data`)
3. Update gate_tracker.db path to `/data/gate_tracker.db`

### 6. Monitoring & Logs
- View logs in real-time: Render Dashboard → "Logs" tab
- Check build logs for deployment issues
- Monitor performance metrics

### 7. Custom Domain (Optional)
1. Go to Web Service → Settings → Custom Domain
2. Add your domain
3. Follow DNS configuration instructions

## Troubleshooting

### App won't start - Check logs
```
Logs tab → Search for errors
Common issues: missing imports, database errors
```

### Database errors
```
Ensure db.py is in root directory
Verify gate_tracker.db path works on Linux filesystem
```

### Import errors
```
Check sys.path configuration in scripts/app.py
Verify all files committed to git
```

### Port issues
```
Render uses port specified by $PORT environment variable
Procfile correctly redirects to 0.0.0.0:$PORT
```

## Files Created for Deployment
- `Procfile` - Specifies how to run the app
- `render.yaml` - Render deployment configuration
- `.streamlit/config.toml` - Streamlit server settings

## Environment Variables Available
- `$PORT` - Dynamic port assigned by Render (automatically handled)
- `STREAMLIT_SERVER_HEADLESS` - Run without browser interface
- `STREAMLIT_SERVER_ENABLECORS` - Cross-Origin Resource Sharing

## Auto-Redeploy
Render will automatically redeploy when you push to main branch:
1. Push code to GitHub
2. Render detects change
3. Automatically rebuilds and deploys
4. New version live within 1-2 minutes

## Free Tier Limitations
- Apps spin down after 15 minutes of inactivity
- First request after spin-down takes 30-60 seconds
- Database resets if using ephemeral storage

## Support
- Render Docs: https://render.com/docs
- Streamlit Docs: https://docs.streamlit.io
- GitHub Issues: Create issue in your repository
