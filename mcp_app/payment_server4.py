
from mcp.server import MCPServer

mcp = MCPServer("Payment Server")

PAYMENTS = {
    "PAY-1001": {
        "customer_id": "12345",
        "amount": 500,
        "status": "completed",
    }
}

@mcp.tool()
async def get_payment(payment_id: str) -> dict:
    payment = PAYMENTS.get(payment_id)
    if payment is None:
        return {"error": "Payment not found"}
    return {
        "payment_id": payment_id,
        **payment,
    }

@mcp.tool()
async def issue_refund(
    payment_id: str,
    amount: float,
) -> dict:
    payment = PAYMENTS.get(payment_id)
    if payment is None:
        return {"error": "Payment not found"}
    if amount <= 0 or amount > payment["amount"]:
        return {"error": "Invalid refund amount"}
    return {
        "success": True,
        "status": "simulated",
        "payment_id": payment_id,
        "refund_amount": amount,
    }

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8003)
