export type Agent = {
  id: string;
  name: string;
  department: string;
  role: string;
  goal: string;
  competencies: string[];
  avatar: string;
  endpoint: string;
  model: string;
  temperature: number;
  max_tokens: number;
  status: "online" | "offline" | "misconfigured";
};

export type Channel = { id: string; project_id: string; name: string; description: string };

export type ChatMessage = {
  id: string;
  channel_id: string;
  sender_type: "user" | "agent" | "system";
  content: string;
  sender_name: string;
  agent_id?: string | null;
  role?: string | null;
  status: "sent" | "working" | "error" | "misconfigured";
  created_at: string;
};

export type MemoryItem = { id: string; channel_id: string; title: string; summary: string; created_at: string };
export type TaskItem = { id: string; title: string; agent_id?: string | null; status: "To Do" | "In Progress" | "Done"; progress: number };
