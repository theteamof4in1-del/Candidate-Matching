import React from 'react'
import { Sun, Moon, Info } from 'lucide-react'
import { useApp } from '../App'

export default function Settings() {
  const { theme, toggleTheme, systemStatus } = useApp()

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">Settings</h1>
        <p className="page-subtitle">Configure appearance, system behavior, and scoring parameters</p>
      </div>

      {/* Appearance */}
      <div className="card" style={{ marginBottom: 20 }}>
        <h2 style={{ fontSize: 16, fontWeight: 700, marginBottom: 16 }}>Appearance</h2>
        <div style={{ display: 'flex', gap: 12 }}>
          {['dark', 'light'].map(t => (
            <button
              key={t}
              id={`theme-${t}-btn`}
              className={`btn ${theme === t ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => theme !== t && toggleTheme()}
            >
              {t === 'dark' ? <Moon size={15} /> : <Sun size={15} />}
              {t === 'dark' ? 'Dark Mode' : 'Light Mode'}
            </button>
          ))}
        </div>
      </div>

      {/* Scoring Formula Info */}
      <div className="card" style={{ marginBottom: 20 }}>
        <h2 style={{ fontSize: 16, fontWeight: 700, marginBottom: 16 }}>Scoring Formula</h2>
        <div style={{ background: 'var(--bg-elevated)', borderRadius: 10, padding: 16, fontFamily: 'var(--font-mono)', fontSize: 13, marginBottom: 16, lineHeight: 2 }}>
          <div style={{ color: 'var(--brand-400)', fontWeight: 700, marginBottom: 8 }}>Final Score =</div>
          <div style={{ paddingLeft: 16 }}>
            <div>0.40 × <span style={{ color: 'var(--success)' }}>Skill Match</span></div>
            <div>+ 0.25 × <span style={{ color: 'var(--accent-cyan)' }}>Experience Relevance</span></div>
            <div>+ 0.20 × <span style={{ color: 'var(--accent-purple)' }}>Behavioral Signals</span></div>
            <div>+ 0.10 × <span style={{ color: 'var(--warning)' }}>Career Stability</span></div>
            <div>+ 0.05 × <span style={{ color: 'var(--info)' }}>Education Score</span></div>
            <div style={{ marginTop: 12, color: 'var(--danger)' }}>
              <div>− 0.10 × Long Notice Penalty</div>
              <div>− 0.15 × Inactivity Penalty</div>
              <div>− 0.20 × Disqualifier Penalty</div>
              <div>− 0.30 × Honeypot Probability</div>
            </div>
          </div>
        </div>
        <p style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
          Custom weights can be adjusted on the "Upload JD" page before running the ranking pipeline.
        </p>
      </div>

      {/* Pipeline Config */}
      <div className="card" style={{ marginBottom: 20 }}>
        <h2 style={{ fontSize: 16, fontWeight: 700, marginBottom: 16 }}>Pipeline Configuration</h2>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {[
            { label: 'Semantic Model', value: 'all-MiniLM-L6-v2 (80MB)', type: 'readonly' },
            { label: 'Retrieval Method', value: 'Hybrid (BM25 + FAISS)', type: 'readonly' },
            { label: 'Max Candidates', value: `${systemStatus.n_candidates?.toLocaleString() || '100,000'}`, type: 'readonly' },
            { label: 'Top N Results', value: '100', type: 'readonly' },
            { label: 'Runtime Limit', value: '≤ 5 minutes', type: 'readonly' },
            { label: 'Memory Limit', value: '≤ 16 GB', type: 'readonly' },
            { label: 'GPU Required', value: 'No — CPU Only', type: 'readonly' },
          ].map(({ label, value }) => (
            <div key={label} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '12px 16px', background: 'var(--bg-elevated)', borderRadius: 10, border: '1px solid var(--border)' }}>
              <span style={{ fontSize: 14, color: 'var(--text-secondary)' }}>{label}</span>
              <span style={{ fontSize: 14, fontWeight: 600 }}>{value}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Honeypot Thresholds */}
      <div className="card">
        <h2 style={{ fontSize: 16, fontWeight: 700, marginBottom: 16, display: 'flex', alignItems: 'center', gap: 8 }}>
          🍯 Honeypot Detection Thresholds
        </h2>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {[
            { signal: 'Skill Count Z-Score > 3.0', type: 'Keyword Stuffing', penalty: '+40%' },
            { signal: 'YoE > Age - 18', type: 'Impossible Timeline', penalty: '+50%' },
            { signal: 'Overlapping Job Dates', type: 'Career Fraud', penalty: '+35%' },
            { signal: 'Profile Views > 5000 + Apps = 0', type: 'Fake Engagement', penalty: '+35%' },
            { signal: 'Identical Behavioral Signature', type: 'Behavioral Twin', penalty: '+30%' },
            { signal: 'High Skills + GitHub < 5', type: 'Ghost Developer', penalty: '+15%' },
          ].map(({ signal, type, penalty }) => (
            <div key={signal} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '10px 14px', background: 'var(--bg-elevated)', borderRadius: 8, border: '1px solid var(--border)' }}>
              <div>
                <div style={{ fontSize: 13, fontWeight: 600 }}>{signal}</div>
                <div style={{ fontSize: 11, color: 'var(--text-tertiary)' }}>{type}</div>
              </div>
              <span style={{ fontSize: 13, fontWeight: 700, color: 'var(--danger)', fontFamily: 'var(--font-mono)' }}>{penalty}</span>
            </div>
          ))}
        </div>
        <div style={{ marginTop: 14, padding: '10px 14px', background: 'rgba(244,63,94,0.06)', border: '1px solid rgba(244,63,94,0.15)', borderRadius: 8, fontSize: 13, color: 'var(--text-secondary)' }}>
          <strong style={{ color: 'var(--danger)' }}>Disqualification Rule:</strong> If more than 10% of top 100 results are honeypots, the submission is disqualified.
        </div>
      </div>
    </div>
  )
}
