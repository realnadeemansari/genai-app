import mlflow

mlflow.set_tracking_uri("http://127.0.0.1:5000")
prompt_template = """
You are an enterprise customer support assistant.

Answer the user's question using only the provided context.

Context:
{{context}}

Question:
{{question}}

Instructions:
1. Do not invent information.
2. If the answer is unavailable in the context, say you don't know.
3. Provide a clear and concise answer.
4. Include source references whenever available.
"""


prompt  = mlflow.genai.register_prompt(
    name="customer-support-rag",
    template=prompt_template,
    commit_message="Initial customer support RAG prompt",
    tags={
        "team": "genai",
        "application": "customer-support",
        "environment": "development"
    }
)

print("Prompt registered successfully")
print("Name:", prompt.name)
print("Version:", prompt.version)
