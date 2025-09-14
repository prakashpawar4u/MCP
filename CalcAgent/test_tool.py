from server import add, subtract
import asyncio
from math_agent import MathAgent

# Direct tool call
print("Add(4, 5) =", add(4, 5))
print("Subtract(10, 3) =", subtract(10, 3))

# Agent call
async def run():
    agent = MathAgent()
    result = await agent.process_query("Add 4 and 5")
    print("Agent Result:", result)

asyncio.run(run())
