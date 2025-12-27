"use client";
import { useEffect, useRef, useState } from "react";
import { useParams } from "next/navigation";
import { api } from "@/lib/api";
import { getToken } from "@/lib/auth";
import { connectWS } from "@/lib/ws";

export default function ChatPage() {
  const { conversationId } = useParams();
  const [msgs, setMsgs] = useState<any[]>([]);
  const [text, setText] = useState("");
  const ws = useRef<WebSocket | null>(null);

  useEffect(() => {
    const t = getToken()!;
    api<any[]>(`/conversations/${conversationId}/messages`, {}, t).then(setMsgs);
    ws.current = connectWS(t, e => {
      if (e.type === "message.new") setMsgs(m => [...m, e.message]);
    });
    return () => ws.current?.close();
  }, []);

  function send() {
    const body = text.trim();
    if (!body) return;
  
    if (!ws.current || ws.current.readyState !== WebSocket.OPEN) {
      alert("WebSocket not connected. Refresh the page.");
      return;
    }
  
    ws.current.send(JSON.stringify({
      type: "message.send",
      conversation_id: Number(conversationId),
      temp_id: Date.now(),
      body
    }));
  
    setText("");
  }
  

  return (
    <div className="max-w-lg mx-auto mt-10 space-y-2">
      <div className="border p-3 h-96 overflow-y-auto">
        {msgs.map(m => <div key={m.id}><b>{m.sender_username ?? m.sender_id}</b>: {m.body}</div>)}
      </div>
      <div className="flex gap-2">
        <input className="border p-2 flex-1" value={text} onChange={e => setText(e.target.value)} />
        <button onClick={send}>Send</button>
      </div>
    </div>
  );
}
