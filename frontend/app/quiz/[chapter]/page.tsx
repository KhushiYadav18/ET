"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { startSession, submitAnswer } from "@/lib/apiClient";
import type { Question, QuizSessionStartResponse } from "@/lib/types";
import { useParams, useRouter } from "next/navigation";
import { computeAttentionMetrics, getGazeSamples, initWebGazer, startTracking, stopTracking } from "@/lib/attention/webgazerClient";

export default function QuizPage() {
  const { chapter } = useParams<{ chapter: string }>();
  const router = useRouter();
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [question, setQuestion] = useState<Question | null>(null);
  const [qIndex, setQIndex] = useState<number>(1);
  const [selected, setSelected] = useState<number | null>(null);
  const [optionChanges, setOptionChanges] = useState<number>(0);
  const startTsRef = useRef<number | null>(null);
  const questionBoxRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    (async () => {
      await initWebGazer();
      // Minimal calibration placeholder: set a static quality for now (frontend calibration UI can refine)
      const calibration_quality = 0.8;
      const meta = {
        chapter_slug: String(chapter),
        max_questions: 15,
        webgazer_enabled: true,
        calibration_quality,
        device_info: `${navigator.userAgent}`,
      };
      const data: QuizSessionStartResponse = await startSession(meta);
      setSessionId(data.quiz_session_id);
      setQuestion(data.question);
      setQIndex(data.current_question_index);
      startTsRef.current = Date.now();
      startTracking();
    })().catch(() => {
      // If session couldn't start
    });
  }, [chapter]);

  const onSelect = (idx: number) => {
    if (selected !== null && selected !== idx) setOptionChanges((c) => c + 1);
    setSelected(idx);
  };

  const onSubmit = async () => {
    if (!sessionId || !question) return;
    const started_at = new Date(startTsRef.current || Date.now()).toISOString();
    const submitted_at = new Date().toISOString();
    const response_time_ms = Date.now() - (startTsRef.current || Date.now());
    stopTracking();

    const box = questionBoxRef.current?.getBoundingClientRect();
    const samples = getGazeSamples();
    const attention_metrics = box ? { ...computeAttentionMetrics(box, samples), option_changes: optionChanges } : {
      attention_ratio: 0,
      off_screen_ratio: 1,
      off_screen_duration_ms: 0,
      num_gaze_samples: 0,
      num_on_task_samples: 0,
      num_off_task_samples: 0,
      option_changes: optionChanges
    };

    const payload = {
      question_id: question.id,
      question_index: qIndex,
      started_at,
      submitted_at,
      response_time_ms,
      selected_option_index: selected,
      was_skipped: false,
      attention_metrics,
    };

    const res = await submitAnswer(sessionId, payload);
    if (res.has_more) {
      setQuestion(res.question);
      setQIndex(res.next_question_index);
      setSelected(null);
      setOptionChanges(0);
      startTsRef.current = Date.now();
      startTracking();
    } else {
      router.push(`/quiz/${chapter}/result/${sessionId}`);
    }
  };

  if (!question) return <main className="p-6">Starting session…</main>;

  return (
    <main className="max-w-3xl mx-auto p-6">
      <div className="mb-4 text-sm text-gray-600">Question {qIndex}</div>
      <div ref={questionBoxRef} id="question-area" className="bg-white rounded-2xl shadow p-6">
        <div className="mb-4 font-medium">{question.text}</div>
        <div className="space-y-2">
          {question.options.map((opt, i) => (
            <label key={i} className={`flex items-center gap-2 p-2 border rounded cursor-pointer ${selected===i? 'border-blue-600' : 'border-gray-200'}`}>
              <input type="radio" name="opt" checked={selected===i} onChange={()=>onSelect(i)} />
              <span>{opt}</span>
            </label>
          ))}
        </div>
      </div>
      <div className="mt-4 flex justify-end">
        <button disabled={selected===null} onClick={onSubmit} className="px-4 py-2 rounded bg-blue-600 text-white disabled:opacity-50">Submit</button>
      </div>
    </main>
  );
}


