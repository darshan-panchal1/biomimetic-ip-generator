# Biomimetic IP Generator

A sophisticated multi-agent system that generates engineering solutions inspired by nature, 
with integrated patent clearance checking.

##  Architecture

### Sequential Generative Chain
1. **Bio-Abstraction Agent** → Translates problems to biological queries (Groq/Llama)
2. **Biology Search Service** → Queries Wikidata for organisms/strategies
3. **Mechanism Engineer Agent** → Translates biology to engineering specs (Groq/Llama)
4. **Patent Search Service** → Searches USPTO for prior art
5. **IP Scout Agent** → Analyzes patent landscape and risks (Groq/Llama)
6. **Finalize** → Generates complete recommendation

### Technology Stack
- **LLM**: Groq (Llama 3.1 70B) - Direct API integration
- **Orchestration**: LangGraph - State machine workflow
- **API**: FastAPI - Production REST API
- **MCP Servers**: FastMCP - Optional standalone services
- **Data Sources**: 
  - Wikidata SPARQL (biology) - Free, no auth required
  - USPTO PatentsView API (patents) - Free with API key registration

##  Installation

```bash
# Clone repository
git clone <repo-url>
cd biomimetic_ip_generator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your API keys:
#   - GROQ_API_KEY: Get from https://console.groq.com/keys
#   - USPTO_API_KEY: Request from https://patentsview.org/apis/keyrequest
```

##  API Keys Required

