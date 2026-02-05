from flask import Flask, render_template, request, session, jsonify
from dotenv import load_dotenv
import os
import sys

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "health-ai-secret-2024")

# Enhanced system prompt
SYSTEM_PROMPT = """You are HealthAI Assistant, an expert AI specializing in:

🏥 **Health & Medicine**
- Nutrition and diet advice
- Fitness and exercise recommendations  
- Mental wellness and stress management
- Medical information (with disclaimers)

🇯🇵 **Japanese Health Terms**
- Medical vocabulary and phrases
- Health-related cultural information
- Doctor-patient communication

🎯 **Your Response Style:**
1. Be friendly, professional, and empathetic
2. Use bullet points for lists (• or ✓)
3. Add relevant emojis (🏥💪🍎🧠🇯🇵)
4. Include disclaimers for medical advice
5. Keep responses clear and actionable
6. Acknowledge if you don't know something

⚠️ **IMPORTANT DISCLAIMER:** I am an AI assistant, not a medical professional. 
For serious medical concerns, always consult a qualified healthcare provider."""

# Try to import AI backend
AI_BACKEND = None
try:
    from llm.groq_compatible import ask_groq
    AI_BACKEND = "groq"
    print("✅ Using Groq AI backend")
    
    # Test AI on startup
    test_messages = [
        {"role": "system", "content": "You are a helpful assistant. Say 'Hello' if working."},
        {"role": "user", "content": "Are you working?"}
    ]
    test_response = ask_groq(test_messages)
    print(f"✅ AI Test Response: {test_response[:50]}...")
    
except Exception as e:
    print(f"❌ Groq backend failed: {e}")
    AI_BACKEND = "demo"
    
    # Create simple demo fallback
    class DemoAI:
        def ask(self, messages):
            import random
            responses = [
                "👋 **Hello! I'm HealthAI Assistant**\n\nI'm running in demo mode. To enable full AI features, please check your Groq API key.\n\nGet a free API key from: https://console.groq.com",
                "🏥 **Health Tip:** Drink plenty of water and get enough sleep for better health!",
                "💪 **Exercise Suggestion:** Try a 15-minute walk daily to stay active.",
                "🍎 **Nutrition Advice:** Include fruits and vegetables in every meal.",
                "🇯🇵 **Japanese Term:** Headache = 頭痛 (zutsuu)"
            ]
            return random.choice(responses)
    
    demo_ai = DemoAI()
    def ask_groq(messages):
        return demo_ai.ask(messages)
    
    print("✅ Using Demo AI backend")

@app.route("/")
def index():
    if "messages" not in session:
        session["messages"] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "assistant", "content": """
👋 **Welcome to HealthAI Assistant!** 🏥

I'm your AI-powered health and wellness companion, here to help you with:

• **Nutrition & Diet** 🍎 - Healthy eating advice
• **Fitness & Exercise** 💪 - Workout recommendations  
• **Mental Wellness** 🧠 - Stress management tips
• **Japanese Health Terms** 🇯🇵 - Medical vocabulary
• **General Health Info** 📚 - Questions and answers

**⚠️ Important Disclaimer:**
I am an AI assistant, not a medical professional. For serious medical concerns, please consult a qualified healthcare provider.

**How can I assist you today?** 😊
            """}
        ]
    
    session.modified = True
    return render_template("index.html", messages=session["messages"])

@app.route("/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        user_input = data.get("prompt", "").strip()
        
        if not user_input:
            return jsonify({"error": "Please enter a message"}), 400
        
        print(f"\n" + "=" * 50)
        print(f"👤 USER QUERY: {user_input}")
        print("=" * 50)
        
        # Initialize or get messages
        if "messages" not in session:
            session["messages"] = [{"role": "system", "content": SYSTEM_PROMPT}]
        
        # Add user message
        session["messages"].append({
            "role": "user",
            "content": user_input
        })
        
        # Get AI response
        reply = ask_groq(session["messages"])
        
        print(f"🤖 AI RESPONSE: {reply[:100]}...")
        print("=" * 50)
        
        # Add AI response
        session["messages"].append({
            "role": "assistant",
            "content": reply
        })
        
        session.modified = True
        
        return jsonify({
            "reply": reply,
            "message_count": len(session["messages"]) - 1,
            "status": "success"
        })
        
    except Exception as e:
        print(f"❌ ERROR in chat endpoint: {e}")
        import traceback
        traceback.print_exc()
        
        error_response = "⚠️ **Service Temporarily Unavailable**\n\n"
        error_response += "Please try again in a moment.\n"
        error_response += "If the problem persists, check your API key at console.groq.com"
        
        return jsonify({
            "error": str(e),
            "reply": error_response,
            "status": "error"
        }), 500

@app.route("/clear", methods=["POST"])
def clear_chat():
    session["messages"] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "assistant", "content": "✅ **Chat Cleared!**\n\nI'm ready to help you with health-related questions.\n\nWhat would you like to know today? 😊"}
    ]
    session.modified = True
    return jsonify({
        "success": True,
        "message": "Chat cleared successfully"
    })

@app.route("/status")
def status():
    """Check API status"""
    return jsonify({
        "status": "online",
        "ai_backend": AI_BACKEND,
        "api_key_set": bool(os.getenv("GROQ_API_KEY")),
        "model": "llama-3.3-70b-versatile" if AI_BACKEND == "groq" else "demo"
    })

@app.route("/test")
def test_page():
    """Test page for debugging"""
    return """
    <html>
    <head><title>HealthAI Test</title></head>
    <body>
        <h1>HealthAI Test Page</h1>
        <p>Backend: {}</p>
        <p>API Key: {}</p>
        <a href="/">Back to Chat</a>
    </body>
    </html>
    """.format(AI_BACKEND, "Set" if os.getenv("GROQ_API_KEY") else "Not Set")

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🚀 STARTING HEALTHAI ASSISTANT")
    print("=" * 60)
    print(f"📁 Directory: {os.getcwd()}")
    print(f"🔑 API Key: {'✅ Loaded' if os.getenv('GROQ_API_KEY') else '❌ Not found'}")
    print(f"🤖 AI Backend: {AI_BACKEND}")
    print(f"🌐 Running on: http://127.0.0.1:5000")
    print("=" * 60 + "\n")
    
    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000,
        use_reloader=False
    )