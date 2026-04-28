import { Bell, Bot, Brain, Briefcase, ChartNoAxesCombined, CheckSquare, Database, FolderKanban, Hash, LayoutDashboard, MessageSquare, Plus, Search, Send, Settings, Sparkles, Trash2, Users } from "lucide-react";
import { FormEvent, useEffect, useMemo, useRef, useState } from "react";
import { api, type AgentUpdate } from "./api";
import type { Agent, Channel, ChatMessage, MemoryItem, TaskItem } from "./types";

const fallbackAgents: Agent[] = [
  { id: "ceo", name: "CEO Agent", department: "Executive", role: "CEO", goal: "Menjaga arah strategi", competencies: ["Strategy", "Decision"], avatar: "https://i.pravatar.cc/120?img=12", endpoint: "https://api.openai.com/v1", model: "gpt-4o-mini", temperature: 0.4, max_tokens: 900, status: "misconfigured" },
  { id: "finance", name: "Finance Agent", department: "Finance", role: "FIN", goal: "Budget dan biaya", competencies: ["Budget", "Forecast"], avatar: "https://i.pravatar.cc/120?img=32", endpoint: "https://api.openai.com/v1", model: "gpt-4o-mini", temperature: 0.3, max_tokens: 900, status: "misconfigured" },
  { id: "marketing", name: "Marketing Agent", department: "Marketing", role: "MKT", goal: "Growth dan positioning", competencies: ["Campaign", "Brand"], avatar: "https://i.pravatar.cc/120?img=47", endpoint: "https://api.openai.com/v1", model: "gpt-4o-mini", temperature: 0.6, max_tokens: 900, status: "misconfigured" },
  { id: "admin", name: "Admin Agent", department: "Operations", role: "ADM", goal: "Operasional dan notulen", competencies: ["Ops", "Tasks"], avatar: "https://i.pravatar.cc/120?img=5", endpoint: "https://api.openai.com/v1", model: "gpt-4o-mini", temperature: 0.3, max_tokens: 900, status: "misconfigured" },
];
const fallbackChannels: Channel[] = [{ id: "general", project_id: "office", name: "general", description: "General discussion" }];

