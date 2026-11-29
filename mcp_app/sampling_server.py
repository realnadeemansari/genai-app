
from typing import Annotated
from mcp.server import MCPServer
from mcp.server.mcpserver import Resolve, Sample
from mcp.types import (
    CreateMessageResult,
    SamplingMessage,
    TextContent
)

mcp = MCPServer("Book Recommendation Server")

def generate_recommendation(genre: str) -> Sample:
    prompt = f"""
Recommend one excellent book in the genre: {genre}.

Return:
1. Book title
2. Auther
3. Short description
4. Why you recommend it

Keep the answer concise.
"""

    return Sample(
        messages=[
            SamplingMessage(
                role="user",
                content=TextContent(
                    type="text",
                    text=prompt
                )
            )
        ],
        max_tokens=200
    )

@mcp.tool()
async def recommend_book(genre: str, recommendation: Annotated[CreateMessageResult, Resolve(generate_recommendation)]) -> str:
    """Generate a book recommendation using client-side LLM sampling."""
    if recommendation.content.type != "text":
        return "The model returned a non-text response."
    return recommendation.content.text

if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001
    )
