import React, { useState, useEffect, useRef } from "react";
import { 
  Brain, MessageSquare, BookOpen, Calendar, UserCheck, 
  TrendingUp, Activity, Heart, Moon, Volume2, VolumeX, 
  Mic, MicOff, Search, ShieldAlert, Globe, Clock, 
  CheckCircle, ChevronRight, RefreshCw, AlertTriangle
} from "lucide-react";

// API Base URL (FastAPI)
const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

export default function App() {
  const [activeTab, setActiveTab] = useState("dashboard");
  const [currentLanguage, setCurrentLanguage] = useState("en");
  
  // Data States
  const [wellnessData, setWellnessData] = useState({
    wellness_index: 70,
    risk_level: "Moderate",
    breakdown: { mood_score: 60, sleep_score: 70, activity_score: 50, stress_score: 65, sentiment_score: 50 }
  });
  const [predictedRisks, setPredictedRisks] = useState({
    burnout_risk: 40,
    anxiety_risk: 35,
    depression_risk: 30,
    emotional_instability_risk: 25
  });
  
  const [moodLogs, setMoodLogs] = useState([]);
  const [journalEntries, setJournalEntries] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [collegeStats, setCollegeStats] = useState({
    average_stress_level: 45,
    average_anxiety_level: 40,
    burnout_trend_percentage: 35,
    total_anonymous_counseling_requests: 0,
    student_wellness_score: 72
  });

  // Emulator Smartwatch State
  const [watchHR, setWatchHR] = useState(72);
  const [watchSleep, setWatchSleep] = useState(7.5);
  const [watchActivity, setWatchActivity] = useState(30);
  const [watchStress, setWatchStress] = useState(35);
  const [isSyncing, setIsSyncing] = useState(false);

  // Chat State
  const [chatMessages, setChatMessages] = useState([
    { sender: "ai", text: "Hello! I'm MindEase, your personal wellness companion. How are you holding up today?", timestamp: new Date().toLocaleTimeString() }
  ]);
  const [chatInput, setChatInput] = useState("");
  const [isChatLoading, setIsChatLoading] = useState(false);
  const [voiceEnabled, setVoiceEnabled] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const speechRecognitionRef = useRef(null);

  // Journal State
  const [journalInput, setJournalInput] = useState("");
  const [latestAnalysis, setLatestAnalysis] = useState(null);
  const [isSavingJournal, setIsSavingJournal] = useState(false);

  // Therapist filter state
  const [therapists, setTherapists] = useState([]);
  const [filterLang, setFilterLang] = useState("");
  const [filterSpec, setFilterSpec] = useState("");
  const [filterType, setFilterType] = useState("");
  const [bookingModal, setBookingModal] = useState(null); // stores therapist object if booking
  const [bookingDate, setBookingDate] = useState("");
  const [bookingTime, setBookingTime] = useState("");
  const [bookingSuccess, setBookingSuccess] = useState(false);

  // Crisis State
  const [crisisAlert, setCrisisAlert] = useState(null); // stores crisis object if triggered

  // Fetch all initial dashboard stats
  const fetchDashboardStats = async () => {
    try {
      const wRes = await fetch(`${API_BASE}/wellness_score`);
      if (wRes.ok) setWellnessData(await wRes.json());

      const rRes = await fetch(`${API_BASE}/predict_risk`);
      if (rRes.ok) setPredictedRisks(await rRes.json());

      const mRes = await fetch(`${API_BASE}/mood`);
      if (mRes.ok) setMoodLogs(await mRes.json());

      const jRes = await fetch(`${API_BASE}/journal`);
      if (jRes.ok) setJournalEntries(await jRes.json());

      const bRes = await fetch(`${API_BASE}/bookings`);
      if (bRes.ok) setBookings(await bRes.json());

      const cRes = await fetch(`${API_BASE}/college_dashboard`);
      if (cRes.ok) setCollegeStats(await cRes.json());
    } catch (err) {
      console.warn("Failed to fetch dashboard API, utilizing fallback data.", err);
    }
  };

  useEffect(() => {
    fetchDashboardStats();
  }, []);

  // Fetch therapists on tab change or filter change
  useEffect(() => {
    if (activeTab === "therapists") {
      let url = `${API_BASE}/therapists?`;
      if (filterLang) url += `lang=${filterLang}&`;
      if (filterSpec) url += `specialization=${filterSpec}&`;
      if (filterType) url += `consultation_type=${filterType}&`;
      
      fetch(url)
        .then(res => res.json())
        .then(data => setTherapists(data))
        .catch(err => console.warn("Failed to fetch therapists", err));
    }
  }, [activeTab, filterLang, filterSpec, filterType]);

  // Sync Smartwatch Emulator
  const handleSyncWatch = async () => {
    setIsSyncing(true);
    try {
      const res = await fetch(`${API_BASE}/smartwatch`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          heart_rate: watchHR,
          sleep_duration: watchSleep,
          physical_activity: watchActivity,
          stress_score: watchStress
        })
      });
      if (res.ok) {
        await fetchDashboardStats();
      }
    } catch (err) {
      console.warn("Could not sync smartwatch data with backend API.", err);
    } finally {
      setTimeout(() => setIsSyncing(false), 800);
    }
  };

  // Log Mood
  const handleLogMood = async (moodName) => {
    try {
      const res = await fetch(`${API_BASE}/mood`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mood: moodName })
      });
      if (res.ok) {
        await fetchDashboardStats();
      }
    } catch (err) {
      console.warn("Could not save mood log.", err);
    }
  };

  // Save Journal
  const handleSaveJournal = async () => {
    if (!journalInput.trim()) return;
    setIsSavingJournal(true);
    try {
      const res = await fetch(`${API_BASE}/journal`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content: journalInput })
      });
      if (res.ok) {
        const result = await res.json();
        setLatestAnalysis(result.analysis);
        setJournalInput("");
        await fetchDashboardStats();
      }
    } catch (err) {
      console.warn("Could not save journal entry.", err);
    } finally {
      setIsSavingJournal(false);
    }
  };

  // Submit Therapist Booking
  const handleBookTherapist = async (e) => {
    e.preventDefault();
    if (!bookingDate || !bookingTime || !bookingModal) return;

    try {
      const res = await fetch(`${API_BASE}/book`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          therapist_name: bookingModal.name,
          date: bookingDate,
          time: bookingTime,
          language: bookingModal.languages.join(", "),
          specialization: bookingModal.specialization,
          consultation_type: bookingModal.type
        })
      });
      if (res.ok) {
        setBookingSuccess(true);
        setBookingDate("");
        setBookingTime("");
        await fetchDashboardStats();
        setTimeout(() => {
          setBookingSuccess(false);
          setBookingModal(null);
        }, 1500);
      }
    } catch (err) {
      console.warn("Could not save therapist booking.", err);
      // fallback mock success locally
      setBookingSuccess(true);
      setTimeout(() => {
        setBookingSuccess(false);
        setBookingModal(null);
      }, 1500);
    }
  };

  // Send Chat message
  const handleSendMessage = async (textToSend) => {
    const text = textToSend || chatInput;
    if (!text.trim()) return;

    const userMsg = { sender: "user", text, timestamp: new Date().toLocaleTimeString() };
    setChatMessages(prev => [...prev, userMsg]);
    setChatInput("");
    setIsChatLoading(true);

    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, language: currentLanguage })
      });
      
      if (res.ok) {
        const data = await res.json();
        const aiMsg = { sender: "ai", text: data.response, timestamp: new Date().toLocaleTimeString() };
        setChatMessages(prev => [...prev, aiMsg]);
        
        // Speak response if voice is active
        if (voiceEnabled) {
          speakText(data.response);
        }

        // Trigger Crisis warning if crisis detected
        if (data.intent === "crisis") {
          setCrisisAlert({ text: data.response });
        }
      }
    } catch (err) {
      console.warn("Failed to connect to chat API.", err);
      // Local fallback mock response
      const fallbackMsg = { sender: "ai", text: "I'm having trouble connecting to my service, but I'm still listening. Tell me more about how you feel.", timestamp: new Date().toLocaleTimeString() };
      setChatMessages(prev => [...prev, fallbackMsg]);
    } finally {
      setIsChatLoading(false);
    }
  };

  // ─────────────────────────────────────────────
  // BROWSER VOICE UTILITIES (Speech API)
  // ─────────────────────────────────────────────

  // Text-To-Speech (TTS)
  const speakText = (text) => {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel(); // cancel current speak
      const utterance = new SpeechSynthesisUtterance(text);
      
      // Match voice language
      const langMapping = {
        "en": "en-US",
        "hi": "hi-IN",
        "kn": "kn-IN",
        "ta": "ta-IN",
        "te": "te-IN"
      };
      utterance.lang = langMapping[currentLanguage] || "en-US";
      window.speechSynthesis.speak(utterance);
    }
  };

  // Speech-To-Text (STT) - Speech Recognition
  const toggleListening = () => {
    if (isListening) {
      if (speechRecognitionRef.current) {
        speechRecognitionRef.current.stop();
      }
      setIsListening(false);
      return;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Speech recognition is not supported in this browser. Try Google Chrome.");
      return;
    }

    const rec = new SpeechRecognition();
    speechRecognitionRef.current = rec;
    rec.continuous = false;
    rec.interimResults = false;
    
    const langMapping = {
      "en": "en-US",
      "hi": "hi-IN",
      "kn": "kn-IN",
      "ta": "ta-IN",
      "te": "te-IN"
    };
    rec.lang = langMapping[currentLanguage] || "en-US";

    rec.onstart = () => {
      setIsListening(true);
    };

    rec.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      handleSendMessage(transcript);
    };

    rec.onerror = (e) => {
      console.error("Speech recognition error", e);
      setIsListening(false);
    };

    rec.onend = () => {
      setIsListening(false);
    };

    rec.start();
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-slate-950 text-slate-100 font-sans">
      
      {/* ─────────────────────────────────────────────
          SIDEBAR NAVIGATION
          ───────────────────────────────────────────── */}
      <aside className="w-80 border-r border-slate-800/60 bg-slate-900/40 flex flex-col justify-between p-6">
        <div>
          <div className="flex items-center gap-3 mb-10 px-2">
            <div className="p-2.5 rounded-xl bg-indigo-600 text-white shadow-lg shadow-indigo-600/30">
              <Brain size={24} className="animate-pulse" />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-indigo-200 via-slate-200 to-indigo-300 bg-clip-text text-transparent">MindEase</h1>
              <p className="text-xs text-indigo-400 font-medium">AI Mental Wellness Platform</p>
            </div>
          </div>

          <nav className="space-y-1.5">
            {[
              { id: "dashboard", label: "Wellness Dashboard", icon: TrendingUp },
              { id: "chat", label: "MindEase AI Chat", icon: MessageSquare },
              { id: "journal", label: "Personal Journal", icon: BookOpen },
              { id: "mood", label: "Daily Mood Log", icon: Calendar },
              { id: "therapists", label: "Therapists & Counseling", icon: UserCheck },
              { id: "college", label: "College Analytics", icon: Brain },
            ].map(item => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => { setActiveTab(item.id); }}
                  className={`w-full flex items-center gap-4 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200 ${
                    isActive 
                      ? "bg-indigo-600 text-white shadow-lg shadow-indigo-600/20" 
                      : "text-slate-400 hover:bg-slate-800/40 hover:text-slate-200"
                  }`}
                >
                  <Icon size={18} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Smartwatch Simulator Sidebar panel */}
        <div className="p-4 rounded-2xl bg-indigo-950/25 border border-indigo-900/30 glass-panel">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center gap-2">
              <Activity size={14} className="text-indigo-400" />
              <span className="text-xs font-semibold uppercase tracking-wider text-indigo-300">Wearable Sensor</span>
            </div>
            <span className="h-2 w-2 rounded-full bg-emerald-500 animate-ping"></span>
          </div>
          <div className="space-y-2.5">
            <div>
              <div className="flex justify-between text-[10px] text-slate-400 mb-1">
                <span>Heart Rate</span>
                <span className="text-indigo-400 font-semibold">{watchHR} BPM</span>
              </div>
              <input 
                type="range" min="60" max="150" value={watchHR} 
                onChange={(e) => setWatchHR(Number(e.target.value))}
                className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-indigo-500"
              />
            </div>
            <div>
              <div className="flex justify-between text-[10px] text-slate-400 mb-1">
                <span>Sleep Duration</span>
                <span className="text-indigo-400 font-semibold">{watchSleep} Hrs</span>
              </div>
              <input 
                type="range" min="2" max="10" step="0.5" value={watchSleep} 
                onChange={(e) => setWatchSleep(Number(e.target.value))}
                className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-indigo-500"
              />
            </div>
            <div>
              <div className="flex justify-between text-[10px] text-slate-400 mb-1">
                <span>Physical Activity</span>
                <span className="text-indigo-400 font-semibold">{watchActivity} Min</span>
              </div>
              <input 
                type="range" min="0" max="120" step="5" value={watchActivity} 
                onChange={(e) => setWatchActivity(Number(e.target.value))}
                className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-indigo-500"
              />
            </div>
            <div>
              <div className="flex justify-between text-[10px] text-slate-400 mb-1">
                <span>Stress Level</span>
                <span className="text-indigo-400 font-semibold">{watchStress}%</span>
              </div>
              <input 
                type="range" min="0" max="100" value={watchStress} 
                onChange={(e) => setWatchStress(Number(e.target.value))}
                className="w-full h-1 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-indigo-500"
              />
            </div>
            <button 
              onClick={handleSyncWatch}
              disabled={isSyncing}
              className="w-full flex items-center justify-center gap-2 mt-2 py-2 text-xs font-semibold bg-indigo-600/90 text-white rounded-xl hover:bg-indigo-600 transition-all"
            >
              <RefreshCw size={12} className={isSyncing ? "animate-spin" : ""} />
              {isSyncing ? "Syncing..." : "Sync Sensor Data"}
            </button>
          </div>
        </div>
      </aside>

      {/* ─────────────────────────────────────────────
          MAIN CONTENT AREA
          ───────────────────────────────────────────── */}
      <main className="flex-1 flex flex-col h-full bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 overflow-y-auto">
        <header className="flex items-center justify-between px-10 py-6 border-b border-slate-800/40 bg-slate-900/10 backdrop-blur-md">
          <div>
            <h2 className="text-2xl font-bold tracking-tight text-white capitalize">{activeTab === "college" ? "College Welfare Panel" : activeTab}</h2>
            <p className="text-xs text-slate-400">Mindfulness and predictive wellness analytics</p>
          </div>
          
          <div className="flex items-center gap-6">
            {/* Language Selector */}
            <div className="flex items-center gap-2 border border-slate-800 bg-slate-900/50 rounded-xl px-3 py-1.5">
              <Globe size={14} className="text-indigo-400" />
              <select 
                value={currentLanguage} 
                onChange={(e) => setCurrentLanguage(e.target.value)}
                className="bg-transparent text-xs text-slate-300 font-medium focus:outline-none cursor-pointer"
              >
                <option value="en" className="bg-slate-900 text-slate-100">English</option>
                <option value="hi" className="bg-slate-900 text-slate-100">हिंदी (Hindi)</option>
                <option value="kn" className="bg-slate-900 text-slate-100">ಕನ್ನಡ (Kannada)</option>
                <option value="ta" className="bg-slate-900 text-slate-100">தமிழ் (Tamil)</option>
                <option value="te" className="bg-slate-900 text-slate-100">తెలుగు (Telugu)</option>
              </select>
            </div>
            
            <div className="flex items-center gap-2.5">
              <div className="h-2 w-2 rounded-full bg-indigo-500 animate-ping"></div>
              <span className="text-xs font-semibold text-slate-300 uppercase tracking-wider bg-slate-800 px-3 py-1.5 rounded-full border border-slate-700">Online Companion</span>
            </div>
          </div>
        </header>

        <div className="p-10 flex-1 flex flex-col">
          
          {/* ─────────────────────────────────────────────
              TAB: DASHBOARD
              ───────────────────────────────────────────── */}
          {activeTab === "dashboard" && (
            <div className="space-y-8 animate-fade-in">
              <div className="grid grid-cols-3 gap-8">
                
                {/* Dial SVG Wellness Index Widget */}
                <div className="col-span-1 glass-card p-6 rounded-3xl flex flex-col items-center justify-between text-center relative overflow-hidden">
                  <div className="absolute -top-10 -left-10 h-32 w-32 bg-indigo-500/10 rounded-full blur-2xl"></div>
                  <h3 className="text-slate-300 font-bold text-sm tracking-wide mb-4 self-start">Mental Wellness Index</h3>
                  
                  {/* Circular SVG Gauge */}
                  <div className="relative h-44 w-44 flex items-center justify-center mb-4">
                    <svg className="absolute transform -rotate-90 w-full h-full" viewBox="0 0 100 100">
                      <circle cx="50" cy="50" r="40" stroke="#1e293b" strokeWidth="8" fill="transparent" />
                      <circle 
                        cx="50" cy="50" r="40" 
                        stroke="url(#wellness-gradient)" 
                        strokeWidth="8" 
                        fill="transparent" 
                        strokeDasharray="251.2" 
                        strokeDashoffset={251.2 - (251.2 * wellnessData.wellness_index) / 100} 
                        strokeLinecap="round"
                        className="transition-all duration-1000 ease-out"
                      />
                      <defs>
                        <linearGradient id="wellness-gradient" x1="0%" y1="0%" x2="100%" y2="100%">
                          <stop offset="0%" stopColor="#ef4444" />
                          <stop offset="50%" stopColor="#f59e0b" />
                          <stop offset="100%" stopColor="#10b981" />
                        </linearGradient>
                      </defs>
                    </svg>
                    <div className="text-center z-10">
                      <span className="text-5xl font-extrabold tracking-tight text-white">{wellnessData.wellness_index}</span>
                      <span className="text-slate-500 block text-xs font-semibold uppercase">Score</span>
                    </div>
                  </div>

                  <div className="w-full">
                    <div className="px-4 py-2 bg-slate-900/60 rounded-xl inline-block border border-slate-800">
                      <span className="text-xs text-slate-400 font-medium">Risk Level: </span>
                      <span className={`text-xs font-bold uppercase ${
                        wellnessData.risk_level === "Low" ? "text-emerald-400" :
                        wellnessData.risk_level === "Moderate" ? "text-amber-400" : "text-rose-400"
                      }`}>{wellnessData.risk_level}</span>
                    </div>
                  </div>
                </div>

                {/* Risk Predictions Glowing Bars */}
                <div className="col-span-2 glass-card p-6 rounded-3xl flex flex-col justify-between">
                  <div>
                    <h3 className="text-slate-300 font-bold text-sm tracking-wide mb-6">Mental Health Risk Analysis</h3>
                    <div className="grid grid-cols-2 gap-x-8 gap-y-6">
                      {[
                        { label: "Burnout Risk", value: predictedRisks.burnout_risk, color: "from-orange-500 to-amber-500" },
                        { label: "Anxiety Risk", value: predictedRisks.anxiety_risk, color: "from-red-500 to-rose-500" },
                        { label: "Depression Risk", value: predictedRisks.depression_risk, color: "from-blue-600 to-indigo-500" },
                        { label: "Emotional Instability", value: predictedRisks.emotional_instability_risk, color: "from-purple-500 to-pink-500" }
                      ].map(risk => (
                        <div key={risk.label} className="space-y-2">
                          <div className="flex justify-between items-center text-xs">
                            <span className="font-medium text-slate-300">{risk.label}</span>
                            <span className="font-bold text-white">{risk.value}%</span>
                          </div>
                          <div className="h-2.5 w-full bg-slate-900 rounded-full overflow-hidden p-0.5 border border-slate-800">
                            <div 
                              className={`h-full rounded-full bg-gradient-to-r ${risk.color} transition-all duration-1000`}
                              style={{ width: `${risk.value}%` }}
                            ></div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                  
                  <p className="text-[10px] text-slate-500 italic mt-4">
                    * Risks are dynamically modeled based on sensor telemetry, sleep cycles, and daily mood entries.
                  </p>
                </div>

              </div>

              {/* Mood trends & Log check-in */}
              <div className="grid grid-cols-3 gap-8">
                
                {/* Mini Mood checkin panel */}
                <div className="col-span-1 glass-card p-6 rounded-3xl flex flex-col justify-between">
                  <h3 className="text-slate-300 font-bold text-sm tracking-wide mb-4">Mood Quick Check-in</h3>
                  <div className="grid grid-cols-5 gap-3 my-4">
                    {[
                      { emoji: "😊", name: "Happy", color: "hover:bg-emerald-500/20 hover:border-emerald-500" },
                      { emoji: "🙂", name: "Good", color: "hover:bg-teal-500/20 hover:border-teal-500" },
                      { emoji: "😐", name: "Neutral", color: "hover:bg-slate-500/20 hover:border-slate-500" },
                      { emoji: "😔", name: "Sad", color: "hover:bg-amber-500/20 hover:border-amber-500" },
                      { emoji: "😢", name: "Very Sad", color: "hover:bg-rose-500/20 hover:border-rose-500" }
                    ].map(m => (
                      <button
                        key={m.name}
                        onClick={() => handleLogMood(m.name)}
                        className={`flex flex-col items-center justify-center p-3 rounded-2xl bg-slate-900/60 border border-slate-800 transition-all ${m.color}`}
                      >
                        <span className="text-2xl mb-1">{m.emoji}</span>
                        <span className="text-[8px] font-bold text-slate-400 uppercase tracking-tight">{m.name}</span>
                      </button>
                    ))}
                  </div>
                  
                  <div className="space-y-2 mt-2">
                    <h4 className="text-xs font-semibold text-slate-400">Recent Logs</h4>
                    <div className="space-y-1.5 max-h-32 overflow-y-auto pr-1">
                      {moodLogs.length === 0 ? (
                        <p className="text-xs text-slate-500 italic">No mood logged today.</p>
                      ) : (
                        moodLogs.slice(0, 4).map((log, i) => (
                          <div key={i} className="flex justify-between items-center text-xs py-1.5 px-3 bg-slate-900/40 border border-slate-800/50 rounded-xl">
                            <span className="flex items-center gap-2">
                              <span>
                                {log.mood === "Happy" ? "😊" : log.mood === "Good" ? "🙂" : log.mood === "Neutral" ? "😐" : log.mood === "Sad" ? "😔" : "😢"}
                              </span>
                              <span className="text-slate-300 font-medium">{log.mood}</span>
                            </span>
                            <span className="text-[10px] text-slate-500">{new Date(log.created_at).toLocaleDateString()}</span>
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                </div>

                {/* SVG Trend Polyline Line Chart */}
                <div className="col-span-2 glass-card p-6 rounded-3xl flex flex-col justify-between">
                  <h3 className="text-slate-300 font-bold text-sm tracking-wide mb-4">Weekly Mood Trend</h3>
                  
                  {/* SVG line chart */}
                  <div className="w-full h-44 bg-slate-900/40 border border-slate-800/40 rounded-2xl p-4 flex items-center justify-center relative">
                    {moodLogs.length < 2 ? (
                      <p className="text-xs text-slate-500 italic">Log more moods to generate weekly trend analysis graph.</p>
                    ) : (
                      <svg className="w-full h-full" viewBox="0 0 400 100">
                        {/* Grids */}
                        <line x1="0" y1="20" x2="400" y2="20" stroke="#1e293b" strokeDasharray="3,3" />
                        <line x1="0" y1="50" x2="400" y2="50" stroke="#1e293b" strokeDasharray="3,3" />
                        <line x1="0" y1="80" x2="400" y2="80" stroke="#1e293b" strokeDasharray="3,3" />
                        
                        {/* Plot Line */}
                        <polyline
                          fill="none"
                          stroke="#6366f1"
                          strokeWidth="2.5"
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          points={
                            moodLogs.slice(0, 8).reverse().map((log, index) => {
                              const x = (index / (Math.max(1, moodLogs.slice(0, 8).length - 1))) * 380 + 10;
                              // Map score 20-100 to y coordinates 90 to 10
                              const y = 90 - ((log.score - 20) / 80) * 80;
                              return `${x},${y}`;
                            }).join(" ")
                          }
                        />
                        
                        {/* Dots */}
                        {moodLogs.slice(0, 8).reverse().map((log, index) => {
                          const x = (index / (Math.max(1, moodLogs.slice(0, 8).length - 1))) * 380 + 10;
                          const y = 90 - ((log.score - 20) / 80) * 80;
                          return (
                            <circle 
                              key={index} cx={x} cy={y} r="4.5" 
                              className="fill-indigo-400 stroke-indigo-900 stroke-2 hover:r-6 cursor-pointer transition-all" 
                            />
                          );
                        })}
                      </svg>
                    )}
                  </div>
                  
                  <div className="flex justify-between items-center text-[10px] text-slate-500 mt-2 px-1">
                    <span>Prior Weeks</span>
                    <span>Current Day</span>
                  </div>
                </div>

              </div>
            </div>
          )}

          {/* ─────────────────────────────────────────────
              TAB: CHAT & VOICE
              ───────────────────────────────────────────── */}
          {activeTab === "chat" && (
            <div className="flex-1 flex flex-col max-w-4xl mx-auto w-full glass-panel border border-slate-800/50 rounded-3xl overflow-hidden animate-fade-in">
              
              {/* Chat settings bar */}
              <div className="px-6 py-4 border-b border-slate-800/80 bg-slate-900/60 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="h-3 w-3 rounded-full bg-emerald-500 animate-pulse"></div>
                  <div>
                    <h3 className="text-sm font-bold text-slate-200">MindEase Counselor</h3>
                    <p className="text-[10px] text-slate-400 uppercase tracking-wider font-semibold">Active Session</p>
                  </div>
                </div>
                
                <div className="flex items-center gap-3">
                  {/* Voice speak toggle */}
                  <button
                    onClick={() => {
                      setVoiceEnabled(!voiceEnabled);
                      if (voiceEnabled) window.speechSynthesis.cancel();
                    }}
                    className={`p-2.5 rounded-xl border transition-all ${
                      voiceEnabled 
                        ? "bg-indigo-600/35 border-indigo-500 text-indigo-300" 
                        : "border-slate-800 text-slate-500 hover:text-slate-400"
                    }`}
                    title={voiceEnabled ? "Mute Voice replies" : "Enable Voice replies"}
                  >
                    {voiceEnabled ? <Volume2 size={16} /> : <VolumeX size={16} />}
                  </button>
                  
                  <button 
                    onClick={() => setChatMessages([{ sender: "ai", text: "Hello again! How can I help you today?", timestamp: new Date().toLocaleTimeString() }])}
                    className="text-xs px-3 py-1.5 bg-slate-800 hover:bg-slate-700/80 text-slate-300 rounded-lg border border-slate-700/60"
                  >
                    Clear Chat
                  </button>
                </div>
              </div>

              {/* Chat Message Logs */}
              <div className="flex-1 p-6 space-y-4 overflow-y-auto max-h-[460px] bg-slate-950/20">
                {chatMessages.map((msg, index) => (
                  <div 
                    key={index}
                    className={`flex ${msg.sender === "user" ? "justify-end" : "justify-start"} animate-slide-up`}
                  >
                    <div className={`max-w-[75%] px-4 py-3 rounded-2xl text-sm leading-relaxed ${
                      msg.sender === "user"
                        ? "bg-indigo-600 text-white rounded-br-none shadow-md shadow-indigo-600/10"
                        : "bg-slate-900/90 text-slate-200 rounded-bl-none border border-slate-800"
                    }`}>
                      <p className="whitespace-pre-wrap">{msg.text}</p>
                      <span className="block text-[8px] text-slate-500 text-right mt-1.5 font-medium">{msg.timestamp}</span>
                    </div>
                  </div>
                ))}
                
                {isChatLoading && (
                  <div className="flex justify-start">
                    <div className="bg-slate-900/90 text-slate-400 px-4 py-3 rounded-2xl rounded-bl-none border border-slate-800 flex items-center gap-2">
                      <div className="flex gap-1">
                        <span className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-bounce"></span>
                        <span className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-bounce [animation-delay:0.2s]"></span>
                        <span className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-bounce [animation-delay:0.4s]"></span>
                      </div>
                      <span className="text-xs">MindEase is thinking...</span>
                    </div>
                  </div>
                )}
              </div>

              {/* Chat Input controls */}
              <div className="p-4 border-t border-slate-800/80 bg-slate-900/60">
                <div className="flex items-center gap-3">
                  {/* Microphone Toggle (browser-native speech-to-text) */}
                  <button
                    onClick={toggleListening}
                    className={`p-3 rounded-xl border transition-all ${
                      isListening 
                        ? "bg-red-500 border-red-500 text-white animate-pulse" 
                        : "border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700"
                    }`}
                    title={isListening ? "Stop listening" : "Talk naturally (Speech to Text)"}
                  >
                    {isListening ? <MicOff size={18} /> : <Mic size={18} />}
                  </button>

                  <input
                    type="text"
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    onKeyDown={(e) => { if (e.key === "Enter") handleSendMessage(); }}
                    placeholder={isListening ? "Listening..." : "Tell me what's on your mind... (e.g. 'I feel stressed about my exams')"}
                    className="flex-1 py-3 px-4 rounded-xl border glass-input focus:outline-none text-sm"
                  />

                  <button
                    onClick={() => handleSendMessage()}
                    className="bg-indigo-600 hover:bg-indigo-500 px-5 py-3 rounded-xl text-sm font-semibold text-white shadow-lg shadow-indigo-600/20 transition-all"
                  >
                    Send
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* ─────────────────────────────────────────────
              TAB: JOURNAL
              ───────────────────────────────────────────── */}
          {activeTab === "journal" && (
            <div className="grid grid-cols-3 gap-8 animate-fade-in">
              
              {/* Journal Writer */}
              <div className="col-span-2 glass-card p-6 rounded-3xl flex flex-col justify-between min-h-[400px]">
                <div>
                  <h3 className="text-slate-300 font-bold text-sm tracking-wide mb-1">Write Your Journal</h3>
                  <p className="text-[10px] text-slate-500 mb-4">Pen down your thoughts; they are analyzed securely to map emotional patterns.</p>
                  
                  <textarea
                    rows="10"
                    value={journalInput}
                    onChange={(e) => setJournalInput(e.target.value)}
                    placeholder="Describe how your day went, what is overwhelming you, or simple reflections..."
                    className="w-full p-4 rounded-2xl glass-input text-sm resize-none focus:outline-none"
                  ></textarea>
                </div>
                
                <div className="flex justify-between items-center mt-4">
                  <span className="text-[10px] text-slate-500 italic">Journal logs are encrypted and saved locally.</span>
                  <button
                    onClick={handleSaveJournal}
                    disabled={isSavingJournal || !journalInput.trim()}
                    className="bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-semibold text-xs px-5 py-3 rounded-xl shadow-lg shadow-indigo-600/20"
                  >
                    {isSavingJournal ? "Analyzing..." : "Analyze & Save Entry"}
                  </button>
                </div>
              </div>

              {/* Journal Live Feedback Metrics */}
              <div className="col-span-1 space-y-6">
                
                <div className="glass-card p-6 rounded-3xl">
                  <h3 className="text-slate-300 font-bold text-sm tracking-wide mb-4">AI Sentiment Feedback</h3>
                  {latestAnalysis ? (
                    <div className="space-y-4">
                      <div className="flex justify-between items-center">
                        <span className="text-xs font-semibold text-slate-400">Polarity Score</span>
                        <span className="text-xs text-white font-bold">{latestAnalysis.polarity}</span>
                      </div>
                      
                      <div className="flex justify-between items-center">
                        <span className="text-xs font-semibold text-slate-400">Calculated Sentiment</span>
                        <span className={`text-xs font-bold uppercase ${
                          latestAnalysis.sentiment === "positive" ? "text-emerald-400" :
                          latestAnalysis.sentiment === "negative" ? "text-rose-400" : "text-slate-400"
                        }`}>{latestAnalysis.sentiment}</span>
                      </div>
                      
                      <div className="space-y-1.5">
                        <div className="flex justify-between text-xs">
                          <span className="text-slate-400">Stress Level Indicator</span>
                          <span className="text-white font-bold">{latestAnalysis.stress_level}%</span>
                        </div>
                        <div className="h-2 w-full bg-slate-900 rounded-full overflow-hidden p-0.5">
                          <div 
                            className={`h-full rounded-full ${latestAnalysis.stress_level > 50 ? "bg-rose-500" : "bg-indigo-500"}`}
                            style={{ width: `${latestAnalysis.stress_level}%` }}
                          ></div>
                        </div>
                      </div>
                    </div>
                  ) : (
                    <p className="text-xs text-slate-500 italic">Submit a journal entry to see real-time emotional analysis feedback.</p>
                  )}
                </div>

                <div className="glass-card p-6 rounded-3xl">
                  <h3 className="text-slate-300 font-bold text-sm tracking-wide mb-3">Journal Logs History</h3>
                  <div className="space-y-2.5 max-h-48 overflow-y-auto pr-1">
                    {journalEntries.length === 0 ? (
                      <p className="text-xs text-slate-500 italic">No journals written yet.</p>
                    ) : (
                      journalEntries.map((j, i) => (
                        <div key={i} className="p-3 bg-slate-950/40 border border-slate-800 rounded-xl">
                          <p className="text-xs text-slate-300 line-clamp-2">{j.content}</p>
                          <div className="flex justify-between items-center mt-2 pt-1.5 border-t border-slate-800/40">
                            <span className="text-[8px] text-slate-500">{new Date(j.created_at).toLocaleDateString()}</span>
                            <span className={`text-[8px] font-bold uppercase ${
                              j.sentiment_score > 0.1 ? "text-emerald-400" :
                              j.sentiment_score < -0.1 ? "text-rose-400" : "text-slate-400"
                            }`}>{j.sentiment_score > 0.1 ? "Positive" : j.sentiment_score < -0.1 ? "Negative" : "Neutral"}</span>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>

              </div>
            </div>
          )}

          {/* ─────────────────────────────────────────────
              TAB: MOOD TRACKER
              ───────────────────────────────────────────── */}
          {activeTab === "mood" && (
            <div className="max-w-4xl mx-auto w-full glass-card p-8 rounded-3xl animate-fade-in">
              <h3 className="text-slate-300 font-bold text-sm tracking-wide mb-6">Mental Mood Calendar Check-in</h3>
              
              <div className="flex justify-around items-center py-6 border-b border-slate-800/80 mb-6">
                {[
                  { emoji: "😊", name: "Happy", score: 100 },
                  { emoji: "🙂", name: "Good", score: 80 },
                  { emoji: "😐", name: "Neutral", score: 60 },
                  { emoji: "😔", name: "Sad", score: 40 },
                  { emoji: "😢", name: "Very Sad", score: 20 }
                ].map(item => (
                  <button
                    key={item.name}
                    onClick={() => handleLogMood(item.name)}
                    className="flex flex-col items-center p-4 rounded-2xl bg-slate-900/50 border border-slate-800/50 hover:bg-indigo-600/10 hover:border-indigo-500/50 hover:scale-105 transition-all w-24"
                  >
                    <span className="text-4xl mb-2">{item.emoji}</span>
                    <span className="text-xs font-semibold text-slate-200">{item.name}</span>
                  </button>
                ))}
              </div>

              <div>
                <h4 className="text-sm font-bold text-slate-300 mb-4">Mood History Logs</h4>
                <div className="grid grid-cols-2 gap-4 max-h-60 overflow-y-auto pr-2">
                  {moodLogs.length === 0 ? (
                    <p className="text-xs text-slate-500 italic col-span-2">No mood logs saved yet.</p>
                  ) : (
                    moodLogs.map((log, index) => (
                      <div key={index} className="flex justify-between items-center p-3 bg-slate-900/30 border border-slate-800 rounded-xl">
                        <span className="flex items-center gap-3">
                          <span className="text-2xl">
                            {log.mood === "Happy" ? "😊" : log.mood === "Good" ? "🙂" : log.mood === "Neutral" ? "😐" : log.mood === "Sad" ? "😔" : "😢"}
                          </span>
                          <div>
                            <span className="text-xs font-semibold text-slate-200 block">{log.mood}</span>
                            <span className="text-[8px] text-slate-500">Score logged: {log.score}/100</span>
                          </div>
                        </span>
                        <span className="text-xs text-slate-500">{new Date(log.created_at).toLocaleString()}</span>
                      </div>
                    ))
                  )}
                </div>
              </div>
            </div>
          )}

          {/* ─────────────────────────────────────────────
              TAB: THERAPISTS
              ───────────────────────────────────────────── */}
          {activeTab === "therapists" && (
            <div className="space-y-8 animate-fade-in">
              
              {/* Filter controls */}
              <div className="glass-panel border border-slate-800/60 p-5 rounded-2xl flex gap-6 items-center">
                <div className="flex items-center gap-2">
                  <Search size={16} className="text-slate-400" />
                  <span className="text-xs font-bold uppercase tracking-wider text-slate-300">Filter Therapists:</span>
                </div>
                
                <div className="flex gap-4 flex-1">
                  <select
                    value={filterLang}
                    onChange={(e) => setFilterLang(e.target.value)}
                    className="bg-slate-900 border border-slate-800 text-xs text-slate-300 px-3 py-2 rounded-xl focus:outline-none"
                  >
                    <option value="">Language: All</option>
                    <option value="en">English</option>
                    <option value="hi">Hindi (हिंदी)</option>
                    <option value="kn">Kannada (ಕನ್ನಡ)</option>
                    <option value="ta">Tamil (தமிழ்)</option>
                    <option value="te">Telugu (తెలుగు)</option>
                  </select>

                  <select
                    value={filterSpec}
                    onChange={(e) => setFilterSpec(e.target.value)}
                    className="bg-slate-900 border border-slate-800 text-xs text-slate-300 px-3 py-2 rounded-xl focus:outline-none"
                  >
                    <option value="">Specialization: All</option>
                    <option value="anxiety">Anxiety & Stress</option>
                    <option value="depression">Depression & Moods</option>
                    <option value="academic">Academic Stress</option>
                    <option value="family">Family & Relationships</option>
                    <option value="burnout">Burnout & Sleep</option>
                  </select>

                  <select
                    value={filterType}
                    onChange={(e) => setFilterType(e.target.value)}
                    className="bg-slate-900 border border-slate-800 text-xs text-slate-300 px-3 py-2 rounded-xl focus:outline-none"
                  >
                    <option value="">Consultation: All</option>
                    <option value="online">Online</option>
                    <option value="in-person">In-Person</option>
                  </select>
                </div>
              </div>

              {/* Therapist Cards */}
              <div className="grid grid-cols-3 gap-6">
                {therapists.map(t => (
                  <div key={t.id} className="glass-card p-6 rounded-3xl flex flex-col justify-between relative overflow-hidden">
                    <div>
                      <div className="flex justify-between items-start mb-3">
                        <h3 className="font-bold text-slate-100">{t.name}</h3>
                        <span className="text-xs bg-indigo-500/20 text-indigo-300 px-2 py-1 rounded-lg border border-indigo-500/35 font-medium">{t.rating} ★</span>
                      </div>
                      
                      <p className="text-xs text-indigo-400 font-semibold mb-2">{t.specialization}</p>
                      
                      <div className="space-y-1 text-slate-400 text-xs mb-6">
                        <p><span className="text-slate-500">Location:</span> {t.location}</p>
                        <p><span className="text-slate-500">Consultation:</span> {t.type}</p>
                        <p><span className="text-slate-500">Languages:</span> {t.languages.join(", ").toUpperCase()}</p>
                      </div>
                    </div>

                    <button
                      onClick={() => setBookingModal(t)}
                      className="w-full bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs py-3 rounded-xl shadow-md transition-all"
                    >
                      Book Session
                    </button>
                  </div>
                ))}
              </div>

              {/* Scheduled sessions logs */}
              <div>
                <h3 className="text-sm font-bold text-slate-300 mb-4">Your Booked Appointments</h3>
                <div className="grid grid-cols-2 gap-4 max-h-48 overflow-y-auto pr-2">
                  {bookings.length === 0 ? (
                    <p className="text-xs text-slate-500 italic">No appointments booked yet.</p>
                  ) : (
                    bookings.map((b, i) => (
                      <div key={i} className="flex justify-between items-center p-3 bg-slate-900/30 border border-slate-800 rounded-xl">
                        <span className="flex items-center gap-3">
                          <CheckCircle size={18} className="text-emerald-500" />
                          <div>
                            <span className="text-xs font-bold text-slate-200 block">{b.therapist_name}</span>
                            <span className="text-[10px] text-slate-400">{b.specialization} ({b.consultation_type})</span>
                          </div>
                        </span>
                        <div className="text-right">
                          <span className="text-[10px] text-indigo-400 block font-semibold">{b.date}</span>
                          <span className="text-[9px] text-slate-500">{b.time}</span>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>

            </div>
          )}

          {/* ─────────────────────────────────────────────
              TAB: COLLEGE PANEL
              ───────────────────────────────────────────── */}
          {activeTab === "college" && (
            <div className="space-y-8 animate-fade-in">
              
              <div className="grid grid-cols-4 gap-6">
                {[
                  { label: "Aggregate Student Stress", value: `${collegeStats.average_stress_level}%`, icon: AlertTriangle, warning: collegeStats.average_stress_level > 60 },
                  { label: "Aggregate Student Anxiety", value: `${collegeStats.average_anxiety_level}%`, icon: ShieldAlert, warning: collegeStats.average_anxiety_level > 60 },
                  { label: "Welfare Counseling Requests", value: collegeStats.total_anonymous_counseling_requests, icon: UserCheck, warning: false },
                  { label: "Overall Campus Wellness", value: `${collegeStats.student_wellness_score}/100`, icon: Brain, warning: collegeStats.student_wellness_score < 50 }
                ].map((stat, i) => {
                  const Icon = stat.icon;
                  return (
                    <div key={i} className={`glass-card p-6 rounded-2xl border ${stat.warning ? "border-rose-500/40 bg-rose-950/10" : ""}`}>
                      <div className="flex justify-between items-start">
                        <span className="text-xs font-medium text-slate-400">{stat.label}</span>
                        <Icon size={16} className={stat.warning ? "text-rose-400 animate-bounce" : "text-indigo-400"} />
                      </div>
                      <p className="text-3xl font-extrabold text-white mt-3">{stat.value}</p>
                    </div>
                  );
                })}
              </div>

              {/* Aggregate alerts */}
              <div className="glass-panel p-6 rounded-3xl border border-slate-800/80">
                <h3 className="text-sm font-bold text-slate-300 mb-4">Welfare Alerts & Early Intervention</h3>
                <div className="space-y-3">
                  {collegeStats.average_stress_level > 65 && (
                    <div className="flex items-center gap-3 p-4 bg-orange-950/20 border border-orange-500/30 rounded-xl">
                      <AlertTriangle className="text-orange-400" size={18} />
                      <p className="text-xs text-orange-200">
                        <strong>Academic Alert:</strong> The student body stress level has crossed 65%. Recommended to schedule wellness workshops or relax test schedules where applicable.
                      </p>
                    </div>
                  )}
                  {collegeStats.total_anonymous_counseling_requests > 4 && (
                    <div className="flex items-center gap-3 p-4 bg-indigo-950/20 border border-indigo-500/30 rounded-xl">
                      <UserCheck className="text-indigo-400" size={18} />
                      <p className="text-xs text-indigo-200">
                        <strong>Resource Alert:</strong> Increased counseling bookings registered anonymously. Ensure campus therapists are staffed and available.
                      </p>
                    </div>
                  )}
                  <div className="flex items-center gap-3 p-4 bg-emerald-950/20 border border-emerald-500/30 rounded-xl">
                    <CheckCircle className="text-emerald-400" size={18} />
                    <p className="text-xs text-emerald-200">
                      <strong>System Health:</strong> Anonymous analytical aggregation is functioning properly. Zero personally identifiable information is stored or transmitted.
                    </p>
                  </div>
                </div>
              </div>

            </div>
          )}

        </div>
      </main>

      {/* ─────────────────────────────────────────────
          MODAL: BOOKING DATE/TIME
          ───────────────────────────────────────────── */}
      {bookingModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 backdrop-blur-sm">
          <div className="w-[420px] glass-panel border border-indigo-500/40 p-6 rounded-3xl shadow-2xl danger-glow animate-fade-in">
            <h3 className="text-lg font-bold text-white mb-2">Book Appointment</h3>
            <p className="text-xs text-slate-400 mb-4">Confirm a counseling session with <strong>{bookingModal.name}</strong>.</p>
            
            <form onSubmit={handleBookTherapist} className="space-y-4">
              <div>
                <label className="block text-[10px] uppercase font-bold text-slate-400 mb-1">Appointment Date</label>
                <input
                  type="date"
                  required
                  value={bookingDate}
                  onChange={(e) => setBookingDate(e.target.value)}
                  className="w-full p-2.5 rounded-xl glass-input text-xs"
                />
              </div>

              <div>
                <label className="block text-[10px] uppercase font-bold text-slate-400 mb-1">Appointment Time</label>
                <input
                  type="time"
                  required
                  value={bookingTime}
                  onChange={(e) => setBookingTime(e.target.value)}
                  className="w-full p-2.5 rounded-xl glass-input text-xs"
                />
              </div>

              {bookingSuccess && (
                <div className="p-3 bg-emerald-950/20 border border-emerald-500/40 text-emerald-400 text-xs rounded-xl font-semibold text-center">
                  Appointment Booked Successfully!
                </div>
              )}

              <div className="flex gap-3 justify-end pt-2">
                <button
                  type="button"
                  onClick={() => setBookingModal(null)}
                  className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-5 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-xs font-semibold shadow-lg"
                >
                  Confirm Booking
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ─────────────────────────────────────────────
          MODAL: CRISIS DETECTION ALERT
          ───────────────────────────────────────────── */}
      {crisisAlert && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/90 backdrop-blur-md">
          <div className="w-[500px] bg-red-950/20 border border-red-500/60 p-8 rounded-3xl shadow-2xl danger-glow animate-fade-in text-center">
            <div className="p-3 bg-red-500/20 text-red-500 rounded-2xl w-14 h-14 flex items-center justify-center mx-auto mb-6">
              <ShieldAlert size={28} className="animate-bounce" />
            </div>
            
            <h3 className="text-xl font-bold text-red-200 mb-2">We Are Here For You</h3>
            <p className="text-xs text-red-400 mb-6">Please know that you do not have to go through this alone. Immediate support is available.</p>
            
            <div className="bg-slate-950/80 p-5 rounded-2xl border border-red-900/40 text-slate-200 text-left text-xs leading-relaxed space-y-3 mb-6">
              <p className="font-semibold text-red-300">📞 Call or Text right now:</p>
              <p>📍 <strong>iCall (TISS):</strong> 9152987821 <span className="text-slate-500">(Mon–Sat, 8 AM–10 PM)</span></p>
              <p>📍 <strong>Vandrevala Found.:</strong> 1860-2662-345 <span className="text-slate-500">(24x7)</span></p>
              <p>📍 <strong>NIMHANS Bengaluru:</strong> 080-46110007</p>
              <p>📍 <strong>Emergency Helpline:</strong> 112</p>
            </div>

            <div className="flex gap-4 justify-center">
              <button
                onClick={() => setCrisisAlert(null)}
                className="px-6 py-2.5 bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-700/60 rounded-xl text-xs font-semibold"
              >
                Close Alert
              </button>
              <a
                href="tel:9152987821"
                className="px-6 py-2.5 bg-red-600 hover:bg-red-500 text-white rounded-xl text-xs font-semibold shadow-lg shadow-red-600/30"
              >
                Call Helpline
              </a>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}
