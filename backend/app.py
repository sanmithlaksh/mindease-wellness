from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import statistics
import os

# Load .env file manually if it exists
env_path = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ[key.strip()] = val.strip()

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

from chatbot import generate_response, analyze_text_sentiment_and_emotion
import supabase_client

app = FastAPI(title="MindEase API", version="2.3")

# CORS middleware for React communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# MOCK THERAPISTS DATA
# ─────────────────────────────────────────────
THERAPISTS_DB = [
    {"id": 1, "name": "Dr. Aarav Sharma", "languages": ["en", "hi"], "location": "Bengaluru", "specialization": "Anxiety & Stress", "type": "Online", "rating": 4.9},
    {"id": 2, "name": "Dr. Ananya Rao", "languages": ["en", "kn"], "location": "Mysuru", "specialization": "Academic Stress", "type": "In-Person", "rating": 4.8},
    {"id": 3, "name": "Dr. Priya Patel", "languages": ["en", "hi"], "location": "Mumbai", "specialization": "Depression & Moods", "type": "Online", "rating": 4.7},
    {"id": 4, "name": "Dr. K. Srinivas", "languages": ["en", "te"], "location": "Hyderabad", "specialization": "Family & Relationships", "type": "Online", "rating": 4.9},
    {"id": 5, "name": "Dr. Meera Krishnan", "languages": ["en", "ta"], "location": "Chennai", "specialization": "Burnout & Sleep", "type": "In-Person", "rating": 4.8},
    {"id": 6, "name": "Dr. Rajesh Gowda", "languages": ["en", "kn"], "location": "Bengaluru", "specialization": "Anxiety & Stress", "type": "In-Person", "rating": 4.6}
]

# ─────────────────────────────────────────────
# PYDANTIC MODEL SCHEMAS
# ─────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str
    language: str = "en"

class MoodRequest(BaseModel):
    mood: str  # Happy, Good, Neutral, Sad, Very Sad

class JournalRequest(BaseModel):
    content: str

class SmartwatchRequest(BaseModel):
    heart_rate: int
    sleep_duration: float
    physical_activity: float
    stress_score: float  # 0 to 100

class BookRequest(BaseModel):
    therapist_name: str
    date: str
    time: str
    language: str
    specialization: str
    consultation_type: str

# ─────────────────────────────────────────────
# ENDPOINTS
# ─────────────────────────────────────────────

@app.get("/")
def home():
    return {"status": "ok", "message": "MindEase API v2.3"}

@app.post("/api/chat")
async def chat_interaction(payload: ChatRequest):
    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message content cannot be empty")
    
    # Process through AI Core chatbot, passing the GEMINI_API_KEY
    chat_result = generate_response(payload.message, payload.language, GEMINI_API_KEY)
    
    # Save the interaction details optionally under journal/chat logs if needed
    # For this version, chatbot interactions are dynamic, and crisis alerts are highlighted.
    return chat_result

@app.post("/api/mood")
async def log_mood(payload: MoodRequest):
    mood_scores = {
        "Happy": 100,
        "Good": 80,
        "Neutral": 60,
        "Sad": 40,
        "Very Sad": 20
    }
    score = mood_scores.get(payload.mood, 60)
    
    row_data = {
        "mood": payload.mood,
        "score": score
    }
    
    saved_row = await supabase_client.insert_row("mood_logs", row_data)
    return {"message": "Mood logged successfully", "data": saved_row}

@app.get("/api/mood")
async def get_mood_logs(limit: int = 30):
    rows = await supabase_client.fetch_rows("mood_logs", limit=limit)
    return rows

@app.post("/api/journal")
async def log_journal(payload: JournalRequest):
    content = payload.content.strip()
    if not content:
        raise HTTPException(status_code=400, detail="Journal content cannot be empty")
        
    # Analyze text
    analysis = analyze_text_sentiment_and_emotion(content)
    
    row_data = {
        "content": content,
        "sentiment_score": analysis["polarity"],
        "stress_level": float(analysis["stress_level"]),
        "emotional_intensity": float(analysis["emotional_intensity"])
    }
    
    saved_row = await supabase_client.insert_row("journal_entries", row_data)
    return {"message": "Journal saved and analyzed", "data": saved_row, "analysis": analysis}

