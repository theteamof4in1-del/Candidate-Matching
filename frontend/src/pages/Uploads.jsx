import React, { useState } from 'react'
import { Upload, CheckCircle, AlertTriangle, Database, RefreshCw, ArrowRight, Zap } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useApp } from '../App'
import { uploadDataset } from '../api'

const PROGRESS_STEPS = [
  { pct: 15, msg: 'Reading and parsing file...' },
  { pct: 30, msg: 'Validating candidate records...' },
  { pct: 45, msg: 'Saving dataset to disk...' },
  { pct: 58, msg: 'Building BM25 keyword index...' },
  { pct: 72, msg: 'Loading semantic model (all-MiniLM-L6-v2)...' },
  { pct: 85, msg: 'Building FAISS vector index...' },
  { pct: 93, msg: 'Computing honeypot detection scores...' },
]

export default function Uploads() {
  const { setSystemStatus } = useApp()
  const navigate = useNavigate()
  const [file, setFile] = useState(null)
  const [dragging, setDragging] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [progressMsg, setProgressMsg] = useState('')
  const [status, setStatus] = useState(null) // { type: 'success' | 'error', message, n_candidates }

  const handleFileChange = (e) => {
    const selected = e.target.files[0]
    if (selected) { setFile(selected); setStatus(null) }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragging(false)
    const dropped = e.dataTransfer.files[0]
    if (dropped && (dropped.name.endsWith('.json') || dropped.name.endsWith('.jsonl'))) {
      setFile(dropped)
      setStatus(null)
    }
  }

  const handleUpload = async () => {
    if (!file) return
    setUploading(true)
    setStatus(null)
    setProgress(5)
    setProgressMsg('Uploading file to server...')

    // Animate progress during the long re-index operation
    let stepIdx = 0
    const interval = setInterval(() => {
      if (stepIdx < PROGRESS_STEPS.length) {
        setProgress(PROGRESS_STEPS[stepIdx].pct)
        setProgressMsg(PROGRESS_STEPS[stepIdx].msg)
        stepIdx++
      }
    }, 18000) // ~18s per step, total ~2.1 min

    try {
      const res = await uploadDataset(file)
      clearInterval(interval)
      setProgress(100)
      setProgressMsg('Indexing complete!')
      setStatus({
        type: 'success',
        message: res.data.message || 'Dataset uploaded and indexed successfully.',
        n_candidates: res.data.n_candidates,
      })
      setSystemStatus({
        loaded: true,
        indexed: true,
        n_candidates: res.data.n_candidates,
      })
      setFile(null)
    } catch (err) {
      clearInterval(interval)
      setProgress(0)
      setProgressMsg('')
      setStatus({
        type: 'error',
        message: err.response?.data?.detail || err.message || 'Failed to upload dataset.',
      })
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <h1 className="page-title">Dataset Uploads</h1>
        <p className="page-subtitle">Upload a custom candidate dataset to replace the active pool and rebuild all indexes</p>
      </div>

      {/* Upload Card */}
      <div className="card" style={{ maxWidth: 720, marginBottom: 24 }}>
        <h2 style={{ fontSize: 16, fontWeight: 700, marginBottom: 8, display: 'flex', alignItems: 'center', gap: 8 }}>
          <Upload size={18} color="var(--brand-400)" />
          Candidate Dataset Upload
        </h2>
        <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 20 }}>
          Supported: <code>.json</code> (array) or <code>.jsonl</code> (one record per line).
          Each record must contain a <code>candidate_id</code> field.&nbsp;
          <strong style={{ color: 'var(--warning)' }}>Re-indexing 100k candidates takes 2–5 minutes.</strong>
        </p>

        {/* Drop Zone */}
        <div
          onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          style={{
            border: `2px dashed ${dragging ? 'var(--brand-400)' : 'var(--border)'}`,
            borderRadius: 12,
            padding: '36px 24px',
            textAlign: 'center',
            background: dragging ? 'rgba(99,102,241,0.05)' : 'var(--bg-elevated)',
            marginBottom: 16,
            cursor: uploading ? 'not-allowed' : 'pointer',
            position: 'relative',
            transition: 'all 0.2s',
            opacity: uploading ? 0.6 : 1,
          }}
        >
          {!uploading && (
            <input
              id="dataset-file-input"
              type="file"
              accept=".json,.jsonl"
              onChange={handleFileChange}
              style={{ position: 'absolute', top: 0, left: 0, width: '100%', height: '100%', opacity: 0, cursor: 'pointer' }}
            />
          )}
          <Upload size={36} style={{ color: dragging ? 'var(--brand-400)' : 'var(--text-tertiary)', marginBottom: 10 }} />
          {file ? (
            <div>
              <div style={{ fontWeight: 700, fontSize: 15, color: 'var(--brand-400)' }}>{file.name}</div>
              <div style={{ fontSize: 12, color: 'var(--text-tertiary)', marginTop: 4 }}>
                {(file.size / 1024 / 1024).toFixed(2)} MB · {uploading ? 'Processing...' : 'Click to change'}
              </div>
            </div>
          ) : (
            <div>
              <div style={{ fontWeight: 700, fontSize: 15 }}>Click or drag to select file</div>
              <div style={{ fontSize: 12, color: 'var(--text-tertiary)', marginTop: 4 }}>
                Accepts <strong>candidates.json</strong> or <strong>candidates.jsonl</strong>
              </div>
            </div>
          )}
        </div>

        {/* Progress Bar (shown while uploading) */}
        {uploading && (
          <div style={{
            background: 'rgba(99,102,241,0.06)',
            border: '1px solid rgba(99,102,241,0.2)',
            borderRadius: 10,
            padding: '16px',
            marginBottom: 16,
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 10, fontWeight: 700 }}>
              <div className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }} />
              Uploading &amp; Re-indexing...
            </div>
            <div className="progress-bar" style={{ marginBottom: 8 }}>
              <div className="progress-fill" style={{ width: `${progress}%`, transition: 'width 1.5s ease' }} />
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{progressMsg}</span>
              <span style={{ fontSize: 12, fontWeight: 700, fontFamily: 'var(--font-mono)', color: 'var(--brand-400)' }}>{progress}%</span>
            </div>
            <div style={{ fontSize: 11, color: 'var(--text-tertiary)', marginTop: 6 }}>
              Building BM25 + FAISS indexes for 100k candidates — please keep this tab open
            </div>
          </div>
        )}

        {/* Status Message */}
        {status && (
          <div style={{
            background: status.type === 'success' ? 'rgba(16,185,129,0.06)' : 'rgba(244,63,94,0.06)',
            border: `1px solid ${status.type === 'success' ? 'rgba(16,185,129,0.2)' : 'rgba(244,63,94,0.2)'}`,
            borderRadius: 8, padding: '14px 16px', marginBottom: 16,
            display: 'flex', alignItems: 'flex-start', gap: 10, fontSize: 13,
            color: status.type === 'success' ? 'var(--success)' : 'var(--danger)',
          }}>
            {status.type === 'success'
              ? <CheckCircle size={16} style={{ flexShrink: 0, marginTop: 1 }} />
              : <AlertTriangle size={16} style={{ flexShrink: 0, marginTop: 1 }} />}
            <div style={{ flex: 1 }}>
              <div style={{ fontWeight: 600 }}>{status.message}</div>
              {status.n_candidates && (
                <div style={{ fontSize: 12, marginTop: 3, color: 'var(--text-secondary)' }}>
                  {status.n_candidates.toLocaleString()} candidates indexed and ready for ranking
                </div>
              )}
            </div>
          </div>
        )}

        {/* Post-upload CTA */}
        {status?.type === 'success' && (
          <div style={{
            background: 'rgba(99,102,241,0.06)',
            border: '1px solid rgba(99,102,241,0.2)',
            borderRadius: 10, padding: '14px 16px', marginBottom: 16,
            display: 'flex', alignItems: 'center', justifyContent: 'space-between',
          }}>
            <div>
              <div style={{ fontWeight: 700, fontSize: 14 }}>Ready to rank!</div>
              <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 2 }}>
                Go to Upload JD to run the AI ranking pipeline
              </div>
            </div>
            <button className="btn btn-primary" onClick={() => navigate('/upload-jd')} id="go-rank-btn">
              <Zap size={14} />
              Rank Candidates
              <ArrowRight size={14} />
            </button>
          </div>
        )}

        {/* Action Buttons */}
        <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
          <button
            id="upload-dataset-btn"
            className={`btn btn-primary ${uploading ? 'btn-loading' : ''}`}
            onClick={handleUpload}
            disabled={!file || uploading}
          >
            {uploading
              ? <><RefreshCw size={15} style={{ animation: 'spin 1s linear infinite' }} /> Processing &amp; Re-indexing...</>
              : <><Upload size={15} /> Upload and Index Dataset</>
            }
          </button>
          {file && !uploading && (
            <button className="btn btn-secondary" onClick={() => { setFile(null); setStatus(null) }}>
              Clear
            </button>
          )}
        </div>
      </div>

      {/* Format Reference Card */}
      <div className="card" style={{ maxWidth: 720 }}>
        <h2 style={{ fontSize: 16, fontWeight: 700, marginBottom: 14, display: 'flex', alignItems: 'center', gap: 8 }}>
          <Database size={17} color="var(--brand-400)" />
          Expected Format
        </h2>

        <div style={{ marginBottom: 16 }}>
          <div style={{ fontSize: 12, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.6px', color: 'var(--text-tertiary)', marginBottom: 8 }}>
            JSONL — one JSON object per line
          </div>
          <div style={{
            background: 'var(--bg-elevated)', borderRadius: 10, padding: '14px 16px',
            fontFamily: 'var(--font-mono)', fontSize: 12, lineHeight: 1.7,
            border: '1px solid var(--border)', overflowX: 'auto',
          }}>
            <span style={{ color: 'var(--text-tertiary)' }}>{'{'}</span>{' '}
            <span style={{ color: 'var(--brand-400)' }}>"candidate_id"</span>: <span style={{ color: 'var(--success)' }}>"CAND_001"</span>,{' '}
            <span style={{ color: 'var(--brand-400)' }}>"name"</span>: <span style={{ color: 'var(--success)' }}>"Jane Doe"</span>,{' '}
            <span style={{ color: 'var(--brand-400)' }}>"years_of_experience"</span>: <span style={{ color: 'var(--warning)' }}>7</span>,{' '}
            <span style={{ color: 'var(--brand-400)' }}>"skills"</span>: [<span style={{ color: 'var(--success)' }}>"Python"</span>, <span style={{ color: 'var(--success)' }}>"LLMs"</span>]{' '}
            <span style={{ color: 'var(--text-tertiary)' }}>{'}'}</span>
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          {[
            { field: 'candidate_id', req: 'Required', desc: 'Unique identifier string' },
            { field: 'name', req: 'Required', desc: 'Full name' },
            { field: 'years_of_experience', req: 'Required', desc: 'Number (int or float)' },
            { field: 'skills', req: 'Required', desc: 'Array of strings or objects with a "name" field' },
            { field: 'career_history', req: 'Optional', desc: 'Array of jobs: { role, company, start_date, end_date }' },
            { field: 'education', req: 'Optional', desc: 'Object: { degree, university, tier }' },
            { field: 'behavioral_signals / redrob_signals', req: 'Optional', desc: 'Engagement metrics, GitHub score, notice period, etc.' },
          ].map(({ field, req, desc }) => (
            <div key={field} style={{
              display: 'flex', gap: 12, alignItems: 'flex-start',
              padding: '9px 14px', borderRadius: 8,
              background: 'var(--bg-elevated)', border: '1px solid var(--border)',
            }}>
              <code style={{ fontSize: 12, color: 'var(--brand-400)', flexShrink: 0, minWidth: 220 }}>{field}</code>
              <span style={{
                fontSize: 11, fontWeight: 700, padding: '1px 8px', borderRadius: 20, flexShrink: 0,
                background: req === 'Required' ? 'rgba(99,102,241,0.12)' : 'rgba(100,116,139,0.12)',
                color: req === 'Required' ? 'var(--brand-400)' : 'var(--text-tertiary)',
              }}>{req}</span>
              <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{desc}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
