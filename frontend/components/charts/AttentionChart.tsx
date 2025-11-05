"use client";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'

export default function AttentionChart({ data }: { data: { question_index: number; attention_ratio: number }[] }) {
  const rows = data.map(d => ({ x: d.question_index, attention: Math.round(d.attention_ratio * 100) }))
  return (
    <div className="bg-white rounded-2xl p-4 shadow">
      <h3 className="font-semibold mb-2">Attention vs Question</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={rows}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="x" label={{ value: 'Q#', position: 'insideBottomRight', offset: -6 }} />
            <YAxis unit="%" domain={[0,100]} />
            <Tooltip />
            <Line type="monotone" dataKey="attention" stroke="#2563eb" />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}


