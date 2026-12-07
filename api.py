from datetime import date
from fastapi import FastAPI
from pydantic import BaseModel
from langgraph.types import Command
from agent.graph import build_graph
from agent.case import init_db

app = FastAPI()

init_db()
graph = build_graph()


class ChatRequest(BaseModel):
    thread_id: str
    message: str


@app.post("/chat")
def chat(request: ChatRequest):
    config = {
        "configurable": {
            "thread_id": request.thread_id
        }
    }

    snapshot = graph.get_state(config)
    status = "completed"

    if any(task.interrupts for task in snapshot.tasks):
        answer = request.message.strip().lower()

        if answer == "yes":
            result = graph.invoke(
                Command(resume=True),
                config=config
            )

            status = "case_resolved"

        elif answer == "no":
            graph.invoke(
                Command(resume=False),
                config=config
            )

            return {
                "reply": "No support case was opened.",
                "status": "declined"
            }

        else:
            return {
                "reply": "Please answer yes or no.",
                "status": "awaiting_confirmation"
            }

    else:
        payload = {
            "messages": [("user", request.message)],
            "reported_on": date.today()
        }

        result = graph.invoke(payload, config=config)

    if result.get("__interrupt__"):
        return {
            "reply": result["__interrupt__"][0].value,
            "status": "awaiting_confirmation"
        }

    return {
        "reply": result["messages"][-1].content,
        "status": status
    }