import asyncio
from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command

class EmailState(TypedDict):
    recipient: str
    subject: str
    body: str
    approval: str
    status: str

def prepare_email(state: EmailState):
    return {
        "subject": state["subject"],
        "body": state["body"],
        "status": "awaiting_approval"
    }

def human_review(state: EmailState):
    decision = interrupt({
        "message": "Approve or reject this email?",
        "recipient": state["recipient"],
        "subject": state["subject"],
        "body": state["body"]
    })
    if decision not in ("approve", "reject"):
        raise ValueError("Decision must approve or reject")
    return {"approval": decision}

def route_after_review(state: EmailState):
    if state["approval"] == "approve":
        return "send_email"
    return "reject_email"

def send_email(state: EmailState):
    # Replace this print with your actual email service.
    print(f"Sending email to {state['recipient']}")
    print(f"Subject: {state['subject']}")
    print(f"Body: {state['body']}")
    return {"status": "sent"}

def reject_email(state: EmailState):
    return {"status": "rejected"}


async def main():
    builder = StateGraph(EmailState)
    builder.add_node("prepare_email", prepare_email)
    builder.add_node("human_review", human_review)
    builder.add_node("send_email", send_email)
    builder.add_node("reject_email", reject_email)

    builder.add_edge(START, "prepare_email")
    builder.add_edge("prepare_email", "human_review")
    builder.add_conditional_edges(
        "human_review",
        route_after_review,
        {
            "send_email": "send_email",
            "reject_email": "reject_email"
        }
    )
    builder.add_edge("send_email", END)
    builder.add_edge("reject_email", END)

    checkpointer = InMemorySaver()
    app = builder.compile(checkpointer=checkpointer)

    config = {
        "configurable": {
            "thread_id": "email_001"
        }
    }

    initial_state = {
        "recipient": "customer@example.com",
        "subject": "Refund request update",
        "body": "Your refund request is being reviewed.",
        "approval": "",
        "status": "draft"
    }
    result = await app.ainvoke(
        initial_state,
        config=config
    )
    print("Review request:", result["__interrupt__"])
    decision = input("Enter approve or reject: ").strip().lower()
    result = await app.ainvoke(
        Command(resume=decision),
        config=config
    )
    print("Final status: ", result["status"])

if __name__ == "__main__":
    res = asyncio.run( main())