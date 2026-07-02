import React from 'react'
import { TrendingUp, TrendingDown } from 'lucide-react'

export default function DashboardCards({ stats }) {
  if (!stats) return null

  const cards = [
    {
      label: 'Total Candidates',
      value: stats.total_candidates?.toLocaleString() || '—',
      icon: '👥',
      iconBg: 'rgba(99,102,241,0.12)',
      iconColor: 'var(--brand-400)',
      change: null,
    },
    {
      label: 'Top Match Score',
      value: stats.top_score ? `${stats.top_score}` : '—',
      unit: '/100',
      icon: '🏆',
      iconBg: 'rgba(251,191,36,0.12)',
      iconColor: '#fbbf24',
      change: null,
    },
    {
      label: 'Average Score',
      value: stats.avg_score ? `${stats.avg_score}` : '—',
      unit: '/100',
      icon: '📊',
      iconBg: 'rgba(16,185,129,0.12)',
      iconColor: 'var(--success)',
      change: null,
    },
    {
      label: 'Honeypots Detected',
      value: stats.honeypots_detected?.toLocaleString() || '—',
      icon: '🍯',
      iconBg: 'rgba(244,63,94,0.12)',
      iconColor: 'var(--danger)',
      change: null,
    },
    {
      label: 'Processing Time',
      value: stats.processing_time_seconds ? `${stats.processing_time_seconds}s` : '—',
      icon: '⚡',
      iconBg: 'rgba(6,182,212,0.12)',
      iconColor: 'var(--accent-cyan)',
      change: null,
    },
  ]

  return (
    <div className="stats-grid">
      {cards.map((card, i) => (
        <StatCard key={i} {...card} />
      ))}
    </div>
  )
}

function StatCard({ label, value, unit, icon, iconBg, iconColor }) {
  return (
    <div className="stat-card">
      <div className="stat-icon" style={{ background: iconBg, color: iconColor }}>
        <span style={{ fontSize: 20 }}>{icon}</span>
      </div>
      <div>
        <div className="stat-value" style={{ color: 'var(--text-primary)' }}>
          {value}
          {unit && <span style={{ fontSize: 16, color: 'var(--text-tertiary)', fontWeight: 500 }}>{unit}</span>}
        </div>
        <div className="stat-label">{label}</div>
      </div>
    </div>
  )
}
