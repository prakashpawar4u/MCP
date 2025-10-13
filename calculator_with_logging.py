from mcp.server.fastmcp import FastMCP
import math
import json
import re
import logging
from typing import Dict, List, Any, Optional
import asyncio
from datetime import datetime

# Configure logging

# Custom StreamHandler with UTF-8 encoding for Windows console
import sys

stream_handler = logging.StreamHandler(sys.stdout)
try:
    stream_handler.setStream(
        open(sys.stdout.fileno(), mode="w", encoding="utf-8", buffering=1)
    )
except Exception:
    # Fallback if sys.stdout.fileno() is not available
    pass

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("calculator_agent.log", encoding="utf-8"),
        stream_handler,
    ],
)
logger = logging.getLogger(__name__)

# Try to import Ollama for Llama3, fallback to mock if not available
try:
    import ollama

    OLLAMA_AVAILABLE = True
    logger.info("✅ Ollama successfully imported - LLM features available")
except ImportError:
    OLLAMA_AVAILABLE = False
    logger.warning("⚠️ Ollama not available. LLM features will be mocked.")

mcp = FastMCP("Enhanced Calculator Service with LLM Agents")

# LLM Configuration
LLM_MODEL = "llama3"  # or "llama3.1" for newer version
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
        1. Receives natural language query
        2. Sends to Llama3 LLM for analysis
        3. LLM returns structured JSON with reasoning and tool recommendations
        4. Returns parsed response for tool execution
        """
        logger.info(f"🔍 Processing query: '{query}'")

        if not OLLAMA_AVAILABLE:
            logger.info("🔄 Using mock LLM response (Ollama not available)")
            return self._mock_llm_response(query)

        try:
            logger.info(f"📤 Sending query to Llama3 model: {LLM_MODEL}")

            # Prepare the prompt
            prompt = f"{SYSTEM_PROMPT}\n\nUser Query: {query}"
            logger.debug(f"📝 System prompt: {SYSTEM_PROMPT[:100]}...")
            logger.debug(f"📝 User query: {query}")

            # Call Llama3 - THIS IS WHERE LLM MAGIC HAPPENS! 🪄
            response = ollama.chat(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": query},
                ],
            )

            # Parse the response
            content = response["message"]["content"]
            logger.info(f"📥 Received LLM response: {content[:200]}...")

            parsed_response = self._parse_llm_response(content, query)
            logger.info(f"✅ Successfully parsed LLM response: {parsed_response}")

            return parsed_response

        except Exception as e:
            logger.error(f"❌ LLM processing failed: {str(e)}")
            return {
                "error": f"LLM processing failed: {str(e)}",
                "fallback": True,
                "query": query,
            }

    def _mock_llm_response(self, query: str) -> Dict[str, Any]:
        """
        🔄 MOCK LLM RESPONSE (when Ollama not available):
        Uses pattern matching to simulate LLM behavior
        """
        logger.info("🎭 Using mock LLM response with pattern matching")

        # Simple pattern matching for common math queries
        query_lower = query.lower()
        logger.debug(f"🔍 Analyzing query patterns: '{query_lower}'")

        if "add" in query_lower or "+" in query:
            numbers = re.findall(r"\d+", query)
            logger.debug(f"🔢 Found numbers for addition: {numbers}")
            if len(numbers) >= 2:
                response = {
                    "reasoning": f"User wants to add numbers: {numbers[0]} and {numbers[1]}",
                    "tools_needed": ["add"],
                    "parameters": {"add": [int(numbers[0]), int(numbers[1])]},
                    "explanation": f"Adding {numbers[0]} + {numbers[1]}",
                }
                logger.info(f"✅ Mock response for addition: {response}")
                return response

        elif "multiply" in query_lower or "times" in query_lower or "*" in query:
            numbers = re.findall(r"\d+", query)
            logger.debug(f"🔢 Found numbers for multiplication: {numbers}")
            if len(numbers) >= 2:
                response = {
                    "reasoning": f"User wants to multiply numbers: {numbers[0]} and {numbers[1]}",
                    "tools_needed": ["multiply"],
                    "parameters": {"multiply": [int(numbers[0]), int(numbers[1])]},
                    "explanation": f"Multiplying {numbers[0]} × {numbers[1]}",
                }
                logger.info(f"✅ Mock response for multiplication: {response}")
                return response

        logger.warning("❓ Could not parse query with pattern matching")
        return {
            "reasoning": "Could not parse the query automatically",
            "tools_needed": [],
            "parameters": {},
            "explanation": "Please rephrase your mathematical query",
            "fallback": True,
        }

    def _parse_llm_response(self, content: str, original_query: str) -> Dict[str, Any]:
        """
        🔄 LLM RESPONSE PARSING:
        Extracts structured JSON from LLM's natural language response
        """
        logger.info("🔍 Parsing LLM response for JSON structure")

        try:
            # Try to extract JSON from the response
            json_match = re.search(r"\{.*\}", content, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                logger.debug(f"📋 Extracted JSON: {json_str}")
                parsed = json.loads(json_str)
                logger.info(f"✅ Successfully parsed JSON: {parsed}")
                return parsed
            else:
                logger.warning("⚠️ No JSON found in LLM response, using mock")
                return self._mock_llm_response(original_query)
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON parsing failed: {e}, using mock response")
            return self._mock_llm_response(original_query)


# Initialize the math agent
math_agent = MathAgent()

# DEFINE TOOLS


# Basic arithmetic tools (existing)
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    result = int(a + b)
    logger.info(f"➕ Addition: {a} + {b} = {result}")
    return result


@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract two numbers"""
    result = int(a - b)
    logger.info(f"➖ Subtraction: {a} - {b} = {result}")
    return result


