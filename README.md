
# GenAI Learning Workspace

A practical collection of Generative AI, Retrieval-Augmented Generation (RAG), agent, LangGraph, MCP, and AWS Bedrock examples. The repository combines hands-on Jupyter notebooks with runnable Python demonstrations.

## Learning tracks

- AWS and SageMaker foundations
- OpenAI Responses API and structured outputs
- Prompt rewriting and prompt management
- Agent tool-calling and ReAct-style workflows
- Hybrid RAG: BM25, dense embeddings, FAISS, and reranking
- LangGraph workflows and human-in-the-loop interruptions
- Model Context Protocol (MCP) servers and multi-server agents
- Tool authorization, argument validation, and security auditing
- Dynamic MCP tool discovery and observability

## Project layout

```text
bedrock/
├── 001.ipynb ... 012_prompt_management.ipynb  # Topic-by-topic lessons
├── agentic_ai_app/                           # Agent and tool-calling examples
├── genai_app/                                # OpenAI structured generation examples
├── langgraph_app/                            # LangGraph application workspace
├── mcp_app/                                  # MCP clients, servers, security, and demos
│   ├── agent4.py                             # Multi-MCP enterprise support agent
│   ├── policy_server4.py                     # Policy tools
│   ├── customer_server4.py                   # Customer tools
│   ├── payment_server4.py                    # Payment and refund tools
│   ├── mcp_manager.py                        # MCP connection and tool registry
│   └── mcp_dynamic_discovery/                # Dynamic discovery experiments
├── data/knowledge_base/                      # Markdown documents for RAG
├── prompt_management/                        # MLflow prompt registration
├── rag_retriever.py                          # BM25 + dense + RRF + reranker
├── hitl_demo.py                              # LangGraph approval workflow
├── mcp_interrupt_langgraph.py                # RAG/MCP agent with refund approval
└── requirements.txt
```

## Core components

### Agentic AI

`agentic_ai_app/` demonstrates increasingly capable agents:

- Direct LLM tool calling
- Pydantic-validated tool arguments
- Stateful agent memory
- Planning and ReAct loops
- Agentic RAG patterns

### RAG

`rag_retriever.py` implements a hybrid retrieval pipeline:

1. BM25 sparse retrieval
2. Sentence-transformer dense retrieval
3. Reciprocal Rank Fusion (RRF)
4. Cross-encoder reranking

A knowledge base of machine learning, SageMaker, MLOps, Docker, Kubernetes, LLM, embedding, and RAG notes is available in `data/knowledge_base/`.

### LangGraph

The LangGraph examples show stateful graph workflows, conditional routing, resumable execution, and human approval. Sensitive actions such as refunds can pause for approval with `interrupt(...)` and resume using `Command(resume=decision)`.

### MCP

The `mcp_app/` examples expose tools through streamable HTTP MCP servers. A central `MCPManager` discovers tools, adds server names to tool names, converts schemas for the OpenAI API, and routes calls to the correct server.

Example MCP servers include:

- Policy search
- Customer lookup and updates
- Payment lookup and simulated refunds
- Refund elicitation and approval flows
- Sampling, observability, and secure tool execution

## Setup

Python 3.10 or later is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create `sbx.env` in the project root when needed:

```dotenv
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4.1-mini
AWS_PROFILE=default
AWS_REGION=us-east-1
```

Never commit API keys or credentials. The notebooks use AWS credentials and Bedrock/SageMaker models through boto3, so configure AWS CLI credentials separately when working with AWS services.

## Run examples

### Human-in-the-loop email approval

```bash
python hitl_demo.py
```

### RAG + MCP + LangGraph refund workflow

Start the MCP policy server:

```bash
cd mcp_app
python policy_server.py
```

In another terminal, run:

```bash
cd /Users/mohdnadeem/projects/genai-learn/bedrock
python mcp_interrupt_langgraph.py
```

### Multi-server MCP agent

Run each server in a separate terminal:

```bash
cd mcp_app
python policy_server4.py
python customer_server4.py
python payment_server4.py
```

Then start the agent:

```bash
cd mcp_app
python agent4.py
```

The agent discovers namespaced tools such as `policy__search_policies`, `customer__get_customer`, and `payment__issue_refund`.

### MLflow prompt registration

Start MLflow at `http://127.0.0.1:5000` if it is not already running, then register the sample prompt:

```bash
cd prompt_management
python register_prompt.py
```

## Jupyter notebooks

Open the workspace in VS Code or Jupyter and run the numbered notebooks from `001.ipynb` through `012_prompt_management.ipynb` in sequence. Earlier notebooks introduce AWS and Bedrock concepts; later notebooks build toward RAG, agents, LangGraph, MCP, and prompt management.

## Security and safety

This repository includes simulated actions and demos. Examples may demonstrate:

- Role-based tool authorization
- Pydantic argument validation
- Audit logging
- Elicitation for missing information
- Human approval before sensitive operations
- Explicit separation between simulated and real refunds

Payment and refund behavior is simulated; do not treat demo responses as real financial transactions.

## Main dependencies

- OpenAI Python SDK
- boto3 and SageMaker SDK
- LangChain / LangGraph / LangSmith
- MCP
- Pydantic
- FAISS and Qdrant
- Sentence Transformers
- rank-bm25
- MLflow
- Rich and python-dotenv
