#!/usr/bin/env python
"""
Environment Setup Validator
Tests connectivity and validates all required configurations.

Usage: python validate_setup.py
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from config import EnvConfig
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)
logger = logging.getLogger(__name__)


def test_upstox_token():
    """Test if Upstox token is configured and valid."""
    print("\n" + "="*70)
    print("🔍 Testing Upstox Configuration")
    print("="*70)
    
    if not EnvConfig.UPSTOX_ACCESS_TOKEN:
        print("❌ UPSTOX_ACCESS_TOKEN not set")
        print("   → Run: python get_upstox_token.py --api-key YOUR_KEY --api-secret YOUR_SECRET")
        return False
    
    try:
        import requests
        headers = {
            "Authorization": f"Bearer {EnvConfig.UPSTOX_ACCESS_TOKEN}",
            "Content-Type": "application/json",
        }
        resp = requests.get(
            "https://api.upstox.com/v2/user/profile",
            headers=headers,
            timeout=10
        )
        
        if resp.status_code == 200:
            print("✅ Upstox token is valid")
            data = resp.json()
            user = data.get("data", {}).get("user_name", "Unknown")
            print(f"   Logged in as: {user}")
            return True
        elif resp.status_code == 401:
            print("❌ Upstox token is invalid or expired")
            print("   → Run: python get_upstox_token.py --api-key YOUR_KEY --api-secret YOUR_SECRET")
            return False
        else:
            print(f"⚠️  Upstox API returned status {resp.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("⚠️  Cannot reach Upstox API (network issue?)")
        return False
    except Exception as e:
        print(f"⚠️  Error testing Upstox: {e}")
        return False


def test_ollama():
    """Test if Ollama is running and accessible."""
    print("\n" + "="*70)
    print("🤖 Testing Ollama Configuration")
    print("="*70)
    
    try:
        import requests
        
        url = f"{EnvConfig.OLLAMA_BASE_URL}/api/tags"
        resp = requests.get(url, timeout=5)
        
        if resp.status_code == 200:
            models = resp.json().get("models", [])
            if models:
                model_names = [m.get("name", "Unknown") for m in models[:5]]
                print(f"✅ Ollama is running at {EnvConfig.OLLAMA_BASE_URL}")
                print(f"   Available models: {', '.join(model_names)}")
                
                # Check if configured model is available
                available_model_names = {m.get("name", "") for m in models}
                if EnvConfig.OLLAMA_MODEL in available_model_names:
                    print(f"✅ Model '{EnvConfig.OLLAMA_MODEL}' is available")
                    return True
                else:
                    print(f"⚠️  Model '{EnvConfig.OLLAMA_MODEL}' not found")
                    print(f"   → Run: ollama pull {EnvConfig.OLLAMA_MODEL}")
                    return False
            else:
                print("⚠️  Ollama is running but no models are installed")
                print(f"   → Run: ollama pull {EnvConfig.OLLAMA_MODEL}")
                return False
        else:
            print(f"❌ Ollama returned HTTP {resp.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to Ollama at {EnvConfig.OLLAMA_BASE_URL}")
        print("   → Make sure Ollama is installed and running:")
        print("   → https://ollama.com/download")
        print("   → Run: ollama serve")
        return False
    except Exception as e:
        print(f"❌ Error checking Ollama: {e}")
        return False


def test_env_file():
    """Check if .env file exists and contains values."""
    print("\n" + "="*70)
    print("📝 Checking Environment File")
    print("="*70)
    
    env_path = Path(__file__).parent / ".env"
    
    if env_path.exists():
        print(f"✅ .env file found at {env_path}")
        
        with open(env_path, "r", encoding="utf-8") as f:
            content = f.read()
            lines = [l for l in content.split("\n") if l.strip() and not l.startswith("#")]
            filled_count = sum(1 for l in lines if "=" in l and l.split("=")[1].strip())
            
            print(f"   Configured values: {filled_count}/{len(lines)}")
        return True
    else:
        print(f"❌ .env file not found at {env_path}")
        print("   → Create it: cp .env.example .env")
        return False


def test_dependencies():
    """Check if required packages are installed."""
    print("\n" + "="*70)
    print("📦 Checking Python Dependencies")
    print("="*70)
    
    required_packages = {
        "streamlit": "streamlit",
        "xgboost": "xgboost",
        "sklearn": "scikit-learn",
        "pandas": "pandas",
        "numpy": "numpy",
        "plotly": "plotly",
        "requests": "requests",
        "dotenv": "python-dotenv",
    }
    
    all_present = True
    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
            print(f"✅ {package_name}")
        except ImportError:
            print(f"❌ {package_name} - MISSING")
            all_present = False
    
    if not all_present:
        print("\n   Install missing packages:")
        print("   → pip install -r requirements.txt")
    
    return all_present


def print_summary(results):
    """Print test summary."""
    print("\n" + "="*70)
    print("📊 Setup Validation Summary")
    print("="*70)
    
    total = len(results)
    passed = sum(results.values())
    failed = total - passed
    
    print(f"\n✅ Passed: {passed}/{total}")
    print(f"❌ Failed: {failed}/{total}")
    
    if failed == 0:
        print("\n🎉 All systems ready! Run: streamlit run app.py")
    else:
        print("\n⚠️  Fix the errors above before running the app")
    
    print("="*70 + "\n")


def main():
    """Run all validation tests."""
    print("\n📋 StockSage AI - Environment Setup Validator\n")
    
    results = {
        "Environment File": test_env_file(),
        "Dependencies": test_dependencies(),
        "Upstox API": test_upstox_token(),
        "Ollama LLM": test_ollama(),
    }
    
    # Show current configuration
    print("\n" + "="*70)
    print("⚙️  Current Configuration")
    print("="*70)
    EnvConfig.print_status()
    
    # Print summary
    print_summary(results)
    
    # Return exit code
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
