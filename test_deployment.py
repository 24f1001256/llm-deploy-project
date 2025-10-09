#!/usr/bin/env python3
"""
Test script for the LLM Code Deployment API
Usage: python test_deployment.py <api_url>
Example: python test_deployment.py http://localhost:5000
"""

import sys
import json
import requests
import uuid
from datetime import datetime

def test_round_1(api_url, email, secret):
    """Test Round 1 deployment"""
    
    print("\n" + "="*60)
    print("TESTING ROUND 1 DEPLOYMENT")
    print("="*60)
    
    task_id = f"test-sum-sales-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    payload = {
        "email": email,
        "secret": secret,
        "task": task_id,
        "round": 1,
        "nonce": str(uuid.uuid4()),
        "brief": "Publish a single-page site that displays 'Hello World' in large text, uses Bootstrap 5 from CDN, and has a blue background.",
        "checks": [
            "Page displays 'Hello World'",
            "Bootstrap 5 is loaded from CDN",
            "Background is blue",
            "Repo has MIT license",
            "README.md is professional"
        ],
        "evaluation_url": "https://httpbin.org/post",
        "attachments": []
    }
    
    print(f"\nTask ID: {task_id}")
    print(f"Sending request to: {api_url}/api/deploy")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(
            f"{api_url}/api/deploy",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=300  # 5 minutes timeout for LLM generation
        )
        
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("\n✅ Round 1 deployment SUCCESSFUL!")
            result = response.json()
            print(f"Repository URL: {result.get('repo_url')}")
            print(f"GitHub Pages URL: {result.get('pages_url')}")
            return task_id, True
        else:
            print("\n❌ Round 1 deployment FAILED!")
            return task_id, False
            
    except requests.exceptions.Timeout:
        print("\n❌ Request timed out (this is expected for first LLM call)")
        print("The deployment may still succeed in the background.")
        return task_id, False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return task_id, False

def test_round_2(api_url, email, secret, task_id):
    """Test Round 2 deployment (update)"""
    
    print("\n" + "="*60)
    print("TESTING ROUND 2 DEPLOYMENT (UPDATE)")
    print("="*60)
    
    payload = {
        "email": email,
        "secret": secret,
        "task": task_id,
        "round": 2,
        "nonce": str(uuid.uuid4()),
        "brief": "Update the page to display 'Hello World - Updated!' and add a button that shows an alert when clicked.",
        "checks": [
            "Page displays 'Hello World - Updated!'",
            "Page has a clickable button",
            "Button shows alert on click",
            "Bootstrap 5 is still loaded",
            "README.md is updated"
        ],
        "evaluation_url": "https://httpbin.org/post",
        "attachments": []
    }
    
    print(f"\nTask ID: {task_id}")
    print(f"Sending request to: {api_url}/api/deploy")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(
            f"{api_url}/api/deploy",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=300
        )
        
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("\n✅ Round 2 deployment SUCCESSFUL!")
            result = response.json()
            print(f"Repository URL: {result.get('repo_url')}")
            print(f"GitHub Pages URL: {result.get('pages_url')}")
            return True
        else:
            print("\n❌ Round 2 deployment FAILED!")
            return False
            
    except requests.exceptions.Timeout:
        print("\n❌ Request timed out")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

def test_health(api_url):
    """Test health endpoint"""
    
    print("\n" + "="*60)
    print("TESTING HEALTH ENDPOINT")
    print("="*60)
    
    try:
        response = requests.get(f"{api_url}/health", timeout=10)
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            print("\n✅ Health check PASSED!")
            return True
        else:
            print("\n❌ Health check FAILED!")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

def test_invalid_secret(api_url, email):
    """Test with invalid secret"""
    
    print("\n" + "="*60)
    print("TESTING INVALID SECRET (Should Fail)")
    print("="*60)
    
    payload = {
        "email": email,
        "secret": "wrong_secret_123",
        "task": "test-task-fail",
        "round": 1,
        "nonce": str(uuid.uuid4()),
        "brief": "Test task",
        "checks": ["Test"],
        "evaluation_url": "https://httpbin.org/post",
        "attachments": []
    }
    
    print(f"\nSending request with invalid secret")
    
    try:
        response = requests.post(
            f"{api_url}/api/deploy",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        print(f"\nStatus Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 403:
            print("\n✅ Invalid secret correctly REJECTED!")
            return True
        else:
            print("\n❌ Invalid secret was NOT rejected (security issue)!")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python test_deployment.py <api_url> [email] [secret]")
        print("Example: python test_deployment.py http://localhost:5000")
        print("\nOr with credentials:")
        print("python test_deployment.py http://localhost:5000 student@example.com your_secret")
        sys.exit(1)
    
    api_url = sys.argv[1].rstrip('/')
    
    # Get credentials from command line or prompt
    if len(sys.argv) >= 4:
        email = sys.argv[2]
        secret = sys.argv[3]
    else:
        email = input("Enter your email: ")
        secret = input("Enter your secret: ")
    
    print("\n" + "="*60)
    print("LLM CODE DEPLOYMENT - TEST SUITE")
    print("="*60)
    print(f"API URL: {api_url}")
    print(f"Email: {email}")
    print(f"Secret: {'*' * len(secret)}")
    
    results = {
        "health": False,
        "invalid_secret": False,
        "round_1": False,
        "round_2": False
    }
    
    # Test 1: Health check
    results["health"] = test_health(api_url)
    
    # Test 2: Invalid secret
    results["invalid_secret"] = test_invalid_secret(api_url, email)
    
    # Test 3: Round 1 deployment
    task_id, results["round_1"] = test_round_1(api_url, email, secret)
    
    # Test 4: Round 2 deployment (only if Round 1 succeeded)
    if results["round_1"]:
        input("\nPress Enter to continue with Round 2 test (or Ctrl+C to exit)...")
        results["round_2"] = test_round_2(api_url, email, secret, task_id)
    else:
        print("\n⚠️ Skipping Round 2 test (Round 1 failed)")
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Health Check:     {'✅ PASS' if results['health'] else '❌ FAIL'}")
    print(f"Invalid Secret:   {'✅ PASS' if results['invalid_secret'] else '❌ FAIL'}")
    print(f"Round 1 Deploy:   {'✅ PASS' if results['round_1'] else '❌ FAIL'}")
    print(f"Round 2 Deploy:   {'✅ PASS' if results['round_2'] else '⚠️ SKIPPED' if not results['round_1'] else '❌ FAIL'}")
    
    passed = sum(1 for v in results.values() if v)
    total = len([k for k in results.keys() if k != 'round_2' or results['round_1']])
    
    print(f"\nTotal: {passed}/{total} tests passed")
    print("="*60)

if __name__ == "__main__":
    main()