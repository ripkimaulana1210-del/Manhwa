export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";
export const WS_BASE = process.env.NEXT_PUBLIC_WS_BASE || "ws://localhost:8000";

async function parse(res: Response) {
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status}: ${text}`);
  }
  return res.json();
}

export const api = {
  get: (path: string) => fetch(`${API_BASE}${path}`).then(parse),
  postJson: (path: string, body: unknown) =>
    fetch(`${API_BASE}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }).then(parse),
  postForm: (path: string, form: FormData) =>
    fetch(`${API_BASE}${path}`, { method: "POST", body: form }).then(parse),
};

/** Subscribe to realtime progress for a task via WebSocket. */
export function subscribeTask(
  taskId: string,
  onMessage: (data: any) => void,
  onClose?: () => void
) {
  const ws = new WebSocket(`${WS_BASE}/api/ws/${taskId}`);
  ws.onmessage = (e) => onMessage(JSON.parse(e.data));
  ws.onclose = () => onClose?.();
  ws.onerror = () => onClose?.();
  return () => ws.close();
}
