## MCP (Model Context Protocol) — Lesson 1: Fundamentals

MCP is an open protocol that allows AI applications to connect to external tools, data sources, and services through a standardized interface.

Think of it this way: you've already built a custom tool registry for your AI agent. MCP provides a common protocol so an AI application can discover and use tools exposed by different MCP servers without needing a separate integration design for every service.

### 1. MCP architecture

Your AI application

LLM · Agent · LangGraph

MCP Client

Maintains a connection to an MCP server

MCP Server

Exposes tools, resources, and prompts

Tools

Execute actions

Resources

Expose data

Prompts

Reusable templates

For example, your LangGraph agent could connect to an MCP server that exposes company documentation search. The agent can discover the available tool, call it with validated arguments, and use the returned results in its answer.

### 2. The three core MCP capabilities

| Capability | Purpose                           | Example in your project             |
| ---------- | --------------------------------- | ----------------------------------- |
| Tools      | Perform an operation              | Search the RAG knowledge base       |
| Resources  | Provide information to read       | Read a policy document              |
| Prompts    | Provide reusable prompt templates | A standard document-analysis prompt |

The key distinction is that tools perform operations, resources expose context, and prompts provide reusable instructions. An MCP server can expose one or more of these capabilities.

### 3. MCP roles

- Host: The AI application that coordinates the experience, such as your LangGraph application.
- Client: The component inside the host that communicates with an MCP server.
- Server: The component that exposes tools, resources, or prompts.

One host can connect to multiple MCP servers, and each server can expose multiple capabilities.

### 4. How an MCP tool call works

Suppose your agent needs to search company policies.

1. Your application connects to the MCP server.
2. The client discovers available tools and their input schemas.
3. Your agent decides to call `search_policies`.
4. The MCP client sends the tool name and arguments to the server.
5. The server executes the search and returns the result.
6. Your agent uses that result to formulate its answer.

MCP standardizes communication, but it does not automatically decide which tool the LLM should call. Your agent or application still handles that decision.

### 5. MCP vs. your custom tool registry

| Your custom registry                                    | MCP                                                            |
| ------------------------------------------------------- | -------------------------------------------------------------- |
| Stores Python functions and schemas in your application | Exposes capabilities through a standardized protocol           |
| Usually calls functions directly                        | Communicates with a server through an MCP client               |
| Often tied to one application's code                    | Can support different compatible clients and servers           |
| You implement integration and transport yourself        | The protocol defines common discovery and interaction patterns |

MCP does not replace LangGraph, your LLM client, or your RAG retriever. It can sit alongside them and provide a standardized way to access external capabilities.

### 6. Transport options

MCP commonly uses two transport approaches:

- stdio: The client launches or communicates with a local server process through standard input and output. Useful for local development and tools.
- Streamable HTTP: The client communicates with a remote server over HTTP, with streaming support where applicable. Useful for remotely hosted services.

For remote servers, authentication, authorization, network security, and tool-level permission checks remain your responsibility.
