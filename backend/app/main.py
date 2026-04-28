from __future__ import annotations

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.models import AgentConfig, Channel, ChannelCreate, ChatMessage, MessageCreate, TaskCreate, TaskItem, public_agent
from app.services.orchestrator import OfficeOrchestrator
from app.store import store

app = FastAPI(title="Virtual AI Office", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/projects")
def list_projects():
    return store.projects


@app.get("/api/channels")
def list_channels():
    return store.channels


@app.post("/api/channels")
def create_channel(channel: ChannelCreate):
    channel_id = channel.name.lower().strip().replace(" ", "-").replace("#", "")
    created = Channel(id=channel_id, name=channel_id, description=channel.description)
    if not any(existing.id == created.id for existing in store.channels):
        store.channels.append(created)
        store.messages.setdefault(created.id, [])
    return created


@app.get("/api/agents")
def list_agents():
    return [public_agent(agent) for agent in store.agents]


@app.post("/api/agents")
def create_agent(agent: AgentConfig):
    store.agents.append(agent)
    return public_agent(agent)


@app.put("/api/agents/{agent_id}")
def update_agent(agent_id: str, agent: AgentConfig):
    for index, existing in enumerate(store.agents):
        if existing.id == agent_id:
            if not agent.api_key:
                agent.api_key = existing.api_key
            store.agents[index] = agent
            return public_agent(agent)
    store.agents.append(agent)
    return public_agent(agent)


@app.delete("/api/agents/{agent_id}")
def delete_agent(agent_id: str):
    store.agents = [agent for agent in store.agents if agent.id != agent_id]
    return {"deleted": agent_id}


@app.get("/api/channels/{channel_id}/messages")
def list_messages(channel_id: str):
    return store.messages.get(channel_id, [])


@app.post("/api/channels/{channel_id}/messages")
async def post_message(channel_id: str, body: MessageCreate):
    user_message = ChatMessage(channel_id=channel_id, sender_type="user", content=body.content)
    store.add_message(user_message)

    orchestrator = OfficeOrchestrator(store.agents, max_rounds=1)
    result = await orchestrator.discuss_ai(channel_id, body.content, store.messages.get(channel_id, []))
    for message in result.messages:
        store.add_message(message)
    memory = store.summarize_memory(channel_id)
    return {"user_message": user_message, "agent_messages": result.messages, "memory": memory}


@app.get("/api/tasks")
def list_tasks():
    return store.tasks


@app.post("/api/tasks")
def create_task(task: TaskCreate):
    created = TaskItem(title=task.title, agent_id=task.agent_id)
    store.tasks.append(created)
    return created


@app.put("/api/tasks/{task_id}")
def update_task(task_id: str, task: TaskItem):
    for index, existing in enumerate(store.tasks):
        if existing.id == task_id:
            store.tasks[index] = task
            return task
    store.tasks.append(task)
    return task


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: str):
    store.tasks = [task for task in store.tasks if task.id != task_id]
    return {"deleted": task_id}


@app.post("/api/channels/{channel_id}/continue")
async def continue_discussion(channel_id: str):
    history = store.messages.get(channel_id, [])
    turn_index = store.turns.get(channel_id, 0)
    orchestrator = OfficeOrchestrator(store.agents, max_rounds=1)
    message = await orchestrator.continue_discussion(channel_id, history, turn_index)
    store.turns[channel_id] = turn_index + 1
    store.add_message(message)
    store.summarize_memory(channel_id)
    return message


@app.get("/api/memory")
def list_memory():
    return store.memories


@app.delete("/api/memory/{memory_id}")
def delete_memory(memory_id: str):
    store.memories = [memory for memory in store.memories if memory.id != memory_id]
    return {"deleted": memory_id}


@app.websocket("/ws/channels/{channel_id}")
async def channel_socket(websocket: WebSocket, channel_id: str):
    await websocket.accept()
    try:
        while True:
            payload = await websocket.receive_json()
            body = MessageCreate(content=payload.get("content", ""))
            response = await post_message(channel_id, body)
            await websocket.send_json({
                "type": "discussion",
                "user_message": response["user_message"].model_dump(mode="json"),
                "agent_messages": [message.model_dump(mode="json") for message in response["agent_messages"]],
            })
    except WebSocketDisconnect:
        return



