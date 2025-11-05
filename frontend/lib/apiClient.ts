import axios from 'axios'

export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api/',
})

api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('access')
    if (token) config.headers = { ...config.headers, Authorization: `Bearer ${token}` }
  }
  return config
})

export async function login(email: string, password: string) {
  const { data } = await api.post('auth/login/', { email, password })
  localStorage.setItem('access', data.access)
  localStorage.setItem('refresh', data.refresh)
  return data
}

export async function signup(payload: { email: string; password: string; first_name?: string; last_name?: string }) {
  const { data } = await api.post('auth/register/', payload)
  localStorage.setItem('access', data.access)
  localStorage.setItem('refresh', data.refresh)
  return data
}

export async function getChapters() {
  const { data } = await api.get('quizzes/chapters/')
  return data
}

export async function startSession(meta: {
  chapter_slug: string;
  max_questions: number;
  webgazer_enabled: boolean;
  calibration_quality: number;
  device_info: string;
}) {
  const { data } = await api.post('quizzes/sessions/start/', meta)
  return data
}

export async function submitAnswer(sessionId: string, payload: any) {
  const { data } = await api.post(`quizzes/sessions/${sessionId}/answer/`, payload)
  return data
}

export async function getSummary(sessionId: string) {
  const { data } = await api.get(`quizzes/sessions/${sessionId}/summary/`)
  return data
}


