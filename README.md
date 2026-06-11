# MindEase: AI-Powered Mental Health Monitoring, Prediction & Early Intervention Platform

MindEase is an intelligent mental wellness companion designed to monitor, predict, and support emotional well-being using NLP intent recognition, lexicon sentiment metrics, browser-native voice integration, and smartwatch sensor simulation.

---

## Repository Structure

```
.
├── backend/
│   ├── app.py              # FastAPI Web API
│   ├── chatbot.py          # AI logic (intents, crisis, sentiment, emotions)
│   ├── supabase_client.py  # Supabase REST client with local JSON fallback
│   ├── test_backend.py     # Unit test suite
│   └── requirements.txt    # Python requirements
├── frontend/
│   ├── package.json        # Frontend configuration
│   ├── index.html          # Main HTML structure
│   ├── tailwind.config.js  # Tailwind CSS configuration
│   └── src/
│       ├── App.jsx         # Single-page dashboard application
│       ├── index.css       # Tailwind directives & HSL styles
│       └── main.jsx        # App entry point
└── README.md               # Project guide
```

---

## Tech Stack

* **Frontend**: React.js (Vite), Tailwind CSS (v3), Lucide Icons
* **Backend**: Python FastAPI, Uvicorn, HTTPX
* **Database**: Supabase REST API (with transparent local JSON caching failover)

---

## Local Setup & Launch

### 1. Run the Backend API Server
1. Navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the development server:
   ```bash
   uvicorn app:app --reload
   ```
   The API will be available at `http://localhost:8000`.

### 2. Run the React Frontend
1. Navigate to the `frontend/` directory in a new terminal:
   ```bash
   cd frontend
   ```
2. Install packages:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
   Open the address printed (usually `http://localhost:5173` or `http://localhost:5174` if port is occupied) in your Google Chrome browser.

---

## Cloud Deployment Guide

### Deploy Backend to Render
1. Create a **Web Service** on Render linked to this repository.
2. Select root directory: **`backend`**.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
5. Set environment variables:
   * `SUPABASE_URL` = `https://ewtcuvvdgfhfvcjllakx.supabase.co/rest/v1/`
   * `SUPABASE_KEY` = `sb_publishable_g5fY7vVyT7KeQcdlizfw_w_Px94e3wl`

### Deploy Frontend to Vercel
1. Create a **Project** on Vercel linked to this repository.
2. Select root directory: **`frontend`**.
3. Set environment variable:
   * `VITE_API_URL` = `https://YOUR_RENDER_BACKEND_URL/api`
4. Click **Deploy**.
