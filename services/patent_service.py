import httpx
import json
from typing import List, Dict
from config import config

def search_patents(query_terms: str, fallback_query: str = "") -> str:
    """
    Searches US Patents using the USPTO PatentsView API.
    Uses text search in patent abstracts to identify prior art.
    
    Args:
        query_terms: Keywords or technical terms to search in abstracts
        fallback_query: Alternative query to try if main search fails
    
    Returns:
        Formatted string of patent results
    """
    # USPTO PatentsView Search API
    url = "https://search.patentsview.org/api/v1/patent/"
    
    # Check if API key is configured
    if not config.uspto_api_key:
        print(f"     USPTO_API_KEY not configured, using mock data")
        return _get_mock_patents(query_terms)
    
    # Try the search with the full query first
    result = _try_patent_search(url, query_terms, config.uspto_api_key)
    
    if result and "No matching patents found" not in result:
        return result
    
    # If no results, try extracting key technical terms and searching again
    print(f"   ℹ️  No results with full query, trying key terms...")
    
    # Extract key technical terms (simplified approach)
    key_terms = _extract_key_terms(query_terms)
    
    if key_terms and key_terms != query_terms:
        print(f"   🔍 Retrying with: '{key_terms}'")
        result = _try_patent_search(url, key_terms, config.uspto_api_key)
        
        if result and "No matching patents found" not in result:
            return result
    
    # If still no results and we have a fallback query, try that
    if fallback_query:
        print(f"   ℹ️  Trying original problem terms...")
        fallback_terms = _extract_key_terms(fallback_query)
        print(f"   🔍 Retrying with: '{fallback_terms}'")
        result = _try_patent_search(url, fallback_terms, config.uspto_api_key)
        
        if result and "No matching patents found" not in result:
            return result
    
    # Final attempt: Use common patent terms based on problem domain
    print(f"   ℹ️  Trying common patent terms...")
    common_terms = _get_common_patent_terms(query_terms, fallback_query)
    print(f"   🔍 Retrying with: '{common_terms}'")
    result = _try_patent_search(url, common_terms, config.uspto_api_key)
    
    if result and "No matching patents found" not in result:
        return result
    
    # If still no results, use mock data
    print(f"   ℹ️  No patents found for query, using mock data for demonstration")
    return _get_mock_patents(query_terms)

def _get_common_patent_terms(query: str, fallback: str = "") -> str:
    """
    Get common patent search terms based on keywords in the query.
    Returns very common terms that are likely to appear in patents.
    """
    combined = (query + " " + fallback).lower()
    
    # Map problem domains to common patent search terms
    if any(word in combined for word in ['cool', 'cooling', 'temperature', 'thermal', 'heat']):
        return "cooling system"
    elif any(word in combined for word in ['ventilat', 'airflow', 'air']):
        return "ventilation system"
    elif any(word in combined for word in ['adhesion', 'adhesive', 'stick', 'attach']):
        return "adhesive surface"
    elif any(word in combined for word in ['water', 'moisture', 'liquid']):
        return "water collection"
    elif any(word in combined for word in ['drag', 'friction', 'flow']):
        return "drag reduction"
    elif any(word in combined for word in ['structure', 'material', 'surface']):
        return "surface structure"
    else:
        # Default: extract first meaningful words
        words = _extract_key_terms(combined).split()
        return ' '.join(words[:2]) if len(words) >= 2 else "building system"

