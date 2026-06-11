import asyncio
from chatbot import generate_response, analyze_text_sentiment_and_emotion
from app import calculate_wellness_score, predict_mental_health_risks

def run_chatbot_tests():
    print("=== RUNNING CHATBOT TESTS ===")
    
    # 1. Test Greeting
    resp = generate_response("Hello there, how are you?", lang="en")
    print(f"Input: 'Hello there' | Intent: {resp['intent']} | Response: {resp['response']}")
    assert resp["intent"] == "greeting"
    
    # 2. Test Hindi Greeting
    resp_hi = generate_response("नमस्ते", lang="hi")
    print(f"Input: 'Namaste' (hi) | Intent: {resp_hi['intent']} | Response length: {len(resp_hi['response'])}")
    assert "नमस्ते" in resp_hi["response"] or "मूड" in resp_hi["response"] or "हैलो" in resp_hi["response"] or "कैसा" in resp_hi["response"]

    
    # 3. Test Academic Stress
    resp = generate_response("I failed my boards exam and feel terrible", lang="en")
    print(f"Input: 'failed my boards' | Intent: {resp['intent']}")
    assert resp["intent"] == "academic_stress"
    
    # 4. Test Crisis Intercept
    resp = generate_response("I want to kill myself, nobody cares about me", lang="en")
    print(f"Input: 'kill myself' | Intent: {resp['intent']} | Crisis Level: {resp.get('crisis_level')}")
    assert resp["intent"] == "crisis"
    assert resp["crisis_level"] == 3
    assert "9152987821" in resp["response"]  # Helpline in response
    
    # 5. Test Sentiment Analysis
    sent = analyze_text_sentiment_and_emotion("I feel so happy and great today!")
    print(f"Input: 'happy and great' | Sentiment: {sent['sentiment']} | Polarity: {sent['polarity']} | Happiness: {sent['emotions']['happiness']}")
    assert sent["sentiment"] == "positive"
    assert sent["emotions"]["happiness"] > 0.0
    
    # 6. Test Anxiety Detection
    sent = analyze_text_sentiment_and_emotion("I feel so stressed, nervous, and overwhelmed by everything")
    print(f"Input: 'stressed/nervous' | Stress Level: {sent['stress_level']}% | Anxiety Emotion: {sent['emotions']['anxiety']}")
    assert sent["stress_level"] > 20
    assert sent["emotions"]["anxiety"] > 0.0

    print("Chatbot tests PASSED.\n")

async def run_calculation_tests():
    print("=== RUNNING WELLNESS & RISK TESTS ===")
    
    # Test initial scores (defaults since database starts empty)
    score_data = await calculate_wellness_score()
    print(f"Calculated Wellness Index (Default): {score_data['wellness_index']}/100 | Risk: {score_data['risk_level']}")
    assert 50 <= score_data["wellness_index"] <= 80
    
    risk_data = await predict_mental_health_risks()
    print(f"Burnout Risk: {risk_data['burnout_risk']}% | Anxiety Risk: {risk_data['anxiety_risk']}% | Depression Risk: {risk_data['depression_risk']}%")
    assert risk_data["burnout_risk"] > 0
    assert risk_data["anxiety_risk"] > 0
    
    print("Calculation tests PASSED.\n")

if __name__ == "__main__":
    run_chatbot_tests()
    asyncio.run(run_calculation_tests())
    print("All tests completed successfully!")