export function App() {
  const [agents, setAgents] = useState<Agent[]>(fallbackAgents);
  const [channels, setChannels] = useState<Channel[]>(fallbackChannels);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [memories, setMemories] = useState<MemoryItem[]>([]);
  const [tasks, setTasks] = useState<TaskItem[]>([]);
  const [activeChannel, setActiveChannel] = useState("general");
  const [activeAgentId, setActiveAgentId] = useState("ceo");
  const [draft, setDraft] = useState("");
  const [isRunning, setIsRunning] = useState(false);
  const [autoDiscuss, setAutoDiscuss] = useState(false);
  const [activePage, setActivePage] = useState("Chat");
  const [showRightPanel, setShowRightPanel] = useState(false);
  const [notice, setNotice] = useState("");

  async function refresh() {
    const [agentData, channelData, taskData, memoryData] = await Promise.all([api.agents(), api.channels(), api.tasks(), api.memory()]);
    setAgents(agentData.length ? agentData : fallbackAgents);
    setChannels(channelData.length ? channelData : fallbackChannels);
    setTasks(taskData);
    setMemories(memoryData);
  }

  useEffect(() => { refresh().catch(() => setNotice("Backend belum siap atau koneksi API gagal.")); }, []);
  useEffect(() => { api.messages(activeChannel).then(setMessages).catch(() => setMessages([])); }, [activeChannel]);
  useEffect(() => {
    if (!autoDiscuss || isRunning) return;
    const timer = window.setTimeout(() => { void continueDiscussion(); }, 2200);
    return () => window.clearTimeout(timer);
  }, [autoDiscuss, isRunning, messages.length, activeChannel]);

  const activeAgent = agents.find((agent) => agent.id === activeAgentId) ?? agents[0];
  const projectProgress = tasks.length ? Math.round(tasks.reduce((sum, task) => sum + task.progress, 0) / tasks.length) : 0;

  async function submit(event: FormEvent) {
    event.preventDefault();
    const content = draft.trim();
    if (!content || isRunning) return;
    setDraft("");
    setIsRunning(true);
    const optimistic: ChatMessage = { id: crypto.randomUUID(), channel_id: activeChannel, sender_type: "user", sender_name: "Founder", content, status: "sent", created_at: new Date().toISOString() };
    setMessages((current) => [...current, optimistic]);
    try {
      const result = await api.sendMessage(activeChannel, content);
      setMessages((current) => [...current.filter((message) => message.id !== optimistic.id), result.user_message]);
      await appendSequentially(result.agent_messages);
      api.memory().then(setMemories).catch(() => undefined);
    } catch (error) {
      setNotice(`Chat gagal: ${String(error).slice(0, 180)}`);
      setMessages((current) => [...current, { id: crypto.randomUUID(), channel_id: activeChannel, sender_type: "system", sender_name: "System", content: "Backend atau endpoint agent gagal merespons. Cek Settings dan terminal server.", status: "error", created_at: new Date().toISOString() }]);
    } finally { setIsRunning(false); }
  }

  async function appendSequentially(agentMessages: ChatMessage[]) {
    for (const message of agentMessages) {
      await new Promise((resolve) => window.setTimeout(resolve, 700));
      setMessages((current) => [...current, message]);
      if (message.agent_id) setActiveAgentId(message.agent_id);
    }
  }

  async function continueDiscussion() {
    setIsRunning(true);
    try {
      const message = await api.continueDiscussion(activeChannel);
      setMessages((current) => [...current, message]);
      if (message.agent_id) setActiveAgentId(message.agent_id);
      api.memory().then(setMemories).catch(() => undefined);
    } catch (error) {
      setAutoDiscuss(false);
      setNotice(`Auto discuss berhenti: ${String(error).slice(0, 180)}`);
    } finally {
      setIsRunning(false);
    }
  }

  async function createChannel() {
    const name = prompt("Nama channel baru?");
    if (!name) return;
    const channel = await api.createChannel(name);
    setChannels((current) => current.some((item) => item.id === channel.id) ? current : [...current, channel]);
    setActiveChannel(channel.id);
    setActivePage("Chat");
  }

  async function saveAgent(agent: AgentUpdate) {
    const saved = agent.id ? await api.updateAgent(agent) : await api.createAgent(agent);
    setAgents((current) => current.some((item) => item.id === saved.id) ? current.map((item) => item.id === saved.id ? saved : item) : [...current, saved]);
    setNotice(`${saved.name} disimpan. API key tetap server-side.`);
  }

  async function deleteAgent(id: string) {
    await api.deleteAgent(id);
    setAgents((current) => current.filter((agent) => agent.id !== id));
  }

  async function createTask(title: string, agentId?: string) {
    const task = await api.createTask(title, agentId);
    setTasks((current) => [...current, task]);
  }

  async function updateTask(task: TaskItem) {
    const updated = await api.updateTask(task);
    setTasks((current) => current.map((item) => item.id === updated.id ? updated : item));
  }

  async function deleteTask(id: string) {
    await api.deleteTask(id);
    setTasks((current) => current.filter((task) => task.id !== id));
  }

  async function deleteMemory(id: string) {
    await api.deleteMemory(id);
    setMemories((current) => current.filter((memory) => memory.id !== id));
  }

  return <div className={`shell ${showRightPanel ? "" : "right-hidden"}`}>
    <aside className="main-sidebar"><div className="brand"><div className="brand-mark">A</div><div><strong>AI Company</strong><span>Virtual AI Agency</span></div></div><nav>{[LayoutDashboard, FolderKanban, Users, CheckSquare, MessageSquare, ChartNoAxesCombined, Brain, Database, Settings].map((Icon, index) => { const label = ["Dashboard", "Projects", "Agents", "Tasks", "Chat", "Reports", "Memory", "Knowledge Base", "Settings"][index]; return <button key={label} className={activePage === label ? "active" : ""} onClick={() => setActivePage(label)}><Icon size={18} />{label}</button>; })}</nav><div className="status-card"><span>Company Status</span><strong>{agents.filter((agent) => agent.status === "online").length}/{agents.length} Agents Online</strong><div className="sparkline" /></div><div className="founder"><img src="https://i.pravatar.cc/100?img=68" /><div><strong>Founder</strong><span>● Online</span></div></div></aside>
    <aside className="channel-sidebar"><header><strong>Channels</strong><button onClick={createChannel}><Plus size={18} /></button></header><section><p>AI OFFICE MVP</p>{channels.map((channel) => <button key={channel.id} className={activeChannel === channel.id ? "selected" : ""} onClick={() => { setActiveChannel(channel.id); setActivePage("Chat"); }}><Hash size={16} />{channel.name}</button>)}</section><section className="dm"><p>Direct Messages</p>{agents.map((agent) => <button key={agent.id} className={`dm-row ${activeAgentId === agent.id ? "selected" : ""}`} onClick={() => { setActiveAgentId(agent.id); setActivePage("Agents"); }}><img src={agent.avatar} /><span>{agent.name}</span><i className={agent.status} /></button>)}</section></aside>
    <main className="workspace"><header className="topbar"><div><h1>{activePage === "Chat" ? <><Hash size={24} /> {activeChannel}</> : activePage}</h1><span>{notice || "Virtual office workspace connected to backend APIs"}</span></div><div className="top-actions"><button className="panel-toggle" onClick={() => setShowRightPanel(!showRightPanel)}>{showRightPanel ? "Hide Panel" : "Show Panel"}</button><Search /><Bell /><div className="profile"><img src="https://i.pravatar.cc/100?img=68" />Founder</div></div></header>{activePage === "Chat" ? <ChatPanel messages={messages} agents={agents} draft={draft} setDraft={setDraft} submit={submit} isRunning={isRunning} autoDiscuss={autoDiscuss} setAutoDiscuss={setAutoDiscuss} continueDiscussion={continueDiscussion} /> : <DataPanel page={activePage} agents={agents} memories={memories} tasks={tasks} projectProgress={projectProgress} saveAgent={saveAgent} deleteAgent={deleteAgent} createTask={createTask} updateTask={updateTask} deleteTask={deleteTask} deleteMemory={deleteMemory} notice={notice} />}</main>
    {showRightPanel && <aside className="right-panel"><AgentCard agent={activeAgent} isRunning={isRunning} /><TasksCard tasks={tasks} agents={agents} updateTask={updateTask} createTask={createTask} /><ProjectCard progress={projectProgress} tasks={tasks} /></aside>}
  </div>;
}

