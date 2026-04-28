from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field


class AgentConfig(BaseModel):
    id: str
    name: str
    department: str
    role: str
    goal: str = ""
    backstory: str = ""
    competencies: list[str] = Field(default_factory=list)
    avatar: str = ""
    endpoint: str = "https://api.openai.com/v1"
    api_key: str = ""
    model: str = "gpt-4o-mini"
    temperature: float = 0.4
    max_tokens: int = 900
    status: Literal["online", "offline", "misconfigured"] = "online"


class PublicAgentConfig(BaseModel):
    id: str
    name: str
    department: str
    role: str
    goal: str = ""
    backstory: str = ""
    competencies: list[str] = Field(default_factory=list)
    avatar: str = ""
    endpoint: str
    model: str
    temperature: float
    max_tokens: int
    status: Literal["online", "offline", "misconfigured"]


class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    channel_id: str
    sender_type: Literal["user", "agent", "system"]
    content: str
    sender_name: str = "Founder"
    agent_id: str | None = None
    role: str | None = None
    status: Literal["sent", "working", "error", "misconfigured"] = "sent"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class MessageCreate(BaseModel):
    content: str = Field(min_length=1)


class Project(BaseModel):
    id: str
    name: str
    description: str
    status: str = "Active"
    progress: int = 35


class Channel(BaseModel):
    id: str
    project_id: str = "office"
    name: str
    description: str = ""


class ChannelCreate(BaseModel):
    name: str = Field(min_length=1)
    description: str = ""


class MemoryItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    channel_id: str
    title: str
    summary: str
    source_message_ids: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DiscussionResult(BaseModel):
    messages: list[ChatMessage]
    model_usage: dict[str, str]


def public_agent(agent: AgentConfig) -> PublicAgentConfig:
    status = agent.status if agent.api_key else "misconfigured"
    return PublicAgentConfig(**agent.model_dump(exclude={"api_key", "status"}), status=status)


class TaskItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    agent_id: str | None = None
    status: Literal["To Do", "In Progress", "Done"] = "To Do"
    progress: int = 0


class TaskCreate(BaseModel):
    title: str = Field(min_length=1)
    agent_id: str | None = None
