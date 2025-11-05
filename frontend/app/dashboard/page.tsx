"use client";
import { useEffect, useState } from "react";
import { getChapters } from "@/lib/apiClient";
import type { Chapter } from "@/lib/types";
import { useRouter } from "next/navigation";

export default function DashboardPage() {
  const router = useRouter();
  const [chapters, setChapters] = useState<Chapter[]>([]);

  useEffect(() => {
    getChapters().then(setChapters).catch(() => setChapters([]));
  }, []);

  return (
    <main className="max-w-5xl mx-auto p-6">
      <h1 className="text-2xl font-semibold mb-6">Choose a Chapter</h1>
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {chapters.map((c) => (
          <div key={c.id} className="bg-white rounded-2xl shadow p-4 flex flex-col justify-between">
            <div>
              <h2 className="font-semibold">{c.name}</h2>
              <p className="text-sm text-gray-600 line-clamp-3">{c.description}</p>
            </div>
            <button
              className="mt-4 px-3 py-2 rounded bg-blue-600 text-white"
              onClick={() => router.push(`/quiz/${c.slug}`)}
            >
              Start Quiz
            </button>
          </div>
        ))}
      </div>
    </main>
  );
}


