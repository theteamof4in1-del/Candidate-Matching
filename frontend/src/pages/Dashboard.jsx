import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Zap, Users, TrendingUp, AlertTriangle, ChevronRight, Activity, CheckCircle, RotateCcw } from 'lucide-react'
import { useApp } from '../App'
import DashboardCards from '../components/DashboardCards'
import { ScoreDistributionChart } from '../components/Charts'
import { getStats, getHealth, getScoreDistribution } from '../api'

export default function Dashboard() {
  const { rankResults, setRankResults, setLastStats, setSystemStatus, systemStatus } = useApp()
  const [stats, setStats] = useState(null)
  const [distribution, setDistribution] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  const handleReset = () => {
    setRankResults(null)
    setLastStats(null)
  }

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [healthRes, statsRes] = await Promise.all([
          getHealth(),
          getStats(),
        ])
        const health = healthRes.data
        setSystemStatus({
          loaded: health.candidates_loaded,
          indexed: health.indexes_ready,
          n_candidates: health.n_candidates,
        })
        setStats(statsRes.data)

        if (statsRes.data.score_distribution) {
          setDistribution(statsRes.data.score_distribution)
        } else {
          try {
            const distRes = await getScoreDistribution()
            setDistribution(distRes.data.distribution || [])
          } catch {}
        }
      } catch (err) {
        console.error('Failed to fetch dashboard data:', err)
      } finally {
        setLoading(false)
      }
    }
    fetchData()
    const interval = setInterval(fetchData, 10000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="page-container">
      {/* Header */}
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h1 className="page-title">
            AI Talent Match Engine
            <span style={{ marginLeft: 12, fontSize: 14, background: 'rgba(99,102,241,0.1)', border: '1px solid rgba(99,102,241,0.2)', borderRadius: 6, padding: '3px 10px', fontWeight: 600, color: 'var(--brand-400)', verticalAlign: 'middle' }}>
              v1.0
            </span>
          </h1>
          <p className="page-subtitle">Intelligent candidate discovery and ranking — top 100 from 100,000 profiles</p>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          {rankResults && (
            <button
              id="dashboard-reset-btn"
              className="btn btn-secondary"
              onClick={handleReset}
              title="Clear ranking results"
            >
              <RotateCcw size={15} />
              Reset
            </button>
          )}
          <button className="btn btn-primary" onClick={() => navigate('/upload-jd')} id="dashboard-rank-btn">
            <Zap size={16} />
            Start Ranking
          </button>
        </div>
      </div>

      {/* System Status */}
      <div style={{
        background: systemStatus.indexed ? 'rgba(16,185,129,0.06)' : 'rgba(245,158,11,0.06)',
        border: `1px solid ${systemStatus.indexed ? 'rgba(16,185,129,0.2)' : 'rgba(245,158,11,0.2)'}`,
        borderRadius: 12, padding: '16px 20px', marginBottom: 28,
        display: 'flex', alignItems: 'center', gap: 16, flexWrap: 'wrap',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          {systemStatus.indexed
            ? <CheckCircle size={18} color="var(--success)" />
            : <Activity size={18} color="var(--warning)" />}
          <span style={{ fontWeight: 700, color: systemStatus.indexed ? 'var(--success)' : 'var(--warning)' }}>
            {systemStatus.indexed ? 'System Ready' : 'System Initializing...'}
          </span>
        </div>
        {systemStatus.indexed && (
          <>
            <div className="info-row"><Users size={14} /><strong>{systemStatus.n_candidates?.toLocaleString()}</strong> candidates loaded</div>
            <div className="info-row"><TrendingUp size={14} /><strong>BM25 + FAISS</strong> indexes active</div>
            <div className="info-row"><AlertTriangle size={14} /><strong>{stats?.honeypots_detected?.toLocaleString() || '?'}</strong> honeypots detected</div>
          </>
        )}
        {!systemStatus.indexed && (
          <div style={{ flex: 1 }}>
            <div className="progress-bar" style={{ maxWidth: 300 }}>
              <div className="progress-fill" style={{ width: '60%' }} />
            </div>
            <p style={{ fontSize: 12, color: 'var(--text-tertiary)', marginTop: 6 }}>
              Loading dataset and building indexes... This can take 2-5 minutes on first run.
            </p>
          </div>
        )}
      </div>

      {/* Stats Cards */}
      <DashboardCards stats={stats} />

      {/* Content Grid */}
      <div className="charts-grid">
        {/* Score Distribution */}
        {distribution.length > 0
          ? <ScoreDistributionChart data={distribution} />
          : (
            <div className="chart-card">
              <div className="chart-title">Score Distribution</div>
              <div className="chart-subtitle">Available after ranking</div>
              <div className="empty-state" style={{ padding: 60 }}>
                <div className="empty-icon"><TrendingUp size={28} /></div>
                <p style={{ color: 'var(--text-secondary)' }}>Run ranking to see score distribution</p>
                <button className="btn btn-primary btn-sm" onClick={() => navigate('/upload-jd')}>
                  <Zap size={14} /> Start Ranking
                </button>
              </div>
            </div>
          )
        }

        {/* Pipeline Overview */}
        <div className="chart-card">
          <div className="chart-title">Pipeline Architecture</div>
          <div className="chart-subtitle">7-stage intelligent ranking pipeline</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginTop: 8 }}>
            {[
              { step: '01', name: 'JD Parser', desc: 'Extract skills, weights, disqualifiers', color: '#6366f1' },
              { step: '02', name: 'Feature Extractor', desc: 'Skill match, experience, education, behavior', color: '#8b5cf6' },
              { step: '03', name: 'Semantic Matcher', desc: 'Sentence Transformers + FAISS ANN search', color: '#a855f7' },
              { step: '04', name: 'BM25 Retriever', desc: 'Keyword relevance scoring', color: '#06b6d4' },
              { step: '05', name: 'Honeypot Detector', desc: 'Fraud detection & profile validation', color: '#f43f5e' },
              { step: '06', name: 'Scoring Engine', desc: '5-factor weighted formula + penalties', color: '#10b981' },
              { step: '07', name: 'Explainer', desc: 'Rule-based human-readable reasoning', color: '#f59e0b' },
            ].map(({ step, name, desc, color }) => (
              <div key={step} style={{
                display: 'flex', alignItems: 'center', gap: 12,
                padding: '10px 14px', borderRadius: 10,
                background: 'var(--bg-elevated)', border: '1px solid var(--border)',
                transition: 'all 0.2s',
              }}>
                <div style={{
                  width: 30, height: 30, borderRadius: 8,
                  background: color, display: 'flex', alignItems: 'center', justifyContent: 'center',
                  fontSize: 11, fontWeight: 800, color: 'white', flexShrink: 0,
                }}>
                  {step}
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ fontWeight: 700, fontSize: 13 }}>{name}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-tertiary)' }}>{desc}</div>
                </div>
                <ChevronRight size={14} color="var(--text-tertiary)" />
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      {rankResults && (
        <div className="card" style={{ background: 'rgba(99,102,241,0.06)', border: '1px solid rgba(99,102,241,0.2)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <div style={{ fontWeight: 700, fontSize: 16 }}>Last Ranking Complete</div>
              <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginTop: 4 }}>
                Top 100 candidates identified · {stats?.last_run?.processing_time}s processing time
              </div>
            </div>
            <button className="btn btn-primary" onClick={() => navigate('/results')}>
              View Results <ChevronRight size={16} />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
