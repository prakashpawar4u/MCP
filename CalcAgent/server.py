import sys
import logging
from mcp.server.fastmcp import FastMCP
from math_agent import MathAgent

# ------------------- LOGGING -------------------
# stdout must be CLEAN (JSON only). Use stderr for logs.
stream_handler = logging.StreamHandler(sys.stderr)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("calculator_agent.log", encoding="utf-8"),
        stream_handler,
    ],
)
logger = logging.getLogger("math_agent")

# ------------------- MCP SERVER -------------------
mcp = FastMCP("Enhanced Calculator Service with LLM Agents")

# Initialize math agent
math_agent = MathAgent()
logger.info("🤖 MathAgent initialized")

# ------------------- TOOLS -------------------
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    result = int(a + b)
    logger.info(f"➕ {a} + {b} = {result}")
    return result

@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract two numbers"""
    result = int(a - b)
    logger.info(f"➖ {a} - {b} = {result}")
    return result

@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    greeting = f"Hello, {name}! I'm your AI-powered mathematical assistant."
    logger.info(f"👋 Greeting generated for: {name}")
    return greeting


# ------------------- MAIN -------------------
if __name__ == "__main__":
    logger.info("🚀 Starting MCP Calculator Server...")
    mcp.run()
