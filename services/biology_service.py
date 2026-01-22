import httpx
import json
from typing import Dict, List

def search_biological_strategy(function: str, environment: str = "", keywords: List[str] = None) -> Dict:
    """
    Searches Wikidata for organisms using a prioritized list of search terms.
    Retries with synonyms if the primary function returns no results.
    """
    # 1. Build a search list: [Primary Function] + [Synonyms/Keywords]
    search_candidates = [function]
    if keywords:
        # Clean and add keywords (deduplicate, ignoring case)
        seen = {function.lower()}
        for k in keywords:
            if k and k.lower() not in seen:
                search_candidates.append(k)
                seen.add(k.lower())
    
    print(f"   🧬 Search candidates: {search_candidates}")

    # 2. Try each term until we get a hit
    url = "https://query.wikidata.org/sparql"
    headers = {"Accept": "application/json"}

    for term in search_candidates:
        print(f"   🔍 Querying Wikidata for: '{term}'...")
        
        # Optimized SPARQL: Searches labels AND descriptions
        sparql_query = f"""
        SELECT DISTINCT ?organism ?organismLabel ?trait ?traitLabel ?description WHERE {{
          ?organism wdt:P31 wd:Q16521.
          {{ ?organism wdt:P10077 ?trait. }} UNION {{ ?organism wdt:P366 ?trait. }}
          ?trait rdfs:label ?traitLabel.
          ?organism schema:description ?description.
          FILTER(LANG(?traitLabel) = "en").
          FILTER(LANG(?description) = "en").
          FILTER(
            CONTAINS(LCASE(?traitLabel), "{term.lower()}") || 
            CONTAINS(LCASE(?description), "{term.lower()}")
          )
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}
        LIMIT 1
        """
        
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.get(
                    url, 
                    params={"query": sparql_query, "format": "json"}, 
                    headers=headers
                )
                
                if resp.status_code == 200:
                    data = resp.json()
                    bindings = data.get("results", {}).get("bindings", [])
                    
                    if bindings:
                        binding = bindings[0]
                        result = {
                            "organism": binding.get("organismLabel", {}).get("value", "Unknown"),
                            "structure": binding.get("traitLabel", {}).get("value", term),
                            "description": binding.get("description", {}).get("value", "")
                        }
                        print(f"    Hit found for '{term}': {result['organism']}")
                        return result

        except Exception as e:
            print(f"    Wikidata error for '{term}': {e}")
            continue

    # 3. If loop finishes with no hits, return fallback
    print("    No direct hits found. Using fallback.")
    return _get_fallback_biology(function, environment)


def _get_fallback_biology(function: str, environment: str) -> Dict:
    """Curated biological examples for common functions"""
    examples = {
        "cooling": {
            "organism": "Termite (Macrotermes michaelseni)",
            "structure": "Mound ventilation system",
            "description": "Uses buoyancy-driven ventilation and thermal mass"
        },
        "adhesion": {
            "organism": "Gecko (Gekko gecko)",
            "structure": "Setae (micro-hairs)",
            "description": "Van der Waals forces created by spatulae on toe pads"
        },
        "clean": {
            "organism": "Lotus (Nelumbo nucifera)",
            "structure": "Hierarchical micro-nanostructure",
            "description": "Superhydrophobic surface with wax crystals that repel water and dirt"
        },
        "repel": {
             "organism": "Lotus (Nelumbo nucifera)",
             "structure": "Hierarchical micro-nanostructure",
             "description": "Superhydrophobic surface with wax crystals that repel water and dirt"
        },
        "drag": {
            "organism": "Shark (Isurus oxyrinchus)",
            "structure": "Dermal denticles",
            "description": "Micro-riblets that reduce turbulence and drag"
        }
    }
    
    for key, value in examples.items():
        if key in function.lower():
            return value
            
    return {
        "organism": "Various biological systems",
        "structure": f"Biological adaptation for {function}",
        "description": f"Natural solution to {function} in {environment} environment"
    }