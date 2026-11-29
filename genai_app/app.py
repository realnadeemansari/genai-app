from llm.config import LLMConfig
from llm.openai_client import OpenAIResponsesClient
from schemas.query_rewrite import QueryRewriteRequest
import os
from dotenv import load_dotenv
import asyncio

load_dotenv("../sbx.env")
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

config = LLMConfig(
    model="gpt-4o",
    temperature=0.0,
    max_output_tokens=500
)

llm = OpenAIResponsesClient(config)

async def main(llm):
    rewrite_task = llm.agenerate_structured(
        user_input="""
        User Query: "what is aws sagemaker service?"

        Conversation History:
        User: I am learning vector databases.
        Assistant: That's great! Vector databases are designed to handle high-dimensional data, 
        often used in machine learning and AI applications. 
        They allow for efficient similarity searches and can be used for tasks like recommendation systems, image retrieval, and more.

        User: what is qdrant?"
        assistant: Qdrant is an open-source vector database that is optimized for storing and searching high-dimensional vectors.
        """,
        system_prompt="""
        You are a query transformation component.
        
        Determine whether the user's query needs to be rewriting.

        If rewriting is unnecessary:
        - rewrite_needed: false
        - return original query.

        If rewriting is necessary:
        - rewrite_needed: true
        - rewritten_query: Provide a rewritten version of the query that is more clear, concise, and specific.
        - reason: Provide a brief explanation of why the rewrite was necessary.
        """,
        response_model=QueryRewriteRequest
    )
    return await asyncio.gather(rewrite_task)


if __name__ == "__main__":
    rewrite_result = asyncio.run(main(llm))
    for i in rewrite_result[0]:
        print(i)

# for event in answer:
#     if event.type == "response.output_text.delta":
#         print(event.delta, end="", flush=True)