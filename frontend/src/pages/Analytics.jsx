import React, { useEffect, useState } from 'react'
import { useApp } from '../App'
import { ScoreDistributionChart, MatchFactorPieChart, SkillInsightsChart, SignalRadarChart } from '../components/Charts'
import { getScoreDistribution, getMatchFactors, getSkillInsights } from '../api'

export default function Analytics() {
  const { rankResults } = useApp()
  const [distribution, setDistribution] = useState([])
  const [factors, setFactors] = useState([])
  const [skills, setSkills] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetch = async () => {
      try {
        const [d, f, s] = await Promise.all([
          getScoreDistribution(),
          getMatchFactors(),
          getSkillInsights(),
        ])
        setDistribution(d.data.distribution || [])
        setFactors(f.data.factors || [])
        setSkills(s.data.skills || [])
      } catch {}
      setLoading(false)
    }
    fetch()
  }, [rankResults])

  if (!rankResults) {
    return (
      <div className="page-container">
        <div className="page-header">
          <h1 className="page-title">Analytics</h1>
        </div>
        <div className="card">
          <div className="empty-state">
            <div className="empty-icon" style={{ fontSize: 28 }}>📊</div>
            <h3 style={{ fontSize: 18, fontWeight: 700 }}>No Analytics Yet</h3>
            <p style={{ color: 'var(--text-secondary)' }}>Run the ranking pipeline to see detailed analytics.</p>
          </div>
        </div>
      </div>
    )
  }

  // Compute honeypot stats from results
  const honeypotCount = rankResults.filter(r => r.flags?.is_honeypot).length
  const inactiveCount = rankResults.filter(r => r.flags?.is_inactive).length
  const openToWorkCount = rankResults.filter(r => r.open_to_work).length
  const avgGithub = rankResults.reduce((s, r) => s + (r.github_score || 0), 0) / rankResults.length

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">Analytics</h1>
        <p className="page-subtitle">Deep insights into your top 100 candidate pool</p>
      </div>

      {/* Signal Insight Cards */}
      <div className="stats-grid" style={{ marginBottom: 28 }}>
        {[
          { label: 'Honeypots in Top 100', value: honeypotCount, icon: '🍯', color: 'rgba(244,63,94,0.1)', textColor: 'var(--danger)' },
          { label: 'Inactive Candidates', value: inactiveCount, icon: '😴', color: 'rgba(245,158,11,0.1)', textColor: 'var(--warning)' },
          { label: 'Open to Work', value: openToWorkCount, icon: '✅', color: 'rgba(16,185,129,0.1)', textColor: 'var(--success)' },
          { label: 'Avg GitHub Score', value: `${avgGithub.toFixed(1)}/100`, icon: '⚡', color: 'rgba(99,102,241,0.1)', textColor: 'var(--brand-400)' },
        ].map(({ label, value, icon, color, textColor }) => (
          <div key={label} className="stat-card">
            <div className="stat-icon" style={{ background: color, fontSize: 22 }}>{icon}</div>
            <div className="stat-value" style={{ color: textColor }}>{value}</div>
            <div className="stat-label">{label}</div>
          </div>
        ))}
      </div>

      {/* Main Charts */}
      <div className="charts-grid" style={{ marginBottom: 24 }}>
        <ScoreDistributionChart data={distribution} />
        <MatchFactorPieChart data={factors} />
      </div>

      <div className="charts-grid">
        <SkillInsightsChart data={skills} />
        <SignalRadarChart data={rankResults} />
      </div>

      {/* YoE Distribution */}
      <div className="chart-card" style={{ marginTop: 24 }}>
        <div className="chart-title">Years of Experience Distribution (Top 100)</div>
        <div className="chart-subtitle">Experience breakdown of top-ranked candidates</div>
        <div style={{ display: 'flex', gap: 10, marginTop: 12, flexWrap: 'wrap' }}>
          {[
            { range: '0-3 years', count: rankResults.filter(r => r.years_of_experience < 4).length },
            { range: '4-6 years', count: rankResults.filter(r => r.years_of_experience >= 4 && r.years_of_experience <= 6).length },
            { range: '7-9 years', count: rankResults.filter(r => r.years_of_experience >= 7 && r.years_of_experience <= 9).length },
            { range: '10+ years', count: rankResults.filter(r => r.years_of_experience >= 10).length },
          ].map(({ range, count }) => {
            const pct = (count / rankResults.length) * 100
            return (
              <div key={range} style={{ flex: '1 1 160px', padding: '16px', background: 'var(--bg-elevated)', borderRadius: 12, border: '1px solid var(--border)' }}>
                <div style={{ fontSize: 28, fontWeight: 800, fontFamily: 'var(--font-mono)', background: 'var(--gradient-brand)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
                  {count}
                </div>
                <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 4 }}>{range}</div>
                <div style={{ marginTop: 10 }}>
                  <div className="score-bar">
                    <div className="score-bar-fill score-excellent" style={{ width: `${pct}%` }} />
                  </div>
                  <div style={{ fontSize: 11, color: 'var(--text-tertiary)', marginTop: 4 }}>{pct.toFixed(0)}%</div>
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