@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers"""
    result = int(a * b)
    logger.info(f"✖️ Multiplication: {a} × {b} = {result}")
    return result


@mcp.tool()
def divide(a: int, b: int) -> float:
    """Divide two numbers"""
    result = float(a / b)
    logger.info(f"➗ Division: {a} ÷ {b} = {result}")
    return result


@mcp.tool()
def power(a: int, b: int) -> int:
    """Power of two numbers"""
    result = int(a**b)
    logger.info(f"🔢 Power: {a}^{b} = {result}")
    return result


@mcp.tool()
def sqrt(a: int) -> float:
    """Square root of a number"""
    result = float(a**0.5)
    logger.info(f"√ Square root: √{a} = {result}")
    return result


@mcp.tool()
def cbrt(a: int) -> float:
    """Cube root of a number"""
    result = float(a ** (1 / 3))
    logger.info(f"∛ Cube root: ∛{a} = {result}")
    return result


@mcp.tool()
def factorial(a: int) -> int:
    """Factorial of a number"""
    result = int(math.factorial(a))
    logger.info(f"! Factorial: {a}! = {result}")
    return result


@mcp.tool()
def log(a: int) -> float:
    """Natural logarithm of a number"""
    result = float(math.log(a))
    logger.info(f"ln Natural log: ln({a}) = {result}")
    return result


@mcp.tool()
def remainder(a: int, b: int) -> int:
    """Remainder of two numbers division"""
    result = int(a % b)
    logger.info(f"% Remainder: {a} % {b} = {result}")
    return result


@mcp.tool()
def sin(a: int) -> float:
    """Sine of a number (in radians)"""
    result = float(math.sin(a))
    logger.info(f"sin Sine: sin({a}) = {result}")
    return result


@mcp.tool()
def cos(a: int) -> float:
    """Cosine of a number (in radians)"""
    result = float(math.cos(a))
    logger.info(f"cos Cosine: cos({a}) = {result}")
    return result


@mcp.tool()
def tan(a: int) -> float:
    """Tangent of a number (in radians)"""
    result = float(math.tan(a))
    logger.info(f"tan Tangent: tan({a}) = {result}")
    return result


# NEW AGENT-BASED TOOLS


@mcp.tool()
async def solve_math_problem(problem: str) -> Dict[str, Any]:
    """
    🚀 MAIN AI AGENT TOOL - This is where the LLM magic happens!

    FLOW:
    1. User asks natural language question: "What is 15 plus 27?"
    2. LLM analyzes the question and decides which tools to use
    3. LLM returns structured plan: {"tools_needed": ["add"], "parameters": {"add": [15, 27]}}
    4. We execute the recommended tools
    5. Return comprehensive result with reasoning
    """
    logger.info(f"🤖 AI Agent solving problem: '{problem}'")

    try:
        # STEP 1: Send to LLM for analysis
        logger.info("📤 Step 1: Sending problem to LLM for analysis...")
        agent_response = await math_agent.process_query(problem)

        if agent_response.get("error"):
            logger.error(f"❌ Agent processing failed: {agent_response.get('error')}")
            return agent_response

        logger.info(f"📥 Step 2: LLM analysis complete: {agent_response}")

        # STEP 2: Execute the tools suggested by the LLM
        results = {}
        if agent_response.get("tools_needed"):
            logger.info(
                f"🔧 Step 3: Executing {len(agent_response['tools_needed'])} recommended tools..."
            )

            for tool_name in agent_response["tools_needed"]:
                if tool_name in agent_response.get("parameters", {}):
                    params = agent_response["parameters"][tool_name]
                    logger.info(
                        f"🔨 Executing tool '{tool_name}' with parameters: {params}"
                    )

                    # Call the appropriate tool based on LLM's recommendation
                    if tool_name == "add" and len(params) == 2:
                        results[tool_name] = add(params[0], params[1])
                    elif tool_name == "subtract" and len(params) == 2:
                        results[tool_name] = subtract(params[0], params[1])
                    elif tool_name == "multiply" and len(params) == 2:
                        results[tool_name] = multiply(params[0], params[1])
                    elif tool_name == "divide" and len(params) == 2:
                        results[tool_name] = divide(params[0], params[1])
                    elif tool_name == "power" and len(params) == 2:
                        results[tool_name] = power(params[0], params[1])
                    elif tool_name == "sqrt" and len(params) == 1:
                        results[tool_name] = sqrt(params[0])
                    elif tool_name == "cbrt" and len(params) == 1:
                        results[tool_name] = cbrt(params[0])
                    elif tool_name == "factorial" and len(params) == 1:
                        results[tool_name] = factorial(params[0])
                    elif tool_name == "log" and len(params) == 1:
                        results[tool_name] = log(params[0])
                    elif tool_name == "remainder" and len(params) == 2:
                        results[tool_name] = remainder(params[0], params[1])
                    elif tool_name == "sin" and len(params) == 1:
                        results[tool_name] = sin(params[0])
                    elif tool_name == "cos" and len(params) == 1:
                        results[tool_name] = cos(params[0])
                    elif tool_name == "tan" and len(params) == 1:
                        results[tool_name] = tan(params[0])
                    else:
                        logger.warning(f"⚠️ Unknown tool: {tool_name}")

        # STEP 3: Compile comprehensive result
        final_result = {
            "problem": problem,
            "agent_reasoning": agent_response.get("reasoning", ""),
            "tools_used": list(results.keys()),
            "results": results,
            "explanation": agent_response.get("explanation", ""),
            "success": True,
        }

        logger.info(f"✅ Step 4: Problem solved successfully: {final_result}")
        return final_result

    except Exception as e:
        logger.error(f"❌ Failed to solve problem: {str(e)}")
        return {
            "problem": problem,
            "error": f"Failed to solve problem: {str(e)}",
            "success": False,
        }


@mcp.tool()
def calculate_expression(expression: str) -> Dict[str, Any]:
    """Calculate a mathematical expression safely"""
    logger.info(f"🧮 Calculating expression: '{expression}'")

    try:
        # Clean the expression (remove spaces, validate characters)
        clean_expr = re.sub(r"[^0-9+\-*/().\s]", "", expression)
        logger.debug(f"🧹 Cleaned expression: '{clean_expr}'")

        # Basic validation
        if not clean_expr:
            logger.error("❌ Invalid expression - empty after cleaning")
            return {"error": "Invalid expression", "result": None}

        # Evaluate the expression safely
        result = eval(clean_expr)
        logger.info(f"✅ Expression result: {result}")

        return {"expression": expression, "result": result, "success": True}

    except Exception as e:
        logger.error(f"❌ Expression calculation error: {str(e)}")
        return {
            "expression": expression,
            "error": f"Calculation error: {str(e)}",
            "success": False,
        }


@mcp.tool()
def get_math_help() -> Dict[str, Any]:
    """Get help about available mathematical operations"""
    logger.info("📚 Providing math help information")

    help_info = {
        "available_operations": {
            "basic_arithmetic": ["add", "subtract", "multiply", "divide", "remainder"],
            "advanced_math": ["power", "sqrt", "cbrt", "factorial", "log"],
            "trigonometry": ["sin", "cos", "tan"],
            "ai_agent": ["solve_math_problem", "calculate_expression"],
        },
        "examples": {
            "natural_language": "What is 15 plus 27?",
            "expression": "2 * (3 + 4) - 1",
            "ai_solve": "Calculate the area of a circle with radius 5",
        },
        "llm_status": (
            "Available" if OLLAMA_AVAILABLE else "Mock mode (Ollama not installed)"
        ),
    }

    logger.info(f"📋 Help info provided: {help_info}")
    return help_info


# DEFINE RESOURCES


@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    greeting = f"Hello, {name}! I'm your AI-powered mathematical assistant."
    logger.info(f"👋 Greeting generated for: {name}")
    return greeting


@mcp.resource("agent://status")
def get_agent_status() -> Dict[str, Any]:
    """Get the current status of the math agent"""
    status = {
        "agent_active": True,
        "llm_available": OLLAMA_AVAILABLE,
        "llm_model": LLM_MODEL if OLLAMA_AVAILABLE else "Mock",
        "tools_count": 15,
        "conversation_history_length": len(math_agent.conversation_history),
        "timestamp": datetime.now().isoformat(),
    }

    logger.info(f"📊 Agent status requested: {status}")
    return status


# Execute and return the stdio output
if __name__ == "__main__":
    logger.info("🚀 Starting Enhanced Calculator Service with LLM Agents")
    logger.info(f"🔧 LLM Available: {OLLAMA_AVAILABLE}")
    logger.info(f"🤖 Model: {LLM_MODEL if OLLAMA_AVAILABLE else 'Mock'}")
    mcp.run(transport="stdio")
