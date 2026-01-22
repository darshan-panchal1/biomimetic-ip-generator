from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
import json
from agents.bio_abstraction import BioAbstractionAgent
from agents.mechanism_engineer import MechanismEngineerAgent
from agents.ip_scout import IPScoutAgent
from services.biology_service import search_biological_strategy
from services.patent_service import search_patents

class WorkflowState(TypedDict):
    problem: str
    bio_query: dict
    biological_strategy: dict
    technical_description: str
    patent_results: str
    ip_analysis: dict
    final_output: dict

def create_biomimetic_workflow():
    """Creates the LangGraph workflow for the Biomimetic IP Generator."""
    
    # Initialize agents
    bio_agent = BioAbstractionAgent()
    mech_agent = MechanismEngineerAgent()
    ip_agent = IPScoutAgent()
    
    def bio_abstraction_node(state: WorkflowState) -> WorkflowState:
        """Node 1: Translate problem to biological query"""
        print("🧬 Bio-Abstraction Agent: Analyzing problem...")
        bio_query = bio_agent.process(state["problem"])
        state["bio_query"] = bio_query
        print(f"   → Identified function: {bio_query.get('function')}")
        print(f"   → Environment: {bio_query.get('environment')}")
        return state
    
    def biology_search_node(state: WorkflowState) -> WorkflowState:
        """Node 2: Search biological database"""
        print("🔍 Searching biological database (Wikidata)...")
        bio_query = state["bio_query"]
        
        # FIX: Extract the list of synonyms
        search_terms = bio_query.get("search_terms", [])
        
        # Call biology service with the list
        biological_strategy = search_biological_strategy(
            function=bio_query.get("function", ""),
            environment=bio_query.get("environment", ""),
            keywords=search_terms  # <--- NEW ARGUMENT
        )
        
        state["biological_strategy"] = biological_strategy
        print(f"   → Found: {biological_strategy.get('organism')}")
        return state
    
    def mechanism_engineer_node(state: WorkflowState) -> WorkflowState:
        """Node 3: Translate biology to engineering"""
        print("⚙️  Mechanism Engineer: Translating to engineering specs...")
        technical_description = mech_agent.process(state["biological_strategy"])
        state["technical_description"] = technical_description
        print(f"   → Technical solution generated")
        return state
    
    def patent_search_node(state: WorkflowState) -> WorkflowState:
        """Node 4: Search patent database"""
        print("📄 Searching patent database (USPTO)...")
        
        # 1. Retrieve the Scientific Terms found by the Bio-Agent
        # (These are high-value terms like 'superhydrophobicity' or 'gecko adhesion')
        bio_terms = state["bio_query"].get("search_terms", [])
        
        # 2. Retrieve the core Object/System from the Problem 
        # (e.g., "coating", "robot", "structure")
        problem = state["problem"]
        
        # Simple extraction: take the last meaningful noun from the Bio-Agent's function if possible
        # or just use the bio terms directly.
        
        if bio_terms:
            # Strategy: Combine the most scientific term (usually index 1) with the function (index 0)
            # Example: "superhydrophobicity self-cleaning"
            # We skip index 0 if it's too generic, but usually top 2 terms work best
            search_query = " ".join(bio_terms[:2])
        else:
            # Fallback to the old logic if bio_terms are missing
            from services.patent_service import _extract_key_terms
            search_query = _extract_key_terms(state["technical_description"])
            
        print(f"   🔍 Optimized Query: '{search_query}'")
        
        # 3. Call patent service
        patent_results = search_patents(search_query, fallback_query=problem)
        state["patent_results"] = patent_results
        
        # Debug count
        hit_count = patent_results.count("PATENT:") if patent_results else 0
        print(f"   → Found {hit_count} prior art documents")
        
        return state
    
    def ip_scout_node(state: WorkflowState) -> WorkflowState:
        """Node 5: Analyze patent landscape"""
        print("🔐 IP Scout: Analyzing patent risks...")
        ip_analysis = ip_agent.process(
            state["technical_description"],
            state["patent_results"]
        )
        state["ip_analysis"] = ip_analysis
        print(f"   → Risk Level: {ip_analysis.get('risk_level')}")
        return state
    
    def finalize_node(state: WorkflowState) -> WorkflowState:
        """Node 6: Create final output"""
        print(" Generating final report...")
        state["final_output"] = {
            "problem": state["problem"],
            "biological_inspiration": {
                "organism": state["biological_strategy"].get("organism"),
                "mechanism": state["biological_strategy"].get("description")
            },
            "proposed_design": state["technical_description"],
            "ip_clearance": state["ip_analysis"],
            "recommendation": _generate_recommendation(state)
        }
        return state
    
    def _generate_recommendation(state: WorkflowState) -> str:
        """Generate final recommendation"""
        risk = state["ip_analysis"].get("risk_level", "Unknown")
        modifications = state["ip_analysis"].get("suggested_modifications", [])
        
        if risk == "Low":
            return " Proceed with design. Low patent risk identified."
        elif risk == "Medium":
            mods = modifications[:2] if len(modifications) >= 2 else modifications
            return f"  Consider modifications: {', '.join(mods)}"
        else:
            return f"🛑 High patent risk. Recommended changes: {', '.join(modifications[:3])}"
    
    # Build the graph
    workflow = StateGraph(WorkflowState)
    
    # Add nodes
    workflow.add_node("bio_abstraction", bio_abstraction_node)
    workflow.add_node("biology_search", biology_search_node)
    workflow.add_node("mechanism_engineer", mechanism_engineer_node)
    workflow.add_node("patent_search", patent_search_node)
    workflow.add_node("ip_scout", ip_scout_node)
    workflow.add_node("finalize", finalize_node)
    
    # Add edges
    workflow.set_entry_point("bio_abstraction")
    workflow.add_edge("bio_abstraction", "biology_search")
    workflow.add_edge("biology_search", "mechanism_engineer")
    workflow.add_edge("mechanism_engineer", "patent_search")
    workflow.add_edge("patent_search", "ip_scout")
    workflow.add_edge("ip_scout", "finalize")
    workflow.add_edge("finalize", END)
    
    return workflow.compile()