"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { getToken, clearToken } from "@/lib/auth";

type InboxItem = {
  conversation_id: number;
  other_user_id: number;
  other_username: string;
  last_message: string | null;
  last_message_at: string | null;
};

export default function InboxPage() {
  const r = useRouter();
  const [items, setItems] = useState<InboxItem[]>([]);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    const t = getToken();
    if (!t) return r.push("/login");
    api<InboxItem[]>("/conversations", {}, t)
      .then(setItems)
      .catch((e) => setErr(e.message));
  }, [r]);

  return (
    <div className="max-w-lg mx-auto mt-10 space-y-3">
      <div className="flex justify-between items-center">
        <h1 className="text-xl font-bold">Inbox</h1>
        <div className="flex gap-2">
          <button className="underline" onClick={() => r.push("/users")}>
            New chat
          </button>
          <button
            className="underline"
            onClick={() => {
              clearToken();
              r.push("/login");
            }}
          >
            Logout
          </button>
        </div>
      </div>

      {err && <pre className="text-red-600 whitespace-pre-wrap">{err}</pre>}

      <div className="space-y-2">
        {items.map((c) => (
          <button
            key={c.conversation_id}
            onClick={() => r.push(`/chat/${c.conversation_id}`)}
            className="w-full text-left border p-3 rounded-lg hover:bg-gray-50"
          >
            <div className="flex justify-between">
              <div className="font-semibold">{c.other_username}</div>
              <div className="text-xs opacity-60">{c.last_message_at ?? ""}</div>
            </div>
            <div className="text-sm opacity-70 truncate">
              {c.last_message ?? "No messages yet"}
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}
