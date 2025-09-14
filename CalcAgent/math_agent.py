import requests
import json
import logging
import re
from typing import Dict, Any

logger = logging.getLogger(__name__)

# Ollama REST API endpoint
OLLAMA_URL = "http://localhost:11434/api/generate"
LLM_MODEL = "llama3"

SYSTEM_PROMPT = """You are a mathematical assistant agent. You help users solve mathematical problems by:
1. Understanding natural language math queries
2. Breaking down complex problems into steps
3. Using appropriate mathematical tools
4. Explaining solutions clearly

Available tools: add, subtract, multiply, divide, power, sqrt, cbrt, factorial, log, remainder, sin, cos, tan

Always respond with valid JSON in this format:
{
    "reasoning": "Your step-by-step reasoning",
    "tools_needed": ["tool1", "tool2"],
    "parameters": {"tool1": [param1, param2], "tool2": [param1]},
    "explanation": "Clear explanation of the solution"
}"""

class MathAgent:
    def __init__(self):
        self.conversation_history = []
        logger.info("🤖 MathAgent initialized")

    async def process_query(self, query: str) -> Dict[str, Any]:
        """
        🔄 MAIN LLM PROCESSING FLOW:
        1. Sends query to Llama3 (Ollama)
        2. Parses JSON response
        3. Falls back to mock if needed
        """
        logger.info(f"🔍 Processing query: '{query}'")
        try:
            payload = {
                "model": LLM_MODEL,   # ✅ fixed key
                "prompt": f"{SYSTEM_PROMPT}\n\nUser Query: {query}",
                "stream": False
            }
            resp = requests.post(OLLAMA_URL, json=payload)
            resp.raise_for_status()
            content = resp.json()["response"]

            # Extract JSON
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return {"reasoning": "No JSON found", "fallback": True}
        except Exception as e:
            logger.error(f"❌ LLM processing failed: {e}")
            return {"error": str(e), "fallback": True}

    def _mock_llm_response(self, query: str) -> Dict[str, Any]:
        """
        🔄 MOCK fallback response
        """
        logger.info("🎭 Using mock LLM response")
        query_lower = query.lower()

        if "add" in query_lower or "+" in query:
            numbers = re.findall(r"\d+", query)
            if len(numbers) >= 2:
                return {
                    "reasoning": f"Adding {numbers[0]} and {numbers[1]}",
                    "tools_needed": ["add"],
                    "parameters": {"add": [int(numbers[0]), int(numbers[1])]},
                    "explanation": f"Adding {numbers[0]} + {numbers[1]}",
                }

        if "multiply" in query_lower or "*" in query:
            numbers = re.findall(r"\d+", query)
            if len(numbers) >= 2:
                return {
                    "reasoning": f"Multiplying {numbers[0]} and {numbers[1]}",
                    "tools_needed": ["multiply"],
                    "parameters": {"multiply": [int(numbers[0]), int(numbers[1])]},
                    "explanation": f"Multiplying {numbers[0]} × {numbers[1]}",
                }

        return {
            "reasoning": "Could not parse query automatically",
            "tools_needed": [],
            "parameters": {},
            "explanation": "Please rephrase your query",
            "fallback": True,
        }
