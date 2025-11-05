"use client";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend } from 'recharts'

export default function PerformanceChart({ data }: { data: { question_index: number; is_correct: boolean; response_time_ms: number }[] }) {
  const rows = data.map(d => ({ x: d.question_index, correct: d.is_correct ? 1 : 0, rt: Math.round(d.response_time_ms/1000) }))
  return (
    <div className="bg-white rounded-2xl p-4 shadow">
      <h3 className="font-semibold mb-2">Performance & Time</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={rows}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="x" label={{ value: 'Q#', position: 'insideBottomRight', offset: -6 }} />
            <YAxis yAxisId="left" domain={[0,1]} />
            <YAxis yAxisId="right" orientation="right" />
            <Tooltip />
            <Legend />
            <Line yAxisId="left" type="monotone" dataKey="correct" name="Correct (1/0)" stroke="#16a34a" />
            <Line yAxisId="right" type="monotone" dataKey="rt" name="Response Time (s)" stroke="#7c3aed" />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}