function ChatPanel({ messages, agents, draft, setDraft, submit, isRunning, autoDiscuss, setAutoDiscuss, continueDiscussion }: { messages: ChatMessage[]; agents: Agent[]; draft: string; setDraft: (value: string) => void; submit: (event: FormEvent) => void; isRunning: boolean; autoDiscuss: boolean; setAutoDiscuss: (value: boolean) => void; continueDiscussion: () => Promise<void> }) {
  const bottomRef = useRef<HTMLDivElement | null>(null);
  useEffect(() => { if (typeof bottomRef.current?.scrollIntoView === "function") bottomRef.current.scrollIntoView({ behavior: "smooth" }); }, [messages.length]);
  return <section className="chat-panel"><div className="message-list"><div className="date-pill">Today</div>{messages.length ? messages.map((message) => <MessageBubble key={message.id} message={message} agent={agents.find((agent) => agent.id === message.agent_id)} />) : <div className="empty"><MessageSquare />Belum ada chat. Tulis arahan pertama untuk tim AI.</div>}<div ref={bottomRef} /></div><div className="mention-bar">Mention: {agents.map((agent) => <button key={agent.id} type="button" onClick={() => setDraft(`${draft} @${agent.id} `.trimStart())}>@{agent.id}</button>)}</div><div className="chat-controls"><button className={autoDiscuss ? "save-button" : "link-button"} onClick={() => setAutoDiscuss(!autoDiscuss)}>{autoDiscuss ? "Stop Auto Discuss" : "Start Auto Discuss"}</button><button className="link-button" disabled={isRunning} onClick={() => void continueDiscussion()}>Context Reply</button></div><form className="composer" onSubmit={submit}><button type="button"><Plus /></button><input value={draft} onChange={(event) => setDraft(event.target.value)} placeholder="Tulis pesan, contoh: @finance cek budget MVP" /><button className="send" type="submit"><Send /></button></form>{isRunning && <div className="typing">CEO Agent is coordinating...</div>}</section>;
}

