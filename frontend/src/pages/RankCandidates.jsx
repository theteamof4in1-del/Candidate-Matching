import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Zap, CheckCircle, AlertCircle, Sliders } from 'lucide-react'
import { useApp } from '../App'
import { rankCandidates } from '../api'

const DEFAULT_WEIGHTS = { skill: 0.40, experience: 0.25, behavioral: 0.20, career_stability: 0.10, education: 0.05 }

export default function RankCandidates() {
  const { setRankResults, setIsRanking, isRanking, setLastStats } = useApp()
  const navigate = useNavigate()
  const [jdText, setJdText] = useState('')
  const [weights, setWeights] = useState(DEFAULT_WEIGHTS)
  const [showWeights, setShowWeights] = useState(false)
  const [progress, setProgress] = useState(0)
  const [statusMsg, setStatusMsg] = useState('')
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(false)

  const totalWeight = Object.values(weights).reduce((a,b) => a+b, 0)
  const weightsValid = Math.abs(totalWeight - 1.0) < 0.01

  const handleRank = async () => {
    setError(null)
    setSuccess(false)
    setIsRanking(true)
    setProgress(10)
    setStatusMsg('Parsing job description...')

    // Simulate progress updates
    const progressSteps = [
      { pct: 20, msg: 'Computing BM25 keyword scores...' },
      { pct: 40, msg: 'Running semantic FAISS search...' },
      { pct: 60, msg: 'Detecting honeypots and suspicious profiles...' },
      { pct: 75, msg: 'Applying scoring formula...' },
      { pct: 90, msg: 'Generating explanations...' },
    ]
    let stepIdx = 0
    const interval = setInterval(() => {
      if (stepIdx < progressSteps.length) {
        setProgress(progressSteps[stepIdx].pct)
        setStatusMsg(progressSteps[stepIdx].msg)
        stepIdx++
      }
    }, 15000)

    try {
      const payload = {
        use_default_jd: false,
        jd_text: jdText.trim() || null,
        custom_weights: weightsValid ? weights : null,
        top_n: 100,
      }
      const res = await rankCandidates(payload)
      clearInterval(interval)
      setProgress(100)
      setStatusMsg('Ranking complete!')

      const results = res.data.results
      setRankResults(results)
      setLastStats(res.data.stats)
      setSuccess(true)

      setTimeout(() => navigate('/results'), 1500)
    } catch (err) {
      clearInterval(interval)
      setError(err.response?.data?.detail || err.message || 'Ranking failed. Please try again.')
      setProgress(0)
      setStatusMsg('')
    } finally {
      setIsRanking(false)
    }
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">Upload JD & Rank Candidates</h1>
        <p className="page-subtitle">Paste your job description and configure scoring weights, then launch the AI ranking pipeline</p>
      </div>

      <div style={{ maxWidth: 800, margin: '0 auto' }}>
        {/* JD Input */}
        <div className="card" style={{ marginBottom: 20 }}>
          <h2 style={{ fontSize: 16, fontWeight: 700, marginBottom: 16 }}>Job Description</h2>
          <textarea
            id="custom-jd-textarea"
            className="jd-textarea"
            placeholder="Paste your job description here...&#10;&#10;Include: role, responsibilities, required skills, years of experience, preferred skills, disqualifiers"
            value={jdText}
            onChange={e => setJdText(e.target.value)}
            rows={14}
          />
        </div>

        {/* Scoring Weights */}
        <div className="card" style={{ marginBottom: 20 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
            <h2 style={{ fontSize: 16, fontWeight: 700 }}>Scoring Weights</h2>
            <button className="btn btn-ghost btn-sm" onClick={() => setShowWeights(w => !w)} id="toggle-weights-btn">
              <Sliders size={14} />
              {showWeights ? 'Hide' : 'Customize'}
            </button>
          </div>

          {!showWeights ? (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
              {Object.entries(weights).map(([k, v]) => (
                <div key={k} style={{ padding: '8px 14px', borderRadius: 8, background: 'var(--bg-elevated)', border: '1px solid var(--border)', fontSize: 13 }}>
                  <span style={{ color: 'var(--text-secondary)', textTransform: 'capitalize' }}>{k.replace('_', ' ')}: </span>
                  <span style={{ fontWeight: 700, color: 'var(--brand-400)' }}>{(v * 100).toFixed(0)}%</span>
                </div>
              ))}
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
              {Object.entries(weights).map(([key, val]) => (
                <div key={key}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                    <label style={{ fontSize: 14, fontWeight: 600, textTransform: 'capitalize' }}>
                      {key.replace('_', ' ')}
                    </label>
                    <span style={{ fontWeight: 700, color: 'var(--brand-400)', fontFamily: 'var(--font-mono)' }}>
                      {(val * 100).toFixed(0)}%
                    </span>
                  </div>
                  <input
                    id={`weight-${key}`}
                    type="range" min="0" max="0.8" step="0.01"
                    value={val}
                    onChange={e => setWeights(w => ({ ...w, [key]: parseFloat(e.target.value) }))}
                    style={{ width: '100%', accentColor: 'var(--brand-500)' }}
                  />
                </div>
              ))}
              {!weightsValid && (
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13, color: 'var(--warning)' }}>
                  <AlertCircle size={14} />
                  Weights must sum to 100% (currently {(totalWeight * 100).toFixed(0)}%)
                </div>
              )}
              <button className="btn btn-ghost btn-sm" style={{ alignSelf: 'flex-start' }} onClick={() => setWeights(DEFAULT_WEIGHTS)}>
                Reset to Default
              </button>
            </div>
          )}
        </div>

        {/* Progress / Status */}
        {isRanking && (
          <div className="card" style={{ marginBottom: 20, background: 'rgba(99,102,241,0.06)', border: '1px solid rgba(99,102,241,0.2)' }}>
            <div style={{ fontWeight: 700, marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8 }}>
              <div className="spinner" style={{ width: 18, height: 18, borderWidth: 2 }} />
              Ranking in Progress...
            </div>
            <div className="progress-bar" style={{ marginBottom: 8 }}>
              <div className="progress-fill" style={{ width: `${progress}%` }} />
            </div>
            <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{statusMsg}</div>
            <div style={{ fontSize: 12, color: 'var(--text-tertiary)', marginTop: 8 }}>
              Processing 100,000 candidates — please wait (up to 5 minutes)
            </div>
          </div>
        )}

        {success && (
          <div className="card" style={{ marginBottom: 20, background: 'rgba(16,185,129,0.06)', border: '1px solid rgba(16,185,129,0.2)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, fontWeight: 700, color: 'var(--success)' }}>
              <CheckCircle size={18} />
              Ranking complete! Redirecting to results...
            </div>
          </div>
        )}

        {error && (
          <div className="card" style={{ marginBottom: 20, background: 'rgba(244,63,94,0.06)', border: '1px solid rgba(244,63,94,0.2)' }}>
            <div style={{ display: 'flex', alignItems: 'flex-start', gap: 10, color: 'var(--danger)' }}>
              <AlertCircle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <div style={{ fontWeight: 700 }}>Ranking Failed</div>
                <div style={{ fontSize: 13, marginTop: 4 }}>{error}</div>
              </div>
            </div>
          </div>
        )}

        {/* Launch Button */}
        <button
          id="start-ranking-btn"
          className={`btn btn-primary btn-lg ${isRanking ? 'btn-loading' : ''}`}
          onClick={handleRank}
          disabled={isRanking || !weightsValid}
          style={{ width: '100%', justifyContent: 'center' }}
        >
          {!isRanking && <Zap size={20} />}
          {isRanking ? 'Ranking in Progress...' : 'Launch AI Ranking Pipeline'}
        </button>

        <p style={{ fontSize: 12, color: 'var(--text-tertiary)', textAlign: 'center', marginTop: 12 }}>
          Runtime ≤ 5 minutes · CPU only · No external API calls · 100k candidates
        </p>
      </div>
    </div>
  )
}
