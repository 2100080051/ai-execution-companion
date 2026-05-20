"""
Test script to verify API credentials and connections
"""
import os
import sys

def test_groq_api():
    """Test Groq API connection"""
    print("\n" + "="*60)
    print("Testing Groq API")
    print("="*60)
    
    try:
        from groq import Groq
        
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            print("❌ Groq API: FAILED - No API key configured")
            return False
        
        client = Groq(api_key=api_key)
        
        message = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": "Say 'Groq API is working!' in one sentence."}
            ],
            max_tokens=100,
        )
        
        response_text = message.choices[0].message.content
        print(f"✅ Groq API: SUCCESS")
        print(f"   Model: llama-3.1-70b-versatile")
        print(f"   Response: {response_text}")
        return True
        
    except Exception as e:
        print(f"❌ Groq API: FAILED")
        print(f"   Error: {str(e)}")
        return False


def test_nvidia_mistral_api():
    """Test NVIDIA Mistral API connection"""
    print("\n" + "="*60)
    print("Testing NVIDIA/Mistral API")
    print("="*60)
    
    try:
        import requests
        
        api_key = os.getenv("NVIDIA_API_KEY")
        model = os.getenv("NVIDIA_MODEL", "mistralai/mistral-large-3-675b-instruct-2512")
        
        if not api_key:
            print("❌ NVIDIA API: FAILED - No API key configured")
            return False
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": "Say 'NVIDIA Mistral API is working!' in one sentence."}
            ],
            "temperature": 0.5,
            "max_tokens": 100
        }
        
        response = requests.post(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=120
        )
        
        if response.status_code == 200:
            data = response.json()
            response_text = data['choices'][0]['message']['content']
            print(f"✅ NVIDIA/Mistral API: SUCCESS")
            print(f"   Model: {model}")
            print(f"   Response: {response_text}")
            return True
        else:
            print(f"❌ NVIDIA API: FAILED")
            print(f"   Status Code: {response.status_code}")
            print(f"   Error: {response.text[:200] if response.text else 'No response'}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"❌ NVIDIA API: TIMEOUT")
        print(f"   The API endpoint is not responding in time.")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"❌ NVIDIA API: CONNECTION ERROR")
        print(f"   Network issue: {str(e)[:100]}")
        return False
    except ImportError:
        print("❌ NVIDIA API: FAILED - requests library not installed")
        print("   Install with: pip install requests")
        return False
    except Exception as e:
        print(f"❌ NVIDIA API: FAILED")
        print(f"   Error: {str(e)[:200]}")
        return False


def test_database():
    """Test PostgreSQL database connection"""
    print("\n" + "="*60)
    print("Testing PostgreSQL Database")
    print("="*60)
    
    try:
        from sqlalchemy import create_engine, text
        
        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            print("❌ Database: FAILED - No DATABASE_URL configured")
            return False
        
        # Create engine
        engine = create_engine(database_url, echo=False)
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            result.fetchone()
        
        print(f"✅ PostgreSQL Database: SUCCESS")
        print(f"   Connection: Database operational")
        
        # Try to initialize tables
        try:
            from app.database import init_db
            init_db()
            print(f"   Tables: Initialized successfully")
        except Exception as e:
            print(f"   Warning: Could not initialize tables: {str(e)[:100]}")
        
        return True
        
    except Exception as e:
        print(f"❌ PostgreSQL Database: FAILED")
        print(f"   Error: {str(e)[:200]}")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("API & DATABASE CONFIGURATION TEST")
    print("="*60)
    
    # Load environment
    from dotenv import load_dotenv
    load_dotenv()
    
    results = {
        "Groq API": test_groq_api(),
        "NVIDIA Mistral API": test_nvidia_mistral_api(),
        "PostgreSQL Database": test_database(),
    }
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    for service, status in results.items():
        status_str = "✅ PASS" if status else "❌ FAIL"
        print(f"{service:.<40} {status_str}")
    
    all_pass = all(results.values())
    print("\n" + ("="*60))
    if all_pass:
        print("✅ ALL TESTS PASSED - System is ready!")
    else:
        print("⚠️  Some tests failed - Check configuration above")
    print("="*60 + "\n")
    
    return all_pass


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
