"""
Standalone test file for USPTO PatentsView API
Tests the exact same logic as patent_service.py with detailed debugging

Usage:
    python test_patent_service.py
"""

import httpx
import json
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

USPTO_API_KEY = os.getenv("USPTO_API_KEY", "")

def test_working_example():
    """
    Test using the EXACT format from your working example
    This should work 100%
    """
    print("\n" + "="*70)
    print("TEST 1: Your Working Example (GET with params)")
    print("="*70)
    
    url = "https://search.patentsview.org/api/v1/patent/"
    headers = {
        "X-Api-Key": USPTO_API_KEY,
        "accept": "application/json"
    }
    params = {
        "f": json.dumps(["patent_id", "patent_title", "patent_date"]),
        "o": json.dumps({"size": 200}),
        "q": json.dumps({"patent_id": ["D345393", "10905426", "11172927"]}),
        "s": json.dumps([{"patent_id": "asc"}])
    }
    
    print(f"\n URL: {url}")
    print(f" API Key: {USPTO_API_KEY[:10]}..." if USPTO_API_KEY else "  No API Key!")
    print(f"\n Headers:")
    for k, v in headers.items():
        if k == "X-Api-Key":
            print(f"   {k}: {v[:10]}...")
        else:
            print(f"   {k}: {v}")
    
    print(f"\n Params:")
    for k, v in params.items():
        print(f"   {k}: {v}")
    
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.get(url, headers=headers, params=params)
        
        print(f"\n Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f" SUCCESS!")
            print(f"   Error: {data.get('error')}")
            print(f"   Count: {data.get('count')}")
            print(f"   Total Hits: {data.get('total_hits')}")
            if data.get('patents'):
                print(f"   First Patent: {data['patents'][0].get('patent_id')}")
        else:
            print(f" FAILED!")
            print(f"   Response: {response.text[:500]}")
            
    except Exception as e:
        print(f" EXCEPTION: {e}")


def test_text_search_simple():
    """
    Test text search with simple query (closer to what we need)
    """
    print("\n" + "="*70)
    print("TEST 2: Simple Text Search (like documentation example)")
    print("="*70)
    
    url = "https://search.patentsview.org/api/v1/patent/"
    headers = {
        "X-Api-Key": USPTO_API_KEY,
        "accept": "application/json"
    }
    
    # Simple text search query
    params = {
        "q": json.dumps({
            "_text_all": {
                "patent_abstract": "machine learning"
            }
        }),
        "f": json.dumps(["patent_id", "patent_title", "patent_abstract"]),
        "o": json.dumps({"size": 5})
    }
    
    print(f"\n URL: {url}")
    print(f" API Key: {USPTO_API_KEY[:10]}..." if USPTO_API_KEY else "  No API Key!")
    print(f"\n Headers:")
    for k, v in headers.items():
        if k == "X-Api-Key":
            print(f"   {k}: {v[:10]}...")
        else:
            print(f"   {k}: {v}")
    
    print(f"\n Params:")
    for k, v in params.items():
        print(f"   {k}: {v}")
    
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.get(url, headers=headers, params=params)
        
        print(f"\n Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f" SUCCESS!")
            print(f"   Error: {data.get('error')}")
            print(f"   Count: {data.get('count')}")
            print(f"   Total Hits: {data.get('total_hits')}")
            if data.get('patents'):
                print(f"   First Patent: {data['patents'][0].get('patent_id')}")
                print(f"   Title: {data['patents'][0].get('patent_title', '')[:60]}...")
        else:
            print(f" FAILED!")
            print(f"   Response: {response.text[:500]}")
            
    except Exception as e:
        print(f" EXCEPTION: {e}")


def test_current_implementation():
    """
    Test the EXACT implementation from patent_service.py
    """
    print("\n" + "="*70)
    print("TEST 3: Current Implementation (from patent_service.py)")
    print("="*70)
    
    query_terms = "passive ventilation thermal mass"
    
    url = "https://search.patentsview.org/api/v1/patent/"
    
    params = {
        "q": json.dumps({
            "_text_all": {
                "patent_abstract": query_terms
            }
        }),
        "f": json.dumps([
            "patent_id",
            "patent_number", 
            "patent_title",
            "patent_abstract",
            "patent_date"
        ]),
        "s": json.dumps([
            {"patent_date": "desc"}
        ]),
        "o": json.dumps({
            "size": 5
        })
    }
    
    headers = {
        "X-Api-Key": USPTO_API_KEY,
        "accept": "application/json"
    }
    
    print(f"\n URL: {url}")
    print(f" API Key: {USPTO_API_KEY[:10]}..." if USPTO_API_KEY else "  No API Key!")
    print(f" Search Terms: {query_terms}")
    print(f"\n Headers:")
    for k, v in headers.items():
        if k == "X-Api-Key":
            print(f"   {k}: {v[:10]}...")
        else:
            print(f"   {k}: {v}")
    
    print(f"\n Params:")
    for k, v in params.items():
        print(f"   {k}: {v}")
    
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.get(url, headers=headers, params=params)
        
        print(f"\n Status Code: {response.status_code}")
        print(f" Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f" SUCCESS!")
            print(f"   Error: {data.get('error')}")
            print(f"   Count: {data.get('count')}")
            print(f"   Total Hits: {data.get('total_hits')}")
            
            patents = data.get('patents', [])
            if patents:
                print(f"\n   Found {len(patents)} patents:")
                for i, patent in enumerate(patents, 1):
                    patent_id = patent.get('patent_number') or patent.get('patent_id', 'N/A')
                    title = patent.get('patent_title', 'No Title')
                    date = patent.get('patent_date', 'N/A')
                    print(f"   {i}. {patent_id} | {date} | {title[:50]}...")
            else:
                print(f"   No patents in response")
        else:
            print(f" FAILED!")
            print(f"   Response Body: {response.text[:1000]}")
            
    except Exception as e:
        print(f" EXCEPTION: {e}")
        import traceback
        traceback.print_exc()


def test_post_method():
    """
    Test using POST method instead of GET (alternative approach)
    """
    print("\n" + "="*70)
    print("TEST 4: POST Method (alternative)")
    print("="*70)
    
    url = "https://search.patentsview.org/api/v1/patent/"
    headers = {
        "X-Api-Key": USPTO_API_KEY,
        "accept": "application/json",
        "Content-Type": "application/json"
    }
    
    body = {
        "q": {
            "_text_all": {
                "patent_abstract": "thermal cooling"
            }
        },
        "f": ["patent_id", "patent_title", "patent_date"],
        "o": {"size": 5}
    }
    
    print(f"\n URL: {url}")
    print(f" API Key: {USPTO_API_KEY[:10]}..." if USPTO_API_KEY else "  No API Key!")
    print(f"\n Headers:")
    for k, v in headers.items():
        if k == "X-Api-Key":
            print(f"   {k}: {v[:10]}...")
        else:
            print(f"   {k}: {v}")
    
    print(f"\n Body:")
    print(f"   {json.dumps(body, indent=2)}")
    
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(url, headers=headers, json=body)
        
        print(f"\n Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f" SUCCESS!")
            print(f"   Error: {data.get('error')}")
            print(f"   Count: {data.get('count')}")
            print(f"   Total Hits: {data.get('total_hits')}")
        else:
            print(f" FAILED!")
            print(f"   Response: {response.text[:500]}")
            
    except Exception as e:
        print(f" EXCEPTION: {e}")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("USPTO PatentsView API - Comprehensive Test Suite")
    print("="*70)
    
    if not USPTO_API_KEY:
        print("\n  WARNING: USPTO_API_KEY not found in .env file!")
        print("   All tests will fail without a valid API key.")
        print("   Get your key from: https://patentsview.org/apis/keyrequest\n")
        exit(1)
    
    print(f"\n✓ API Key loaded: {USPTO_API_KEY[:10]}...{USPTO_API_KEY[-4:]}")
    
    # Run all tests
    test_working_example()
    test_text_search_simple()
    test_current_implementation()
    test_post_method()
    
    print("\n" + "="*70)
    print("Test Suite Complete")
    print("="*70)
    print("\n Next Steps:")
    print("   - If Test 1 passes: Your API key is valid")
    print("   - If Test 2 passes: Text search works")
    print("   - If Test 3 fails: Check the error message for specific issues")
    print("   - If all fail: Check your API key validity\n")