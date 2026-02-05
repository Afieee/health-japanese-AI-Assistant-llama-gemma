import os
from groq import Groq
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

def print_debug_info():
    """Print debug information about environment"""
    print("\n" + "=" * 50)
    print("HEALTH AI INITIALIZATION")
    print("=" * 50)
    
    api_key = os.getenv("GROQ_API_KEY")
    print(f"🔑 GROQ_API_KEY: {'✅ Found' if api_key else '❌ Not found'}")
    if api_key:
        print(f"   Preview: {api_key[:15]}...")
    
    print("=" * 50 + "\n")

print_debug_info()

class HealthAI:
    def __init__(self):
        print("🔄 Initializing HealthAI...")
        
        self.api_key = os.getenv("GROQ_API_KEY")
        
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found")
        
        print(f"✅ API Key found: {self.api_key[:15]}...")
        
        try:
            # Initialize Groq client
            self.client = Groq(api_key=self.api_key)
            
            # List of available models (prioritize newer ones)
            self.available_models = [
                "llama-3.3-70b-versatile",      # Newest and best
                "llama-3.2-90b-vision-preview", # Alternative
                "llama-3.2-11b-vision-preview", # Lighter option
                "llama-3.2-3b-preview",         # Fastest
                "llama-3.1-8b-instant",         # Good balance
                "llama-3.1-70b-versatile",      # High quality
                "mixtral-8x7b-32768",           # Alternative
                "gemma2-9b-it"                  # Another option
            ]
            
            self.model = self.available_models[0]  # Use first available
            print(f"✅ Groq client initialized")
            print(f"📦 Selected model: {self.model}")
            
            # Test connection with a simple prompt
            print("🔄 Testing API connection...")
            try:
                test_response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": "Say hello"}],
                    max_tokens=10,
                    temperature=0.1
                )
                print(f"✅ API test successful: {test_response.choices[0].message.content}")
                print("🎉 HealthAI initialized successfully!")
                
            except Exception as test_error:
                print(f"⚠️ Primary model failed: {test_error}")
                # Try alternative models
                self._try_alternative_models()
                
        except Exception as e:
            print(f"❌ Error initializing Groq client: {e}")
            self.client = None
    
    def _try_alternative_models(self):
        """Try alternative models if primary fails"""
        print("🔄 Trying alternative models...")
        
        for model in self.available_models[1:]:  # Skip first (already tried)
            try:
                print(f"   Trying model: {model}")
                test_response = self.client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": "Test"}],
                    max_tokens=5
                )
                self.model = model
                print(f"✅ Model {model} works!")
                print(f"   Test response: {test_response.choices[0].message.content}")
                return
            except Exception as e:
                print(f"   ❌ Model {model} failed: {str(e)[:50]}...")
        
        print("❌ All models failed. Please check available models at console.groq.com")
        self.client = None
    
    def ask(self, messages, max_retries=3):
        """
        Main method to get AI response
        """
        if not self.client:
            error_msg = "🤖 **HealthAI Assistant**\n\n"
            error_msg += "⚠️ **AI Service Currently Unavailable**\n\n"
            error_msg += "Possible reasons:\n"
            error_msg += "• API key expired or invalid\n"
            error_msg += "• No internet connection\n"
            error_msg += "• Groq service temporary issue\n\n"
            error_msg += "Please check your API key at: https://console.groq.com\n"
            error_msg += "Or try again in a few minutes."
            return error_msg
        
        # Prepare messages (keep recent conversation)
        if len(messages) > 15:
            # Keep system message and last 14 messages
            recent_messages = [messages[0]] + messages[-14:]
        else:
            recent_messages = messages
        
        print(f"\n📤 Sending to AI (Model: {self.model})")
        print(f"   Messages: {len(recent_messages)}")
        
        for attempt in range(max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=recent_messages,
                    temperature=0.7,
                    max_tokens=800,
                    top_p=0.9,
                    stream=False
                )
                
                reply = response.choices[0].message.content
                print(f"✅ Response received ({len(reply)} chars)")
                return reply
                
            except Exception as e:
                error_msg = str(e)
                print(f"❌ Attempt {attempt + 1} failed: {error_msg}")
                
                # Check for specific errors
                if "model_decommissioned" in error_msg:
                    print("🔄 Model decommissioned, trying alternative...")
                    self._try_alternative_models()
                    if self.client:
                        continue  # Retry with new model
                
                if "rate limit" in error_msg.lower():
                    wait = 3
                    print(f"   ⏳ Rate limited. Waiting {wait}s...")
                    time.sleep(wait)
                elif attempt < max_retries - 1:
                    wait = 1 * (attempt + 1)
                    print(f"   ⏳ Retrying in {wait}s...")
                    time.sleep(wait)
                else:
                    # User-friendly error message
                    if "model_decommissioned" in error_msg:
                        return "🔄 **Model Update Required**\n\nOur AI model has been updated. Please refresh the page to use the latest version."
                    elif "rate limit" in error_msg.lower():
                        return "⏳ **Rate Limit Reached**\n\nPlease wait a moment before sending more messages."
                    else:
                        return f"⚠️ **Temporary Service Issue**\n\nPlease try again in a moment.\n\nError: {error_msg[:100]}"

# Initialize HealthAI instance
health_ai = None
try:
    health_ai = HealthAI()
except Exception as e:
    print(f"❌ Failed to initialize HealthAI: {e}")
    health_ai = None

def ask_groq(messages):
    """
    Public interface for the AI
    """
    if health_ai is None:
        return "🤖 **Welcome to HealthAI!**\n\nI'm currently initializing...\n\nPlease check:\n1. Your API key is correct\n2. You have internet connection\n3. Refresh the page in a few seconds"
    
    return health_ai.ask(messages)