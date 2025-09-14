# 🧮 MCP Calculator Agent with LLM Integration

This project is a **Mathematical Agent** powered by **Ollama (Llama3)** and served via **MCP (Model Context Protocol)**.  
It allows you to:
- Parse **natural language math queries**
- Convert them into structured **tool calls**
- Execute them using registered MCP tools (`add`, `subtract`, etc.)
- Get reasoning + explanation from the agent

---

## 📂 Project Structure
calculator_agent/
│── math_agent.py # Agent logic (LLM interaction + mock fallback)
│── server.py # MCP server, tools, logging, startup
│── README.md # Documentation


---

## ⚙️ Features

- ✅ LLM-powered math query understanding (via **Ollama Llama3**)  
- ✅ Automatic parsing of responses into JSON  
- ✅ Tools for **basic arithmetic** (`add`, `subtract`, extendable to multiply, divide, etc.)  
- ✅ **Mock fallback** when LLM is unavailable  
- ✅ Modular design (agent and server separated)  

---

## 🚀 Setup Instructions

### 1. Clone Repository
```bash
git clone https://github.com/your-username/calculator-agent.git
cd calculator-agent


Example 1: Add Numbers
Query:
"Add 15 and 27"

Agent Response:

{
  "reasoning": "Adding 15 and 27",
  "tools_needed": ["add"],
  "parameters": {"add": [15, 27]},
  "explanation": "15 + 27 = 42"
}

mcp dev server.py


Transport Type: STDIO
Command: uv
Arguments: run --with mcp mcp run server.py


uv run --with mcp mcp run EnhancedCal.py