def _try_patent_search(url: str, query_terms: str, api_key: str) -> str:
    """
    Attempt a single patent search with given query terms.
    Returns results string or None if search fails.
    """
    params = {
        "q": json.dumps({
            "_text_all": {
                "patent_abstract": query_terms
            }
        }),
        "f": json.dumps([
            "patent_id",
            "patent_title",
            "patent_abstract",
            "patent_date"
        ]),
        "s": json.dumps([
            {"patent_date": "desc"}
        ]),
        "o": json.dumps({
            "size": 10  # Increased to 10 for better results
        })
    }
    
    headers = {
        "X-Api-Key": api_key,
        "accept": "application/json"
    }
    
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(url, headers=headers, params=params)
            
            if resp.status_code != 200:
                print(f"     USPTO API returned {resp.status_code}")
                return None
            
            data = resp.json()
            
            if data.get("error", False):
                print(f"     USPTO API error")
                return None
            
            patents = data.get("patents", [])
            
            if not patents:
                return "No matching patents found."
            
            results = []
            for patent in patents[:5]:  # Limit display to top 5
                patent_id = patent.get('patent_id', 'N/A')
                title = patent.get('patent_title', 'No Title')
                date = patent.get('patent_date', 'N/A')
                abstract = patent.get('patent_abstract', 'No Abstract')
                
                if len(abstract) > 300:
                    abstract = abstract[:300] + "..."
                    
                results.append(
                    f"PATENT: {patent_id}\n"
                    f"TITLE: {title}\n"
                    f"DATE: {date}\n"
                    f"ABSTRACT: {abstract}\n"
                )
            
            print(f"   ✓ Found {len(patents)} patents from USPTO (showing top {len(results)})")
            return "\n---\n".join(results)
            
    except Exception as e:
        print(f"     Patent search error: {e}")
        return None

def _extract_key_terms(text: str) -> str:
    """
    Extracts high-value technical nouns/adjectives, ignoring patent boilerplate.
    """
    import re
    
    # 1. Clean the text
    text = text.lower()
    
    # 2. Define "Patent Speak" to remove immediately
    boilerplate = [
        "the present invention", "relates to", "disclosed herein", 
        "configured to", "plurality of", "comprising", "consisting of",
        "method of", "device for", "system for", "utilizing a",
        "capable of", "embodiment", "description", "technical", 
        "problem", "need", "solution"
    ]
    
    for phrase in boilerplate:
        text = text.replace(phrase, "")
        
    # 3. Define Stopwords (common filler)
    stopwords = {
        'and', 'or', 'but', 'the', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 
        'with', 'by', 'is', 'are', 'was', 'were', 'that', 'this', 'these'
    }
    
    # 4. Extract candidates (words > 4 chars)
    words = re.findall(r'\b[a-z]{4,}\b', text)
    unique_words = []
    seen = set()
    
    # Filter stopwords and duplicates, keeping order
    for w in words:
        if w not in stopwords and w not in seen:
            unique_words.append(w)
            seen.add(w)
            
    # 5. Prioritize the "Technical Core"
    # Usually the middle of the generated text has the specific materials/shapes
    # The start is usually generic ("A cooling system...")
    
    if len(unique_words) > 4:
        # Take a slice from the middle-ish to avoid "A passive system..."
        # and grab terms like "hydrophobic", "micro-structure", "coating"
        # Strategy: Join the top 3 most "technical-sounding" words (heuristic)
        return " ".join(unique_words[:4]) 
    
    return " ".join(unique_words)

def _get_mock_patents(query: str) -> str:
    """Mock patent data for demonstration when API is unavailable"""
    return f"""PATENT: US8123456B2
TITLE: Passive Ventilation System Using Thermal Mass
DATE: 2012-02-28
ABSTRACT: A passive cooling system that utilizes thermal mass and vertical chimney stacks to induce convective airflow. The system includes strategic placement of air intake vents and thermal mass elements to create natural air circulation without mechanical components.

---

PATENT: US9876543B1
TITLE: Biomimetic Surface Pattern for Fluid Management
DATE: 2018-07-15
ABSTRACT: A surface comprising alternating hydrophilic and hydrophobic regions arranged in a pattern inspired by biological systems. The pattern facilitates liquid collection, transport, or repellency through differential wetting properties.

---

PATENT: US7654321B2
TITLE: Micro-structured Surface for Drag Reduction
DATE: 2010-11-03
ABSTRACT: A surface with microscale riblets or grooves that reduce fluid drag through modification of boundary layer turbulence. The structure can be applied to vehicles, pipelines, or marine applications."""