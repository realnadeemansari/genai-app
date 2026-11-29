from pydantic import BaseModel, Field

class QueryRewriteRequest(BaseModel):
    rewrite_needed: bool = Field(description="Indicates whether the query needs to be rewritten or not.")
    rewritten_query: str = Field(description="The rewritten query if rewrite_needed is True, otherwise the original query.")
    reason: str = Field(description="The reason for the rewrite or the original query if no rewrite is needed.")