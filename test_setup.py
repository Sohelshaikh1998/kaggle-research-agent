from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Test 1: Check Gemini API
print("✓ Gemini API Key loaded" if os.getenv("GOOGLE_API_KEY") else "✗ Gemini API Key missing")

# Test 2: Check Kaggle
try:
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi()
    api.authenticate()
    print("✓ Kaggle API authenticated")
except Exception as e:
    print(f"✗ Kaggle error: {e}")

# Test 3: Check other imports
try:
    import pandas as pd
    import langgraph
    from langchain_google_genai import ChatGoogleGenerativeAI
    print("✓ All libraries imported successfully")
except Exception as e:
    print(f"✗ Import error: {e}")

print("\n🎉 Setup complete! Ready to build the agent.")
