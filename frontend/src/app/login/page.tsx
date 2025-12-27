"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { setToken } from "@/lib/auth";

export default function LoginPage() {
  const r = useRouter();
  const [username, setU] = useState("");
  const [password, setP] = useState("");
  const [err, setErr] = useState("");

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    try {
      const res = await api<{ access_token: string }>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ username, password }),
      });
      setToken(res.access_token);
      r.push("/inbox");
    } catch (e: any) {
      setErr(e.message);
    }
  }

  return (
    <form onSubmit={submit} className="max-w-sm mx-auto mt-20 space-y-3">
      <h1 className="text-xl font-bold">Login</h1>
      <input className="border p-2 w-full" placeholder="username" onChange={e => setU(e.target.value)} />
      <input className="border p-2 w-full" type="password" placeholder="password" onChange={e => setP(e.target.value)} />
      <button className="bg-black text-white px-4 py-2 w-full">Login</button>
      {err && <div className="text-red-600">{err}</div>}
      <a href="/register" className="text-sm underline">Register</a>
    </form>
  );
}
