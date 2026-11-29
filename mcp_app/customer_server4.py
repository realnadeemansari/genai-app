
from mcp.server import MCPServer

mcp = MCPServer("Customer Server")

CUSTOMERS = {
    "12345": {
        "name": "John",
        "email": "john@example.com",
        "status": "active",
    }
}

@mcp.tool()
async def get_customer(customer_id: str) -> dict:
    customer = CUSTOMERS.get(customer_id)
    if customer is None:
        return {"error": "Customer not found"}
    return {
        "customer_id": customer_id,
        **customer,
    }

@mcp.tool()
async def update_customer(
    customer_id: str,
    email: str,
) -> dict:
    customer = CUSTOMERS.get(customer_id)
    if customer is None:
        return {"error": "Customer not found"}
    customer["email"] = email
    return {
        "success": True,
        "customer_id": customer_id,
    }

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8002)
