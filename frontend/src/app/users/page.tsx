"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { getToken, clearToken } from "@/lib/auth";

export default function UsersPage() {
  const r = useRouter();
  const [users, setUsers] = useState<any[]>([]);

  useEffect(() => {
    const t = getToken();
    if (!t) return r.push("/login");
    api<any[]>("/users", {}, t).then(setUsers);
  }, []);

  async function chat(id: number) {
    const t = getToken();
    const res = await api<{ conversation_id: number }>(
      "/conversations",
      { method: "POST", body: JSON.stringify({ user_id: id }) },
      t!
    );
    r.push(`/chat/${res.conversation_id}`);
  }

  return (
    <div className="max-w-lg mx-auto mt-10 space-y-3">
      <div className="flex justify-between">
        <h1 className="text-xl font-bold">Users</h1>
        <button onClick={() => { clearToken(); r.push("/login"); }}>Logout</button>
      </div>
      {users.map(u => (
        <div key={u.id} className="border p-3 flex justify-between">
          <div>{u.username}</div>
          <button onClick={() => chat(u.id)}>Message</button>
        </div>
      ))}
    </div>
  );
}