@app.get("/api/journal")
async def get_journal_entries(limit: int = 15):
    rows = await supabase_client.fetch_rows("journal_entries", limit=limit)
    return rows

@app.post("/api/smartwatch")
async def log_smartwatch(payload: SmartwatchRequest):
    row_data = {
        "heart_rate": payload.heart_rate,
        "sleep_duration": payload.sleep_duration,
        "physical_activity": payload.physical_activity,
        "stress_score": payload.stress_score
    }
    saved_row = await supabase_client.insert_row("smartwatch_data", row_data)
    return {"message": "Smartwatch metrics synchronized", "data": saved_row}

@app.get("/api/wellness_score")
async def calculate_wellness_score():
    # 1. Fetch most recent data or use fallback defaults
    mood_rows = await supabase_client.fetch_rows("mood_logs", limit=1)
    watch_rows = await supabase_client.fetch_rows("smartwatch_data", limit=1)
    journal_rows = await supabase_client.fetch_rows("journal_entries", limit=1)
    
    # Defaults
    mood_score = 60
    sleep_score = 75
    activity_score = 50
    stress_score = 65  # 100 - 35 stress
    sentiment_score = 50
    
    # Apply records if found
    if mood_rows:
        mood_score = mood_rows[0].get("score", 60)
        
    if watch_rows:
        latest_watch = watch_rows[0]
        sleep = latest_watch.get("sleep_duration", 7.5)
        activity = latest_watch.get("physical_activity", 25.0)
        stress = latest_watch.get("stress_score", 35.0)
        
        # Sleep score: peak sleep is 7-9 hours (100)
        if 7.0 <= sleep <= 9.0:
            sleep_score = 100
        elif sleep < 7.0:
            sleep_score = max(0, 100 - int((7.0 - sleep) * 20))
        else:
            sleep_score = max(0, 100 - int((sleep - 9.0) * 15))
            
        activity_score = min(100, int((activity / 30.0) * 100))
        stress_score = max(0, 100 - int(stress))
        
    if journal_rows:
        polarity = journal_rows[0].get("sentiment_score", 0.0)
        sentiment_score = int((polarity + 1.0) / 2.0 * 100)
        
    wellness_index = int((mood_score + sleep_score + activity_score + stress_score + sentiment_score) / 5)
    
    risk_level = "Low"
    if wellness_index < 50:
        risk_level = "High"
    elif wellness_index < 75:
        risk_level = "Moderate"
        
    return {
        "wellness_index": wellness_index,
        "risk_level": risk_level,
        "breakdown": {
            "mood_score": mood_score,
            "sleep_score": sleep_score,
            "activity_score": activity_score,
            "stress_score": stress_score,
            "sentiment_score": sentiment_score
        }
    }

