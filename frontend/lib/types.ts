export interface Chapter {
  id: number;
  slug: string;
  name: string;
  description?: string;
}

export interface Question {
  id: string;
  text: string;
  options: string[];
  difficulty: 'easy' | 'medium' | 'hard';
}

export interface AttentionMetrics {
  attention_ratio: number;
  off_screen_ratio: number;
  off_screen_duration_ms: number;
  num_gaze_samples: number;
  num_on_task_samples: number;
  num_off_task_samples: number;
  option_changes: number;
  raw_attention_trace?: { t_ms: number; on_task: boolean }[];
}

export interface QuizSessionStartResponse {
  quiz_session_id: string;
  chapter: Chapter;
  max_questions: number;
  current_question_index: number;
  question: Question;
}

export interface QuizAnswerResponse {
  has_more: boolean;
  next_question_index?: number;
  question?: Question;
}

export interface QuizSummaryResponse {
  session: {
    id: string;
    chapter: Chapter;
    started_at?: string | null;
    ended_at?: string | null;
    total_questions: number;
    num_correct: number;
    overall_accuracy: number;
    overall_attention_ratio: number;
    overall_avg_response_time_ms: number;
    webgazer_enabled?: boolean;
    calibration_quality?: number;
  };
  per_question_stats: {
    question_index: number;
    question_id: string;
    difficulty: string;
    is_correct: boolean;
    response_time_ms: number;
    attention_ratio: number;
    off_screen_ratio?: number;
  }[];
  difficulty_breakdown: Record<
    'easy' | 'medium' | 'hard',
    {
      questions: number;
      correct: number;
      accuracy: number;
      avg_attention_ratio: number;
      avg_response_time_ms: number;
    }
  >;
  llm_summary: string;
}


