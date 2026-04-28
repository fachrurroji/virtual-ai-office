import type { Agent, Channel, ChatMessage, MemoryItem, TaskItem } from "./types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { headers: { "Content-Type": "application/json" }, ...init });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export type AgentUpdate = Agent & { api_key?: string };

export const api = {
  agents: () => request<Agent[]>("/api/agents"),
  channels: () => request<Channel[]>("/api/channels"),
  createChannel: (name: string) => request<Channel>("/api/channels", { method: "POST", body: JSON.stringify({ name }) }),
  messages: (channelId: string) => request<ChatMessage[]>(`/api/channels/${channelId}/messages`),
  memory: () => request<MemoryItem[]>("/api/memory"),
  deleteMemory: (id: string) => request<{ deleted: string }>(`/api/memory/${id}`, { method: "DELETE" }),
  tasks: () => request<TaskItem[]>("/api/tasks"),
  createTask: (title: string, agent_id?: string) => request<TaskItem>("/api/tasks", { method: "POST", body: JSON.stringify({ title, agent_id }) }),
  updateTask: (task: TaskItem) => request<TaskItem>(`/api/tasks/${task.id}`, { method: "PUT", body: JSON.stringify(task) }),
  deleteTask: (id: string) => request<{ deleted: string }>(`/api/tasks/${id}`, { method: "DELETE" }),
  createAgent: (agent: AgentUpdate) => request<Agent>("/api/agents", { method: "POST", body: JSON.stringify(agent) }),
  updateAgent: (agent: AgentUpdate) => request<Agent>(`/api/agents/${agent.id}`, { method: "PUT", body: JSON.stringify(agent) }),
  deleteAgent: (id: string) => request<{ deleted: string }>(`/api/agents/${id}`, { method: "DELETE" }),
  sendMessage: (channelId: string, content: string) => request<{ user_message: ChatMessage; agent_messages: ChatMessage[] }>(`/api/channels/${channelId}/messages`, { method: "POST", body: JSON.stringify({ content }) }),
  continueDiscussion: (channelId: string) => request<ChatMessage>(`/api/channels/${channelId}/continue`, { method: "POST", body: JSON.stringify({}) }),
};
