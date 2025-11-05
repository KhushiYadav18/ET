"use client";
import { useEffect, useState } from "react";
import { getSummary } from "@/lib/apiClient";
import type { QuizSummaryResponse } from "@/lib/types";
import { useParams, useRouter } from "next/navigation";
import AttentionChart from "@/components/charts/AttentionChart";
import PerformanceChart from "@/components/charts/PerformanceChart";

export default function ResultPage() {
  const { sessionId, chapter } = useParams<{ sessionId: string; chapter: string }>();
  const router = useRouter();
  const [summary, setSummary] = useState<QuizSummaryResponse | null>(null);

  useEffect(() => {
    getSummary(String(sessionId)).then(setSummary);
  }, [sessionId]);

  if (!summary) return <main className="p-6">Loading summary…</main>;

  const s = summary.session;
  return (
    <main className="max-w-4xl mx-auto p-6 space-y-6">
      <h1 className="text-2xl font-semibold">Session Summary – {s.chapter.name}</h1>

      <div className="grid sm:grid-cols-3 gap-4">
        <div className="bg-white rounded-2xl p-4 shadow">
          <div className="text-sm text-gray-600">Accuracy</div>
          <div className="text-2xl font-bold">{Math.round(s.overall_accuracy * 100)}%</div>
        </div>
        <div className="bg-white rounded-2xl p-4 shadow">
          <div className="text-sm text-gray-600">Avg Attention</div>
          <div className="text-2xl font-bold">{Math.round((s.overall_attention_ratio || 0) * 100)}%</div>
        </div>
        <div className="bg-white rounded-2xl p-4 shadow">
          <div className="text-sm text-gray-600">Avg Response Time</div>
          <div className="text-2xl font-bold">{Math.round((s.overall_avg_response_time_ms || 0) / 1000)}s</div>
        </div>
      </div>

      <PerformanceChart data={summary.per_question_stats.map(p=>({question_index:p.question_index,is_correct:p.is_correct,response_time_ms:p.response_time_ms}))} />

      <AttentionChart data={summary.per_question_stats.map(p=>({question_index:p.question_index, attention_ratio:p.attention_ratio}))} />

      <div className="bg-white rounded-2xl p-4 shadow">
        <h2 className="font-semibold mb-2">LLM Feedback Summary</h2>
        <p className="text-gray-800 whitespace-pre-line">{summary.llm_summary}</p>
      </div>

      <div className="flex gap-3">
        <button className="px-3 py-2 rounded bg-blue-600 text-white" onClick={()=>router.push(`/quiz/${chapter}`)}>Retake Quiz</button>
        <button className="px-3 py-2 rounded bg-gray-800 text-white" onClick={()=>router.push('/dashboard')}>Back to Dashboard</button>
      </div>
    </main>
  );
}


