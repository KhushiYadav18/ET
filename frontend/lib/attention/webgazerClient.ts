import type { AttentionMetrics } from "@/lib/types";

export type GazeSample = { x: number | null; y: number | null; timestamp: number; onTask?: boolean };

let samples: GazeSample[] = [];
let tracking = false;
let intervalId: any = null;

export async function initWebGazer(): Promise<void> {
  // Lazy load webgazer to avoid SSR issues
  if (typeof window === 'undefined') return;
  if ((window as any).webgazer) return;
  await import('webgazer');
}

export function startTracking(): void {
  if (typeof window === 'undefined') return;
  tracking = true;
  samples = [];
  if (intervalId) clearInterval(intervalId);
  intervalId = setInterval(async () => {
    // In a real app, use webgazer.getCurrentPrediction(); here we emulate structure
    const now = Date.now();
    const pred = (window as any).webgazer?.getCurrentPrediction?.();
    const x = pred?.x ?? null;
    const y = pred?.y ?? null;
    samples.push({ x, y, timestamp: now });
  }, 150);
}

export function stopTracking(): void {
  tracking = false;
  if (intervalId) clearInterval(intervalId);
  intervalId = null;
}

export function getGazeSamples(): GazeSample[] {
  return samples.slice();
}

export function computeAttentionMetrics(questionBox: DOMRect, input: GazeSample[]): AttentionMetrics {
  if (!input.length) {
    return {
      attention_ratio: 0,
      off_screen_ratio: 1,
      off_screen_duration_ms: 0,
      num_gaze_samples: 0,
      num_on_task_samples: 0,
      num_off_task_samples: 0,
      option_changes: 0,
    };
  }
  let onTask = 0;
  let offTask = 0;
  let offScreen = 0;
  for (const s of input) {
    if (s.x == null || s.y == null) {
      offScreen += 1;
      continue;
    }
    const inside = s.x >= questionBox.left && s.x <= questionBox.right && s.y >= questionBox.top && s.y <= questionBox.bottom;
    if (inside) onTask += 1; else offTask += 1;
  }
  const total = input.length;
  const attention_ratio = total ? onTask / total : 0;
  const off_screen_ratio = total ? offScreen / total : 1;
  // Approximate duration using sampling period ~150ms
  const off_screen_duration_ms = Math.round(offScreen * 150);
  return {
    attention_ratio,
    off_screen_ratio,
    off_screen_duration_ms,
    num_gaze_samples: total,
    num_on_task_samples: onTask,
    num_off_task_samples: offTask,
    option_changes: 0,
  };
}


