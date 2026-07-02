import React from 'react'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, Legend, RadarChart, Radar, PolarGrid,
  PolarAngleAxis, PolarRadiusAxis
} from 'recharts'

const COLORS = ['#6366f1','#8b5cf6','#a855f7','#06b6d4','#10b981','#f59e0b','#f43f5e','#3b82f6','#ec4899','#14b8a6']

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div style={{
      background: 'var(--bg-elevated)', border: '1px solid var(--border-strong)',
      borderRadius: 8, padding: '10px 14px', fontSize: 13,
    }}>
      <p style={{ fontWeight: 600, marginBottom: 4 }}>{label}</p>
      {payload.map((p, i) => (
        <p key={i} style={{ color: p.color || 'var(--text-primary)' }}>{p.name}: <strong>{p.value}</strong></p>
      ))}
    </div>
  )
}

export function ScoreDistributionChart({ data }) {
  if (!data?.length) return <div className="empty-state" style={{ padding: 40 }}><p style={{color:'var(--text-tertiary)'}}>No data available</p></div>
  return (
    <div className="chart-card">
      <div className="chart-title">Score Distribution</div>
      <div className="chart-subtitle">How scores are distributed across top 100 candidates</div>
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={data} margin={{ top: 5, right: 10, left: -10, bottom: 5 }}>
          <XAxis dataKey="range" tick={{ fontSize: 10, fill: 'var(--text-tertiary)' }} tickLine={false} />
          <YAxis tick={{ fontSize: 10, fill: 'var(--text-tertiary)' }} tickLine={false} axisLine={false} />
          <Tooltip content={<CustomTooltip />} />
          <Bar dataKey="count" name="Candidates" radius={[4,4,0,0]}>
            {data.map((_, i) => (
              <Cell key={i} fill={`url(#brandGrad${i})`} />
            ))}
          </Bar>
          <defs>
            {data.map((_, i) => (
              <linearGradient key={i} id={`brandGrad${i}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#6366f1" stopOpacity={1} />
                <stop offset="100%" stopColor="#8b5cf6" stopOpacity={0.6} />
              </linearGradient>
            ))}
          </defs>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

export function MatchFactorPieChart({ data }) {
  if (!data?.length) return <div className="empty-state" style={{ padding: 40 }}><p style={{color:'var(--text-tertiary)'}}>No data available</p></div>

  const pieData = data.map(d => ({
    name: d.factor,
    value: Math.round(d.weight * 100),
  }))

  return (
    <div className="chart-card">
      <div className="chart-title">Scoring Weight Distribution</div>
      <div className="chart-subtitle">Contribution of each factor to the final score</div>
      <ResponsiveContainer width="100%" height={220}>
        <PieChart>
          <Pie
            data={pieData}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={90}
            paddingAngle={3}
            dataKey="value"
            label={({ name, value }) => `${value}%`}
            labelLine={false}
          >
            {pieData.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip formatter={(v) => `${v}%`} />
          <Legend
            formatter={(value) => <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{value}</span>}
          />
        </PieChart>
      </ResponsiveContainer>
    </div>
  )
}

export function SkillInsightsChart({ data }) {
  if (!data?.length) return <div className="empty-state" style={{ padding: 40 }}><p style={{color:'var(--text-tertiary)'}}>No data available</p></div>

  const top10 = data.slice(0, 10)

  return (
    <div className="chart-card">
      <div className="chart-title">Top Skills in Top 100</div>
      <div className="chart-subtitle">Most frequent skills among ranked candidates</div>
      <ResponsiveContainer width="100%" height={280}>
        <BarChart data={top10} layout="vertical" margin={{ top: 5, right: 40, left: 10, bottom: 5 }}>
          <XAxis type="number" tick={{ fontSize: 10, fill: 'var(--text-tertiary)' }} tickLine={false} />
          <YAxis type="category" dataKey="skill" width={130} tick={{ fontSize: 11, fill: 'var(--text-secondary)' }} tickLine={false} />
          <Tooltip content={<CustomTooltip />} />
          <Bar dataKey="count" name="Frequency" radius={[0,4,4,0]}>
            {top10.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

export function SignalRadarChart({ data }) {
  if (!data?.length) return null

  const radarData = [
    { subject: 'Skill', value: data[0]?.breakdown?.skill_score ?? 0 },
    { subject: 'Experience', value: data[0]?.breakdown?.experience_score ?? 0 },
    { subject: 'Behavioral', value: data[0]?.breakdown?.behavioral_score ?? 0 },
    { subject: 'Career', value: data[0]?.breakdown?.career_stability ?? 0 },
    { subject: 'Education', value: data[0]?.breakdown?.education_score ?? 0 },
    { subject: 'GitHub', value: data[0]?.breakdown?.github_score ?? 0 },
  ]

  return (
    <div className="chart-card">
      <div className="chart-title">Top Candidate Signal Radar</div>
      <div className="chart-subtitle">Multidimensional profile of rank #1 candidate</div>
      <ResponsiveContainer width="100%" height={260}>
        <RadarChart data={radarData}>
          <PolarGrid stroke="var(--border)" />
          <PolarAngleAxis dataKey="subject" tick={{ fontSize: 12, fill: 'var(--text-secondary)' }} />
          <PolarRadiusAxis angle={90} domain={[0, 100]} tick={false} axisLine={false} />
          <Radar name="Score" dataKey="value" stroke="#6366f1" fill="#6366f1" fillOpacity={0.25} />
          <Tooltip content={<CustomTooltip />} />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  )
}