function MessageBubble({ message, agent }: { message: ChatMessage; agent?: Agent }) {
  const isUser = message.sender_type === "user";
  return <article className={`message ${isUser ? "user" : ""}`}><img src={isUser ? "https://i.pravatar.cc/100?img=68" : agent?.avatar || "https://i.pravatar.cc/100?img=1"} /><div><div className="message-meta"><strong>{message.sender_name}</strong>{message.role && <span>{message.role}</span>}<time>{new Date(message.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</time></div><p className={message.status === "misconfigured" || message.status === "error" ? "warning" : ""}>{message.content}</p></div></article>;
}

function DataPanel(props: { page: string; agents: Agent[]; memories: MemoryItem[]; tasks: TaskItem[]; projectProgress: number; saveAgent: (agent: AgentUpdate) => Promise<void>; deleteAgent: (id: string) => Promise<void>; createTask: (title: string, agentId?: string) => Promise<void>; updateTask: (task: TaskItem) => Promise<void>; deleteTask: (id: string) => Promise<void>; deleteMemory: (id: string) => Promise<void>; notice: string }) {
  if (props.page === "Agents" || props.page === "Settings") return <AgentSettings {...props} />;
  if (props.page === "Tasks") return <TaskBoard {...props} />;
  if (props.page === "Memory" || props.page === "Knowledge Base") return <MemoryPanel memories={props.memories} deleteMemory={props.deleteMemory} />;
  if (props.page === "Dashboard" || props.page === "Projects" || props.page === "Reports") return <Dashboard agents={props.agents} tasks={props.tasks} memories={props.memories} progress={props.projectProgress} />;
  return <div className="empty"><Sparkles />Halaman {props.page} siap.</div>;
}

function Dashboard({ agents, tasks, memories, progress }: { agents: Agent[]; tasks: TaskItem[]; memories: MemoryItem[]; progress: number }) {
  return <div className="data-grid"><div className="metric-card"><strong>{agents.length}</strong><span>Total Agents</span></div><div className="metric-card"><strong>{tasks.length}</strong><span>Tasks</span></div><div className="metric-card"><strong>{memories.length}</strong><span>Memories</span></div><div className="metric-card"><strong>{progress}%</strong><span>Project Progress</span></div></div>;
}

function MemoryPanel({ memories, deleteMemory }: { memories: MemoryItem[]; deleteMemory: (id: string) => Promise<void> }) {
  return <div className="data-grid">{memories.length ? memories.map((memory) => <div className="memory-card" key={memory.id}><strong>{memory.title}</strong><p>{memory.summary}</p><button className="danger-button" onClick={() => void deleteMemory(memory.id)}><Trash2 size={15} /> Delete</button></div>) : <div className="empty"><Brain />Memory akan muncul setelah diskusi berjalan.</div>}</div>;
}

function TaskBoard({ tasks, agents, createTask, updateTask, deleteTask }: { tasks: TaskItem[]; agents: Agent[]; createTask: (title: string, agentId?: string) => Promise<void>; updateTask: (task: TaskItem) => Promise<void>; deleteTask: (id: string) => Promise<void> }) {
  function addTask() { const title = prompt("Nama task?"); if (title) void createTask(title, agents[0]?.id); }
  return <div className="task-board"><button className="save-button" onClick={addTask}>+ Add Task</button>{tasks.map((task) => <div className="task-row" key={task.id}><input value={task.title} onChange={(event) => void updateTask({ ...task, title: event.target.value })} /><select value={task.agent_id ?? ""} onChange={(event) => void updateTask({ ...task, agent_id: event.target.value })}>{agents.map((agent) => <option key={agent.id} value={agent.id}>{agent.name}</option>)}</select><select value={task.status} onChange={(event) => void updateTask({ ...task, status: event.target.value as TaskItem["status"], progress: event.target.value === "Done" ? 100 : task.progress })}><option>To Do</option><option>In Progress</option><option>Done</option></select><input type="range" min="0" max="100" value={task.progress} onChange={(event) => void updateTask({ ...task, progress: Number(event.target.value) })} /><button onClick={() => void deleteTask(task.id)}><Trash2 size={16} /></button></div>)}</div>;
}

function AgentSettings({ agents, saveAgent, deleteAgent, notice }: { agents: Agent[]; saveAgent: (agent: AgentUpdate) => Promise<void>; deleteAgent: (id: string) => Promise<void>; notice: string }) {
  const blank: AgentUpdate = { id: "", name: "", department: "Custom", role: "AI", goal: "", competencies: [], avatar: "https://i.pravatar.cc/120", endpoint: "https://api.openai.com/v1", model: "gpt-4o-mini", temperature: 0.4, max_tokens: 900, status: "misconfigured", api_key: "" };
  const [drafts, setDrafts] = useState<Record<string, AgentUpdate>>({});
  useEffect(() => { setDrafts(Object.fromEntries(agents.map((agent) => [agent.id, { ...agent, api_key: drafts[agent.id]?.api_key ?? "" }]))); }, [agents]);
  function update(id: string, field: keyof AgentUpdate, value: string) { setDrafts((current) => ({ ...current, [id]: { ...current[id], [field]: field === "temperature" || field === "max_tokens" ? Number(value) : value } })); }
  function addAgent() { const name = prompt("Nama agent baru?"); if (!name) return; const id = name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); void saveAgent({ ...blank, id, name, role: id.slice(0, 3).toUpperCase(), avatar: `https://i.pravatar.cc/120?u=${id}` }); }
  return <div className="settings-list"><div className="settings-help"><strong>Agent Settings</strong><span>Edit endpoint, model, API key, role, dan hapus/tambah agent.</span>{notice && <em>{notice}</em>}<button className="save-button" onClick={addAgent}>+ Add Agent</button></div>{agents.map((agent) => { const draft = drafts[agent.id] ?? { ...agent, api_key: "" }; return <form className="agent-form" key={agent.id} onSubmit={(event) => { event.preventDefault(); void saveAgent(draft); }}><div className="agent-form-head"><img src={agent.avatar} /><div><strong>{agent.name}</strong><span>{agent.department} · {agent.status}</span></div></div><label>Name<input value={draft.name} onChange={(event) => update(agent.id, "name", event.target.value)} /></label><label>Role<input value={draft.role} onChange={(event) => update(agent.id, "role", event.target.value)} /></label><label>Endpoint<input value={draft.endpoint} onChange={(event) => update(agent.id, "endpoint", event.target.value)} /></label><label>Model<input value={draft.model} onChange={(event) => update(agent.id, "model", event.target.value)} /></label><label>API Key<input type="password" value={draft.api_key ?? ""} onChange={(event) => update(agent.id, "api_key", event.target.value)} placeholder="kosongkan untuk mempertahankan key lama" /></label><div className="form-row"><label>Temperature<input type="number" step="0.1" min="0" max="2" value={draft.temperature} onChange={(event) => update(agent.id, "temperature", event.target.value)} /></label><label>Max Tokens<input type="number" min="100" max="4000" value={draft.max_tokens} onChange={(event) => update(agent.id, "max_tokens", event.target.value)} /></label></div><div className="form-actions"><button className="save-button" type="submit">Save</button><button className="danger-button" type="button" onClick={() => void deleteAgent(agent.id)}>Delete</button></div></form>; })}</div>;
}

function AgentCard({ agent, isRunning }: { agent?: Agent; isRunning: boolean }) {
  if (!agent) return null;
  return <div className="side-card"><div className="card-title"><strong>Active Agent</strong><span>{agent.status === "online" ? "● Online" : "● Needs Key"}</span></div><div className="agent-focus"><img src={agent.avatar} /><div><h3>{agent.name}</h3><b>{agent.role}</b><p>{agent.department}</p></div></div><h4>Current Activity</h4><div className="activity"><Bot />{isRunning ? "Sedang berdiskusi" : agent.goal || "Menunggu arahan founder"}</div><h4>Model</h4><div className="activity">{agent.model}</div><h4>Endpoint</h4><div className="activity small-text">{agent.endpoint}</div></div>;
}

function TasksCard({ tasks, agents, updateTask, createTask }: { tasks: TaskItem[]; agents: Agent[]; updateTask: (task: TaskItem) => Promise<void>; createTask: (title: string, agentId?: string) => Promise<void> }) {
  return <div className="side-card"><div className="card-title"><strong>Related Tasks</strong><button className="link-button" onClick={() => { const title = prompt("Task baru?"); if (title) void createTask(title, agents[0]?.id); }}>+ Add</button></div>{tasks.slice(0, 5).map((task) => <div className="task" key={task.id}><CheckSquare size={16} /><div><strong>{task.title}</strong><button onClick={() => void updateTask({ ...task, status: task.status === "Done" ? "To Do" : "Done", progress: task.status === "Done" ? 0 : 100 })}>{task.status}</button><progress value={task.progress} max="100" /></div></div>)}</div>;
}

function ProjectCard({ progress, tasks }: { progress: number; tasks: TaskItem[] }) {
  const done = tasks.filter((task) => task.status === "Done").length;
  return <div className="side-card"><strong>Project Info</strong><dl><dt>Project</dt><dd>Virtual AI Office</dd><dt>Status</dt><dd><span className="pill">Active</span></dd><dt>Progress</dt><dd><progress value={progress} max="100" /> {progress}%</dd><dt>Tasks Done</dt><dd>{done}/{tasks.length}</dd></dl></div>;
}