@app.get("/api/predict_risk")
async def predict_mental_health_risks():
    mood_rows = await supabase_client.fetch_rows("mood_logs", limit=5)
    watch_rows = await supabase_client.fetch_rows("smartwatch_data", limit=1)
    journal_rows = await supabase_client.fetch_rows("journal_entries", limit=3)
    
    # Defaults
    stress = 35.0
    heart_rate = 72
    sleep_duration = 7.5
    activity = 30.0
    mood_score = 60.0
    sentiment_score = 50.0
    
    if watch_rows:
        latest_watch = watch_rows[0]
        stress = latest_watch.get("stress_score", 35.0)
        heart_rate = latest_watch.get("heart_rate", 72)
        sleep_duration = latest_watch.get("sleep_duration", 7.5)
        activity = latest_watch.get("physical_activity", 30.0)
        
    if mood_rows:
        mood_score = sum(r.get("score", 60) for r in mood_rows) / len(mood_rows)
        
    if journal_rows:
        sentiment_score = sum((r.get("sentiment_score", 0.0) + 1.0) / 2.0 * 100 for r in journal_rows) / len(journal_rows)

    # 1. Burnout Risk
    # Influenced highly by stress, low sleep, and low physical activity
    sleep_deficit = max(0.0, 7.5 - sleep_duration) / 7.5 * 100
    burnout_raw = (stress * 0.4) + (sleep_deficit * 0.4) + (max(0.0, 30.0 - activity) / 30.0 * 100) * 0.2
    burnout_risk = round(max(5, min(95, burnout_raw)))
    
    # 2. Anxiety Risk
    # Influenced by stress score, elevated heart rate, and low moods
    hr_elevation = max(0.0, heart_rate - 72) / 60 * 100
    anxiety_raw = (stress * 0.5) + (hr_elevation * 0.3) + (100.0 - mood_score) * 0.2
    anxiety_risk = round(max(5, min(95, anxiety_raw)))
    
    # 3. Depression Risk
    # Influenced by persistently low mood, negative journal sentiments, and low activity
    depression_raw = (100.0 - mood_score) * 0.4 + (100.0 - sentiment_score) * 0.4 + (max(0.0, 30.0 - activity) / 30.0 * 100) * 0.2
    depression_risk = round(max(5, min(95, depression_raw)))
    
    # 4. Emotional Instability Risk
    # Computed as the volatility (stddev) of recent mood scores
    if len(mood_rows) >= 3:
        mood_scores = [r.get("score", 60) for r in mood_rows]
        instability_raw = statistics.pstdev(mood_scores) * 2.0  # multiplier to scale standard dev
    else:
        instability_raw = 25.0  # default steady baseline
        
    instability_risk = round(max(10, min(90, instability_raw + (stress * 0.2))))
    
    return {
        "burnout_risk": burnout_risk,
        "anxiety_risk": anxiety_risk,
        "depression_risk": depression_risk,
        "emotional_instability_risk": instability_risk
    }

@app.get("/api/therapists")
def get_therapists(
    lang: Optional[str] = None,
    specialization: Optional[str] = None,
    consultation_type: Optional[str] = None
):
    filtered = THERAPISTS_DB
    if lang:
        filtered = [t for t in filtered if lang.lower() in [l.lower() for l in t["languages"]]]
    if specialization:
        filtered = [t for t in filtered if specialization.lower() in t["specialization"].lower()]
    if consultation_type:
        filtered = [t for t in filtered if consultation_type.lower() == t["type"].lower()]
    return filtered

@app.post("/api/book")
async def book_appointment(payload: BookRequest):
    row_data = {
        "therapist_name": payload.therapist_name,
        "date": payload.date,
        "time": payload.time,
        "language": payload.language,
        "specialization": payload.specialization,
        "consultation_type": payload.consultation_type
    }
    saved_row = await supabase_client.insert_row("bookings", row_data)
    return {"message": "Appointment booked successfully", "data": saved_row}

@app.get("/api/bookings")
async def get_bookings(limit: int = 20):
    rows = await supabase_client.fetch_rows("bookings", limit=limit)
    return rows

@app.get("/api/college_dashboard")
async def get_college_dashboard_statistics():
    mood_rows = await supabase_client.fetch_rows("mood_logs", limit=50)
    watch_rows = await supabase_client.fetch_rows("smartwatch_data", limit=50)
    booking_rows = await supabase_client.fetch_rows("bookings", limit=50)
    
    # Calculate anonymous aggregated statistics
    avg_stress = 35
    avg_anxiety = 40
    burnout_trend = 30
    
    if watch_rows:
        avg_stress = round(sum(r.get("stress_score", 35) for r in watch_rows) / len(watch_rows))
        
    if mood_rows:
        # Lower mood scores imply higher anxiety/sadness aggregates
        avg_mood_score = sum(r.get("score", 60) for r in mood_rows) / len(mood_rows)
        avg_anxiety = round(100 - avg_mood_score + (avg_stress * 0.3))
        burnout_trend = round((avg_stress * 0.6) + (35 * 0.4))
        
    # Anonymized counts
    return {
        "average_stress_level": min(95, max(10, avg_stress)),
        "average_anxiety_level": min(95, max(10, avg_anxiety)),
        "burnout_trend_percentage": min(95, max(10, burnout_trend)),
        "total_anonymous_counseling_requests": len(booking_rows),
        "student_wellness_score": max(5, min(95, 100 - int((avg_stress + avg_anxiety) / 2)))
    }