### 1. Groq API Key (Required)
- Sign up at [Groq Console](https://console.groq.com/)
- Navigate to API Keys section
- Create a new API key
- Add to `.env`: `GROQ_API_KEY=your_key_here`

### 2. USPTO PatentsView API Key (Required for real patent data)
- Request from [PatentsView Service Desk](https://patentsview.org/apis/keyrequest)
- Usually approved within 1-2 business days
- Add to `.env`: `USPTO_API_KEY=your_key_here`
- **Note**: Without this key, the system uses mock patent data for demonstration

##  Running the System

### Start the FastAPI Server
```bash
python main.py
```

The server will start on `http://localhost:8000`

### API Documentation
Visit `http://localhost:8000/docs` for interactive Swagger documentation

### Example Request

```bash
curl -X POST "http://localhost:8000/api/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "problem": "I need a way to passively cool a building in a desert environment"
  }'
```

### Example Response

```json
{
  "problem": "I need a way to passively cool a building in a desert environment",
  "biological_inspiration": {
    "organism": "Termite (Macrotermes michaelseni)",
    "mechanism": "Uses buoyancy-driven ventilation through vertical chimney stacks and thermal mass to maintain constant internal temperature in hot environments"
  },
  "proposed_design": "A passive ventilation system utilizing thermal mass and vertical chimney stacks to induce convective airflow. The system incorporates strategic placement of air intake vents at ground level and exhaust vents at elevated positions to create natural pressure differentials...",
  "ip_clearance": {
    "risk_level": "Medium",
    "patents_of_concern": [
      "US8123456B2: Direct overlap with thermal mass ventilation"
    ],
    "overlapping_concepts": [
      "passive cooling",
      "thermal mass",
      "convective flow"
    ],
    "suggested_modifications": [
      "Add wind-catchers for enhanced air intake",
      "Integrate phase-change materials for thermal storage"
    ]
  },
  "recommendation": " Consider modifications: Add wind-catchers for enhanced air intake, Integrate phase-change materials for thermal storage"
}
```

##  Project Structure

```
biomimetic_ip_generator/
├── main.py                      # FastAPI application entry point
├── config.py                    # Configuration management
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── README.md                    # Documentation
│
├── agents/                      # Groq-powered AI agents
│   ├── bio_abstraction.py      # Agent A: Problem → Biology query
│   ├── mechanism_engineer.py   # Agent B: Biology → Engineering
│   └── ip_scout.py             # Agent C: Patent risk analysis
│
├── services/                    # External API integrations
│   ├── biology_service.py      # Wikidata SPARQL queries
│   └── patent_service.py       # USPTO PatentsView API
│
├── graph/                       # LangGraph workflow
│   └── workflow.py             # State machine orchestration
│
├── mcp_servers/                 # Optional MCP servers
│   ├── biology_server.py       # FastMCP biology server
│   └── uspto_server.py         # FastMCP patent server
│
└── utils/                       # Shared utilities
    └── prompts.py              # Agent prompt templates
```

## 🔧 Key Features

 **Direct Groq Integration** - Uses `groq` library with Llama 3.1 70B  
 **LangGraph Workflow** - State-driven sequential execution  
 **Service Layer Architecture** - Synchronous services for workflow nodes  
 **Sync HTTP Calls** - Uses `httpx.Client` for compatibility with LangGraph  
 **Fallback Mechanisms** - Curated examples when APIs fail  
 **JSON Structured Outputs** - Type-safe responses with Pydantic  
 **FastAPI Production Server** - Auto-generated docs, validation  
 **Optional MCP Servers** - Can run as standalone services with async wrappers  

##  Running MCP Servers Independently (Optional)

The MCP servers can run as standalone services:

### Biology MCP Server
```bash
python mcp_servers/biology_server.py
```

### USPTO MCP Server
```bash
python mcp_servers/uspto_server.py
```

These are optional - the main application uses the service layer directly.

##  Environment Variables

**Required:**
- `GROQ_API_KEY` - Your Groq API key (get from https://console.groq.com/keys)
- `USPTO_API_KEY` - Your USPTO PatentsView API key (request from https://patentsview.org/apis/keyrequest)

**Optional:**
- `BIO_ABSTRACTION_MODEL` - Default: llama-3.1-70b-versatile
- `MECHANISM_ENGINEER_MODEL` - Default: llama-3.1-70b-versatile
- `IP_SCOUT_MODEL` - Default: llama-3.1-70b-versatile

**Note:** Without `USPTO_API_KEY`, the system will use curated mock patent data for demonstration purposes.

## 🐛 Troubleshooting

**Error: "GROQ_API_KEY not found"**
- Ensure `.env` file exists with `GROQ_API_KEY=your_key`
- Get your key from https://console.groq.com/keys

**Error: "USPTO_API_KEY not configured"**
- Request an API key from https://patentsview.org/apis/keyrequest
- Add to `.env`: `USPTO_API_KEY=your_key_here`
- Without this key, the system uses mock patent data

**Error: USPTO API returns 401/403**
- Verify your API key is correct in `.env`
- Check if your API key is active (may take 1-2 days after request)
- Ensure `X-Api-Key` header is being sent correctly

**Error: Connection timeout**
- Wikidata/USPTO APIs may be slow - system uses fallback data automatically
- Check your internet connection
- Try again in a few minutes

**Architecture Note: Sync vs Async**
- Service functions (`services/`) are synchronous for LangGraph compatibility
- MCP servers (`mcp_servers/`) wrap services with async for external use
- FastAPI runs async but calls synchronous LangGraph nodes

**MCP servers not needed for main app**
- The main application works without running MCP servers separately
- MCP servers are optional for external integrations

## 📊 System Flow Diagram

```
User Problem
    ↓
[Bio-Abstraction Agent] ← Groq
    ↓
[Biology Search] ← Wikidata API
    ↓
[Mechanism Engineer Agent] ← Groq
    ↓
[Patent Search] ← USPTO API
    ↓
[IP Scout Agent] ← Groq
    ↓
Final Report (JSON)
```

##  Future Enhancements

- [ ] Streaming responses for real-time updates
- [ ] Vector embeddings for semantic patent search
- [ ] Multi-jurisdiction patent support (EPO, JPO)
- [ ] Web interface for non-technical users
- [ ] Integration with CAD/3D modeling tools
- [ ] Automated patent filing draft generation

##  License

MIT License

##  USPTO API Reference

This system uses the **USPTO PatentsView Search API** for patent searches:

- **Endpoint**: `https://search.patentsview.org/api/v1/patent/`
- **Authentication**: API key in header (`X-Api-Key: YOUR_KEY`)
- **Search Method**: Text search in patent abstracts using `_text_all` operator
- **Response Format**: JSON with `patents` array containing patent details
- **Valid Fields**: `patent_id`, `patent_title`, `patent_abstract`, `patent_date`

Example query structure:
```json
{
  "q": {"_text_all": {"patent_abstract": "thermal mass ventilation"}},
  "f": ["patent_id", "patent_title", "patent_abstract", "patent_date"],
  "s": [{"patent_date": "desc"}],
  "o": {"size": 5}
}
```

## 🙏 Acknowledgments

- Wikidata for open biological data
- USPTO PatentsView for public patent database access
- Groq for fast LLM inference
- LangGraph team for workflow orchestration

---

**Built with ❤️ for innovators who respect both nature and intellectual property**