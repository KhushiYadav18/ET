"use client";
import { useState } from "react";
import { signup } from "@/lib/apiClient";
import { useRouter } from "next/navigation";

export default function SignupPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [error, setError] = useState<string | null>(null);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await signup({ email, password, first_name: firstName, last_name: lastName });
      router.push("/dashboard");
    } catch (err: any) {
      setError(err?.response?.data?.detail || "Signup failed");
    }
  };

  return (
    <main className="flex items-center justify-center min-h-screen p-4">
      <form onSubmit={onSubmit} className="bg-white p-6 rounded-2xl shadow-md w-full max-w-md space-y-4">
        <h1 className="text-2xl font-semibold">Sign up</h1>
        {error && <div className="text-red-600 text-sm">{error}</div>}
        <div className="grid grid-cols-2 gap-3">
          <input className="border rounded px-3 py-2" placeholder="First name" value={firstName} onChange={(e)=>setFirstName(e.target.value)} />
          <input className="border rounded px-3 py-2" placeholder="Last name" value={lastName} onChange={(e)=>setLastName(e.target.value)} />
        </div>
        <input className="w-full border rounded px-3 py-2" placeholder="Email" value={email} onChange={(e)=>setEmail(e.target.value)} />
        <input className="w-full border rounded px-3 py-2" placeholder="Password" type="password" value={password} onChange={(e)=>setPassword(e.target.value)} />
        <button type="submit" className="w-full bg-gray-900 text-white rounded px-3 py-2">Create account</button>
        <p className="text-sm text-gray-600">Have an account? <a className="text-blue-600" href="/auth/login">Login</a></p>
      </form>
    </main>
  );
}


