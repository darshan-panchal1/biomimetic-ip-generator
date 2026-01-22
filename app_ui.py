import streamlit as st
import requests
import json

# Configuration
API_URL = "http://localhost:8000/api/generate"

st.set_page_config(page_title="Biomimetic IP Generator", page_icon="🦎", layout="wide")

st.title("Biomimetic IP Generator")
st.markdown("### Generate patent-safe engineering solutions inspired by nature")

# Input Section
with st.sidebar:
    st.header("Configuration")
    problem_input = st.text_area("Describe your engineering problem:", 
                                 height=150,
                                 placeholder="e.g., I need a way to passively cool a building in a desert environment...")
    
    generate_btn = st.button("Generate Solution", type="primary")
    
    st.info(" **Tip:** Be specific about the environment (e.g., 'desert', 'underwater', 'high friction').")

# Results Section
if generate_btn and problem_input:
    with st.spinner(" Consulting the Bio-Abstraction Agent..."):
        try:
            # Call the FastAPI backend
            payload = {"problem": problem_input}
            response = requests.post(API_URL, json=payload)
            
            if response.status_code == 200:
                data = response.json()
                
                # 1. Biological Inspiration
                st.subheader("1. Biological Inspiration")
                bio_col1, bio_col2 = st.columns([1, 3])
                with bio_col1:
                    st.metric("Organism", data["biological_inspiration"]["organism"])
                with bio_col2:
                    st.info(f"**Mechanism:** {data['biological_inspiration']['mechanism']}")
                
                st.markdown("---")
                
                # 2. Engineering Solution
                st.subheader("2. Proposed Engineering Design")
                st.success(data["proposed_design"])
                
                st.markdown("---")
                
                # 3. IP Analysis
                st.subheader("3. ⚖️ IP Clearance & Risk")
                
                risk_level = data["ip_clearance"]["risk_level"]
                risk_color = "red" if risk_level == "High" else "orange" if risk_level == "Medium" else "green"
                
                st.markdown(f"**Risk Level:** :{risk_color}[{risk_level}]")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("** Patents of Concern:**")
                    if data["ip_clearance"]["patents_of_concern"]:
                        for p in data["ip_clearance"]["patents_of_concern"]:
                            st.warning(p)
                    else:
                        st.write("No immediate conflicts found.")
                        
                with col_b:
                    st.markdown("** Suggested Modifications:**")
                    for mod in data["ip_clearance"].get("suggested_modifications", []):
                        st.markdown(f"- {mod}")
                
                # Final Recommendation
                st.markdown("###  Recommendation")
                st.write(data["recommendation"])

            else:
                st.error(f"Error: {response.status_code} - {response.text}")
                
        except Exception as e:
            st.error(f"Connection Error: Is the backend running? ({e})")

elif not problem_input:
    st.write(" Enter a problem in the sidebar to get started.")