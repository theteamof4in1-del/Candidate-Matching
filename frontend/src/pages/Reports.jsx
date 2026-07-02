import React from 'react'
import { Download, FileText, Shield, TrendingUp } from 'lucide-react'
import { useApp } from '../App'
import { exportCSV } from '../api'

export default function Reports() {
  const { rankResults, lastStats } = useApp()

  if (!rankResults) {
    return (
      <div className="page-container">
        <div className="page-header">
          <h1 className="page-title">Reports</h1>
        </div>
        <div className="card">
          <div className="empty-state">
            <div className="empty-icon" style={{ fontSize: 28 }}>📄</div>
            <h3 style={{ fontSize: 18, fontWeight: 700 }}>No Reports Yet</h3>
            <p style={{ color: 'var(--text-secondary)' }}>Run the ranking pipeline to generate reports.</p>
          </div>
        </div>
      </div>
    )
  }

  const honeypotCount = rankResults.filter(r => r.flags?.is_honeypot).length
  const strongMatches = rankResults.filter(r => r.score >= 70).length
  const goodMatches = rankResults.filter(r => r.score >= 50 && r.score < 70).length
  const weakMatches = rankResults.filter(r => r.score < 50).length
  const openToWork = rankResults.filter(r => r.open_to_work).length
  const immediateJoiners = rankResults.filter(r => r.notice_period_days === 0).length

  return (
    <div className="page-container">
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h1 className="page-title">Reports</h1>
          <p className="page-subtitle">Summary insights and downloadable artifacts</p>
        </div>
        <button className="btn btn-primary" onClick={exportCSV} id="reports-export-btn">
          <Download size={15} />
          Export Top 100 CSV
        </button>
      </div>

      {/* Executive Summary */}
      <div className="card" style={{ marginBottom: 24 }}>
        <h2 style={{ fontSize: 18, fontWeight: 800, marginBottom: 4 }}>Executive Summary</h2>
        <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 20 }}>
          AI Talent Match Engine run · Redrob AI Senior AI Engineer · {new Date().toLocaleDateString()}
        </p>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: 14, marginBottom: 24 }}>
          {[
            { label: 'Total Candidates Processed', value: lastStats?.n_candidates_scored?.toLocaleString() || '100,000', icon: '👥' },
            { label: 'Processing Time', value: `${lastStats?.processing_time}s`, icon: '⚡' },
            { label: 'Top Match Score', value: `${lastStats?.top_score}/100`, icon: '🏆' },
            { label: 'Average Score (Top 100)', value: `${lastStats?.avg_score}/100`, icon: '📊' },
            { label: 'Honeypots Detected', value: honeypotCount, icon: '🍯' },
            { label: 'Strong Matches (≥70)', value: strongMatches, icon: '✅' },
          ].map(({ label, value, icon }) => (
            <div key={label} style={{ padding: '14px 16px', background: 'var(--bg-elevated)', borderRadius: 10, border: '1px solid var(--border)' }}>
              <div style={{ fontSize: 22, marginBottom: 6 }}>{icon}</div>
              <div style={{ fontWeight: 800, fontSize: 20, fontFamily: 'var(--font-mono)' }}>{value}</div>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 4 }}>{label}</div>
            </div>
          ))}
        </div>

        {/* Quality Breakdown */}
        <h3 style={{ fontSize: 14, fontWeight: 700, marginBottom: 12 }}>Candidate Quality Breakdown</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {[
            { label: 'Strong Match (Score ≥ 70)', count: strongMatches, color: 'var(--success)', pct: (strongMatches/100)*100 },
            { label: 'Good Match (Score 50-70)', count: goodMatches, color: 'var(--brand-400)', pct: (goodMatches/100)*100 },
            { label: 'Marginal Match (Score < 50)', count: weakMatches, color: 'var(--warning)', pct: (weakMatches/100)*100 },
          ].map(({ label, count, color, pct }) => (
            <div key={label} style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
              <div style={{ width: 160, fontSize: 13, color: 'var(--text-secondary)', flexShrink: 0 }}>{label}</div>
              <div className="score-bar" style={{ flex: 1 }}>
                <div style={{ height: '100%', width: `${pct}%`, background: color, borderRadius: 3, transition: 'width 0.8s ease' }} />
              </div>
              <span style={{ fontWeight: 700, fontSize: 14, minWidth: 30, color }}>{count}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Availability Report */}
      <div className="card" style={{ marginBottom: 24 }}>
        <h2 style={{ fontSize: 16, fontWeight: 800, marginBottom: 16, display: 'flex', alignItems: 'center', gap: 8 }}>
          <TrendingUp size={18} color="var(--success)" />
          Availability Insights
        </h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 14 }}>
          {[
            { label: 'Open to Work', value: openToWork, total: 100, icon: '✅', color: 'var(--success)' },
            { label: 'Immediate Joiners', value: immediateJoiners, total: 100, icon: '⚡', color: 'var(--accent-cyan)' },
            { label: '≤30 Day Notice', value: rankResults.filter(r => r.notice_period_days <= 30).length, total: 100, icon: '📅', color: 'var(--brand-400)' },
            { label: '> 60 Day Notice', value: rankResults.filter(r => r.notice_period_days > 60).length, total: 100, icon: '⏳', color: 'var(--warning)' },
          ].map(({ label, value, total, icon, color }) => (
            <div key={label} style={{ padding: '16px', background: 'var(--bg-elevated)', borderRadius: 12, border: '1px solid var(--border)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 10 }}>
                <span style={{ fontSize: 18 }}>{icon}</span>
                <span style={{ fontWeight: 800, fontSize: 22, fontFamily: 'var(--font-mono)', color }}>{value}</span>
              </div>
              <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{label}</div>
              <div className="score-bar" style={{ marginTop: 8 }}>
                <div style={{ height: '100%', width: `${(value/total)*100}%`, background: color, borderRadius: 3 }} />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Honeypot Report */}
      <div className="card" style={{ border: '1px solid rgba(244,63,94,0.2)', background: 'rgba(244,63,94,0.03)' }}>
        <h2 style={{ fontSize: 16, fontWeight: 800, marginBottom: 16, display: 'flex', alignItems: 'center', gap: 8 }}>
          <Shield size={18} color="var(--danger)" />
          Honeypot Report
        </h2>
        <div style={{ marginBottom: 12 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
            <div style={{ width: 12, height: 12, borderRadius: '50%', background: honeypotCount > 10 ? 'var(--danger)' : 'var(--success)' }} />
            <span style={{ fontWeight: 700, color: honeypotCount > 10 ? 'var(--danger)' : 'var(--success)' }}>
              {honeypotCount > 10 ? '⚠ DISQUALIFICATION RISK' : '✅ SAFE — Under 10% threshold'}
            </span>
          </div>
          <p style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
            {honeypotCount} of 100 top results ({honeypotCount}%) are flagged as honeypots.
            Disqualification threshold: &gt;10 honeypots in top 100.
          </p>
        </div>

        {honeypotCount > 0 && (
          <div>
            <div style={{ fontSize: 12, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.6px', color: 'var(--text-tertiary)', marginBottom: 10 }}>
              Flagged Candidates
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
              {rankResults.filter(r => r.flags?.is_honeypot).map(r => (
                <div key={r.candidate_id} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '10px 14px', background: 'var(--bg-elevated)', borderRadius: 8, border: '1px solid var(--border)' }}>
                  <div>
                    <span style={{ fontWeight: 600, fontSize: 13 }}>{r.name}</span>
                    <span style={{ fontSize: 11, color: 'var(--text-tertiary)', marginLeft: 10, fontFamily: 'var(--font-mono)' }}>{r.candidate_id}</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                    <span className="flag-honeypot">Rank #{r.rank}</span>
                    <span style={{ fontSize: 12, color: 'var(--danger)', fontFamily: 'var(--font-mono)' }}>
                      HP: {r.breakdown?.honeypot_probability?.toFixed(1)}%
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
