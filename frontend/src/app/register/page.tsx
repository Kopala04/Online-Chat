"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api";

export default function RegisterPage() {
  const r = useRouter();
  const [f, setF] = useState({ username: "", email: "", password: "" });
  const [err, setErr] = useState("");

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    try {
      await api("/auth/register", {
        method: "POST",
        body: JSON.stringify(f),
      });
      r.push("/login");
    } catch (e: any) {
      setErr(e.message);
    }
  }

  return (
    <form onSubmit={submit} className="max-w-sm mx-auto mt-20 space-y-3">
      <h1 className="text-xl font-bold">Register</h1>
      {["username","email","password"].map(k => (
        <input key={k} className="border p-2 w-full"
          placeholder={k}
          type={k==="password"?"password":"text"}
          onChange={e => setF({ ...f, [k]: e.target.value })}
        />
      ))}
      <button className="bg-black text-white px-4 py-2 w-full">Create</button>
      {err && <div className="text-red-600">{err}</div>}
    </form>
  );
}
