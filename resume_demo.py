
import sys

from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import interrupt, Command


class State(TypedDict):
    task: str
    status: str


def prepare_task(state: State):
    print("Preparing task...")
    return {"status": "awaiting_approval"}


def wait_for_approval(state: State):
    decision = interrupt({
        "question": "Approve this task?",
        "task": state["task"],
    })

    if decision != "approve":
        return {"status": "rejected"}

    return {"status": "approved"}


def finish_task(state: State):
    print("Task completed.")
    return {"status": "completed"}


builder = StateGraph(State)

builder.add_node("prepare", prepare_task)
builder.add_node("approval", wait_for_approval)
builder.add_node("finish", finish_task)

builder.add_edge(START, "prepare")
builder.add_edge("prepare", "approval")
builder.add_edge("approval", "finish")
builder.add_edge("finish", END)


with SqliteSaver.from_conn_string("checkpoints.sqlite") as checkpointer:
    checkpointer.setup()
    app = builder.compile(checkpointer=checkpointer)

    config = {
        "configurable": {
            "thread_id": "task_001"
        }
    }

    if len(sys.argv) > 1 and sys.argv[1] == "resume":
        result = app.invoke(
            Command(resume="approve"),
            config=config,
        )
        print("Final state:", result)
    else:
        result = app.invoke(
            {
                "task": "Process customer refund",
                "status": "pending",
            },
            config=config,
        )

        print("Paused state:", result)
        print("Stop the process now. Resume by running:")
        print("python resume_demo.py resume")
