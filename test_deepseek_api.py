#!/usr/bin/env python3
"""
Test script for DeepSeek API integration.

This script verifies that:
1. API key is configured correctly
2. Connection to DeepSeek API works
3. API calls return expected responses

Usage:
    python test_deepseek_api.py
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.llm_deepseek import DeepSeekLLM
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_api_key():
    """Test if API key is configured."""
    print("\n" + "="*60)
    print("🔑 Testing API Key Configuration")
    print("="*60)
    
    load_dotenv()
    api_key = os.getenv("DEEPSEEK_API_KEY")
    
    if not api_key:
        print("❌ ERROR: DEEPSEEK_API_KEY not found in environment variables")
        print("\n💡 Solution:")
        print("   1. Create a .env file in the project root")
        print("   2. Add: DEEPSEEK_API_KEY=sk-your-actual-key-here")
        print("   3. Get your API key from: https://platform.deepseek.com/")
        return False
    
    if api_key.startswith("sk-") and len(api_key) > 20:
        print(f"✅ API Key found: {api_key[:7]}...{api_key[-4:]}")
        return True
    else:
        print(f"⚠️  WARNING: API key format looks unusual: {api_key[:20]}...")
        print("   Expected format: sk-...")
        return True  # Still try to use it


def test_connection():
    """Test basic connection to DeepSeek API."""
    print("\n" + "="*60)
    print("🌐 Testing API Connection")
    print("="*60)
    
    try:
        llm = DeepSeekLLM()
        print(f"✅ Client initialized successfully")
        print(f"   Model: {llm.model}")
        print(f"   Base URL: {llm.base_url}")
        return llm
    except ValueError as e:
        print(f"❌ ERROR: {e}")
        return None
    except Exception as e:
        print(f"❌ ERROR: Failed to initialize client: {e}")
        return None


def test_simple_request(llm: DeepSeekLLM):
    """Test a simple API request."""
    print("\n" + "="*60)
    print("📤 Testing Simple API Request")
    print("="*60)
    
    test_prompt = "Say 'Hello, DeepSeek API is working!' in one sentence."
    
    print(f"📝 Prompt: {test_prompt}")
    print("⏳ Sending request...")
    
    try:
        response = llm.generate(
            prompt=test_prompt,
            temperature=0.7,
            max_tokens=100
        )
        
        print("\n✅ SUCCESS! API is working correctly.")
        print("\n📥 Response:")
        print("-" * 60)
        print(response)
        print("-" * 60)
        return True
        
    except Exception as e:
        error_msg = str(e)
        
        # Check for specific error types
        if "401" in error_msg or "Authentication" in error_msg or "invalid" in error_msg.lower():
            print("\n❌ AUTHENTICATION ERROR")
            print("   Your API key appears to be invalid or expired.")
            print("\n💡 Solution:")
            print("   1. Check your API key at: https://platform.deepseek.com/")
            print("   2. Make sure you copied the full key (starts with 'sk-')")
            print("   3. Verify the key is active in your DeepSeek dashboard")
            print("   4. Update DEEPSEEK_API_KEY in your .env file")
            
        elif "429" in error_msg or "rate limit" in error_msg.lower():
            print("\n⚠️  RATE LIMIT ERROR")
            print("   You've exceeded the API rate limit.")
            print("\n💡 Solution:")
            print("   Wait a few moments and try again.")
            
        elif "timeout" in error_msg.lower():
            print("\n⚠️  TIMEOUT ERROR")
            print("   The API request timed out.")
            print("\n💡 Solution:")
            print("   Check your internet connection and try again.")
            
        else:
            print(f"\n❌ ERROR: {error_msg}")
            print("\n💡 Check:")
            print("   1. Your internet connection")
            print("   2. DeepSeek API status: https://status.deepseek.com/")
            print("   3. Your API key permissions")
        
        return False


def test_contract_analysis(llm: DeepSeekLLM):
    """Test a more complex request (contract analysis)."""
    print("\n" + "="*60)
    print("📋 Testing Contract Analysis Request")
    print("="*60)
    
    contract_code = """
    function withdraw(uint _amount) public {
        require(balances[msg.sender] >= _amount);
        (bool sent, ) = msg.sender.call{value: _amount}("");
        require(sent, "Failed to send Ether");
        balances[msg.sender] -= _amount;
    }
    """
    
    prompt = f"""Analyze this Solidity function for security vulnerabilities. 
    Focus on reentrancy issues. Keep response brief (2-3 sentences).

    {contract_code}
    """
    
    print("📝 Analyzing contract function...")
    print("⏳ Sending request...")
    
    try:
        response = llm.generate(
            prompt=prompt,
            temperature=0.3,  # Lower temperature for more focused analysis
            max_tokens=200,
            system_message="You are a smart contract security auditor. Provide concise security analysis."
        )
        
        print("\n✅ Contract analysis successful!")
        print("\n📥 Analysis:")
        print("-" * 60)
        print(response)
        print("-" * 60)
        return True
        
    except Exception as e:
        print(f"\n⚠️  Contract analysis failed: {e}")
        print("   (This is okay if the simple test passed)")
        return False


def test_streaming(llm: DeepSeekLLM):
    """Test streaming response (optional)."""
    print("\n" + "="*60)
    print("🌊 Testing Streaming Response (Optional)")
    print("="*60)
    
    try:
        print("📝 Prompt: Count from 1 to 5")
        print("⏳ Streaming response...\n")
        
        full_response = ""
        for chunk in llm.generate_stream(
            prompt="Count from 1 to 5, one number per line.",
            temperature=0.7,
            max_tokens=50
        ):
            print(chunk, end='', flush=True)
            full_response += chunk
        
        print("\n\n✅ Streaming test successful!")
        return True
        
    except Exception as e:
        print(f"\n⚠️  Streaming test failed: {e}")
        print("   (This is optional, non-streaming mode works fine)")
        return False


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("🧪 DeepSeek API Test Suite")
    print("="*60)
    print("\nThis script will test your DeepSeek API configuration.")
    
    results = {
        "API Key": False,
        "Connection": False,
        "Simple Request": False,
        "Contract Analysis": False,
        "Streaming": False
    }
    
    # Test 1: API Key
    results["API Key"] = test_api_key()
    if not results["API Key"]:
        print("\n" + "="*60)
        print("❌ TEST FAILED: API key not configured")
        print("="*60)
        sys.exit(1)
    
    # Test 2: Connection
    llm = test_connection()
    if not llm:
        print("\n" + "="*60)
        print("❌ TEST FAILED: Could not initialize client")
        print("="*60)
        sys.exit(1)
    results["Connection"] = True
    
    # Test 3: Simple Request
    results["Simple Request"] = test_simple_request(llm)
    if not results["Simple Request"]:
        print("\n" + "="*60)
        print("❌ TEST FAILED: API request failed")
        print("="*60)
        sys.exit(1)
    
    # Test 4: Contract Analysis (optional, but recommended)
    results["Contract Analysis"] = test_contract_analysis(llm)
    
    # Test 5: Streaming (optional)
    try:
        results["Streaming"] = test_streaming(llm)
    except:
        pass
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Summary")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {test_name:.<30} {status}")
    
    all_critical_passed = all([
        results["API Key"],
        results["Connection"],
        results["Simple Request"]
    ])
    
    if all_critical_passed:
        print("\n" + "="*60)
        print("🎉 SUCCESS! DeepSeek API is working correctly!")
        print("="*60)
        print("\n✅ Your configuration is ready to use.")
        print("   You can now run: streamlit run app/main.py")
        sys.exit(0)
    else:
        print("\n" + "="*60)
        print("❌ Some critical tests failed")
        print("="*60)
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

