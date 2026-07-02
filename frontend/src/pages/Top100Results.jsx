import React, { useState } from 'react'
import { Download, Trophy, RefreshCw, AlertCircle } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useApp } from '../App'
import CandidateTable from '../components/CandidateTable'
import { exportCSV } from '../api'
import api from '../api'

export default function Top100Results() {
  const { rankResults, lastStats, isRanking } = useApp()
  const navigate = useNavigate()
  const [exporting, setExporting] = useState(false)
  const [exportError, setExportError] = useState(null)

  const handleExport = async () => {
    setExporting(true)
    setExportError(null)
    try {
      // Check backend has results even if in-memory state was lost
      const res = await api.get('/results', { params: { page: 1, page_size: 1 } })
      if (!res.data.total) {
        setExportError('No ranking results to export. Please run the ranking pipeline first.')
        return
      }
      await exportCSV()
    } catch (err) {
      console.error('Export failed:', err)
      setExportError(err?.response?.data?.detail || err.message || 'Export failed. Please try again.')
    } finally {
      setExporting(false)
    }
  }

  return (
    <div className="page-container">
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h1 className="page-title" style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <Trophy size={28} color="var(--brand-400)" />
            Top 100 Candidates
          </h1>
          <p className="page-subtitle">
            {rankResults
              ? `${rankResults.length} candidates ranked · ${lastStats?.processing_time}s processing · ${lastStats?.honeypots_in_top100 || 0} honeypots detected`
              : 'Run the ranking pipeline to see results'}
          </p>
        </div>
        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          {exportError && (
            <span style={{ fontSize: 12, color: 'var(--danger)', display: 'flex', alignItems: 'center', gap: 6 }}>
              <AlertCircle size={13} />{exportError}
            </span>
          )}
          <button className="btn btn-secondary" onClick={handleExport} disabled={exporting} id="export-csv-btn">
            {exporting ? (
              <>
                <RefreshCw size={15} style={{ animation: 'spin 1s linear infinite' }} />
                Exporting...
              </>
            ) : (
              <>
                <Download size={15} />
                Export CSV
              </>
            )}
          </button>
          <button className="btn btn-primary" onClick={() => navigate('/upload-jd')} id="rerank-btn">
            <RefreshCw size={15} />
            Re-Rank
          </button>
        </div>
      </div>

      {/* Quick Stats Strip */}
      {lastStats && (
        <div style={{ display: 'flex', gap: 12, marginBottom: 24, flexWrap: 'wrap' }}>
          {[
            { label: 'Top Score', value: `${lastStats.top_score}/100`, color: 'var(--brand-400)' },
            { label: 'Avg Score', value: `${lastStats.avg_score}/100`, color: 'var(--success)' },
            { label: 'Processing', value: `${lastStats.processing_time}s`, color: 'var(--accent-cyan)' },
            { label: 'Honeypots (top 100)', value: lastStats.honeypots_in_top100, color: 'var(--danger)' },
          ].map(({ label, value, color }) => (
            <div key={label} style={{
              padding: '10px 16px', borderRadius: 10,
              background: 'var(--bg-card)', border: '1px solid var(--border)',
              display: 'flex', alignItems: 'center', gap: 10,
            }}>
              <span style={{ fontSize: 12, color: 'var(--text-tertiary)' }}>{label}</span>
              <span style={{ fontWeight: 800, fontFamily: 'var(--font-mono)', color }}>{value}</span>
            </div>
          ))}
        </div>
      )}

      <CandidateTable results={rankResults} loading={isRanking} />
    </div>
  )
}
