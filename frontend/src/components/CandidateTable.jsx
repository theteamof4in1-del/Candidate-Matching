import React, { useState } from 'react'
import { Eye, Info, ChevronUp, ChevronDown, ChevronsUpDown, AlertTriangle, Clock } from 'lucide-react'
import CandidateModal from './CandidateModal'

function ScoreBar({ value, max = 100 }) {
  const pct = Math.min((value / max) * 100, 100)
  const cls = pct >= 70 ? 'score-excellent' : pct >= 50 ? 'score-good' : pct >= 30 ? 'score-average' : 'score-poor'
  return (
    <div className="score-bar-container">
      <div className="score-bar" style={{ flex: 1, minWidth: 60 }}>
        <div className={`score-bar-fill ${cls}`} style={{ width: `${pct}%` }} />
      </div>
      <span className="score-value" style={{ color: pct >= 70 ? 'var(--brand-400)' : pct >= 50 ? 'var(--success)' : 'var(--warning)' }}>
        {value.toFixed(1)}
      </span>
    </div>
  )
}

function RankBadge({ rank }) {
  const cls = rank === 1 ? 'rank-1' : rank === 2 ? 'rank-2' : rank === 3 ? 'rank-3' : 'rank-top'
  return <div className={`rank-badge ${cls}`}>#{rank}</div>
}

function SkillTags({ skills, matchSkills = [] }) {
  const matchSet = new Set(matchSkills.map(s => s.toLowerCase()))
  const shown = skills.slice(0, 5)
  const extra = skills.length - shown.length
  return (
    <div className="skill-tags">
      {shown.map(s => (
        <span key={s} className={`skill-tag ${matchSet.has(s.toLowerCase()) ? 'match' : ''}`}>{s}</span>
      ))}
      {extra > 0 && <span className="skill-tag" style={{ background: 'var(--bg-elevated)', color: 'var(--text-tertiary)', border: '1px solid var(--border)' }}>+{extra}</span>}
    </div>
  )
}

function SortIcon({ col, sortCol, sortDir }) {
  if (sortCol !== col) return <ChevronsUpDown size={12} style={{ opacity: 0.4 }} />
  return sortDir === 'asc' ? <ChevronUp size={12} /> : <ChevronDown size={12} />
}

const REQUIRED_SKILLS = [
  'Embeddings','Retrieval systems','Ranking systems','LLMs','Fine tuning',
  'Python','Vector databases','NDCG','MAP','MRR','A/B testing'
]

export default function CandidateTable({ results, loading }) {
  const [search, setSearch] = useState('')
  const [sortCol, setSortCol] = useState('rank')
  const [sortDir, setSortDir] = useState('asc')
  const [minScore, setMinScore] = useState(0)
  const [selected, setSelected] = useState(null)
  const [page, setPage] = useState(1)
  const PAGE_SIZE = 25

  const handleSort = (col) => {
    if (sortCol === col) setSortDir(d => d === 'asc' ? 'desc' : 'asc')
    else { setSortCol(col); setSortDir('desc') }
  }

  const filtered = (results || []).filter(r => {
    const q = search.toLowerCase()
    const matchSearch = !q ||
      r.candidate_id.toLowerCase().includes(q) ||
      r.name.toLowerCase().includes(q) ||
      r.skills.join(' ').toLowerCase().includes(q)
    return matchSearch && r.score >= minScore
  })

  const sorted = [...filtered].sort((a, b) => {
    let av = sortCol === 'rank' ? a.rank : sortCol === 'score' ? a.score : sortCol === 'yoe' ? a.years_of_experience : a.rank
    let bv = sortCol === 'rank' ? b.rank : sortCol === 'score' ? b.score : sortCol === 'yoe' ? b.years_of_experience : b.rank
    return sortDir === 'asc' ? av - bv : bv - av
  })

  const totalPages = Math.ceil(sorted.length / PAGE_SIZE)
  const paged = sorted.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)

  if (loading) {
    return (
      <div className="table-container">
        <div className="loading-screen">
          <div className="spinner" />
          <p style={{ color: 'var(--text-secondary)' }}>Loading results...</p>
        </div>
      </div>
    )
  }

  if (!results || results.length === 0) {
    return (
      <div className="table-container">
        <div className="empty-state">
          <div className="empty-icon"><Trophy size={28} /></div>
          <h3 style={{ fontSize: 18, fontWeight: 700 }}>No results yet</h3>
          <p style={{ color: 'var(--text-secondary)', maxWidth: 360 }}>
            Go to "Upload JD" and click "Start Ranking" to discover your top 100 candidates.
          </p>
        </div>
      </div>
    )
  }

  return (
    <>
      <div className="table-container">
        {/* Toolbar */}
        <div className="table-toolbar">
          <input
            id="candidate-search"
            className="search-input"
            placeholder="Search by name, ID, or skill..."
            value={search}
            onChange={e => { setSearch(e.target.value); setPage(1) }}
          />
          <select
            className="select-input"
            value={minScore}
            onChange={e => { setMinScore(Number(e.target.value)); setPage(1) }}
            id="min-score-filter"
          >
            <option value={0}>All Scores</option>
            <option value={50}>Score ≥ 50</option>
            <option value={60}>Score ≥ 60</option>
            <option value={70}>Score ≥ 70</option>
            <option value={80}>Score ≥ 80</option>
          </select>
          <span style={{ color: 'var(--text-tertiary)', fontSize: 13, marginLeft: 'auto' }}>
            {filtered.length} candidates
          </span>
        </div>

        {/* Table */}
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th onClick={() => handleSort('rank')} style={{ width: 60 }}>
                  <span style={{ display:'flex', alignItems:'center', gap:4 }}>Rank <SortIcon col="rank" sortCol={sortCol} sortDir={sortDir} /></span>
                </th>
                <th>Candidate</th>
                <th onClick={() => handleSort('score')}>
                  <span style={{ display:'flex', alignItems:'center', gap:4 }}>Match Score <SortIcon col="score" sortCol={sortCol} sortDir={sortDir} /></span>
                </th>
                <th>Skills</th>
                <th onClick={() => handleSort('yoe')}>
                  <span style={{ display:'flex', alignItems:'center', gap:4 }}>YoE <SortIcon col="yoe" sortCol={sortCol} sortDir={sortDir} /></span>
                </th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {paged.map((r, i) => (
                <tr key={r.candidate_id} className="animate-row" style={{ animationDelay: `${i * 20}ms` }}>
                  <td><RankBadge rank={r.rank} /></td>
                  <td>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
                      <span style={{ fontWeight: 600, fontSize: 14 }}>{r.name}</span>
                      <span style={{ fontSize: 11, color: 'var(--text-tertiary)', fontFamily: 'var(--font-mono)' }}>{r.candidate_id}</span>
                      <span style={{ fontSize: 11, color: 'var(--text-secondary)' }}>📍 {r.location}</span>
                    </div>
                  </td>
                  <td style={{ minWidth: 180 }}>
                    <ScoreBar value={r.score} />
                  </td>
                  <td style={{ minWidth: 220 }}>
                    <SkillTags skills={r.top_skills || r.skills} matchSkills={REQUIRED_SKILLS} />
                  </td>
                  <td>
                    <span style={{ fontWeight: 600, fontSize: 14 }}>{r.years_of_experience}y</span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
                      {r.open_to_work && <span className="badge badge-success">Open to work</span>}
                      {r.flags?.is_honeypot && <span className="flag-honeypot">⚠ Honeypot</span>}
                      {r.flags?.is_inactive && !r.flags?.is_honeypot && <span className="flag-inactive">Inactive</span>}
                      {r.flags?.has_long_notice && <span className="badge badge-warning"><Clock size={10} />{r.notice_period_days}d notice</span>}
                    </div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: 6 }}>
                      <button className="btn btn-ghost btn-sm" onClick={() => setSelected(r)} id={`view-${r.candidate_id}`} title="View Profile">
                        <Eye size={14} /> View
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8, padding: '16px 24px', borderTop: '1px solid var(--border)' }}>
            <button className="btn btn-ghost btn-sm" onClick={() => setPage(p => Math.max(1, p-1))} disabled={page === 1}>Prev</button>
            {Array.from({ length: totalPages }, (_, i) => i+1).map(p => (
              <button key={p} className={`btn btn-sm ${p === page ? 'btn-primary' : 'btn-ghost'}`} onClick={() => setPage(p)}>{p}</button>
            ))}
            <button className="btn btn-ghost btn-sm" onClick={() => setPage(p => Math.min(totalPages, p+1))} disabled={page === totalPages}>Next</button>
          </div>
        )}
      </div>

      {/* Profile Modal */}
      {selected && <CandidateModal result={selected} onClose={() => setSelected(null)} />}
    </>
  )
}

// Needed for empty state icon
function Trophy({ size }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2}>
      <path d="M6 9H4.5a2.5 2.5 0 010-5H6" /><path d="M18 9h1.5a2.5 2.5 0 000-5H18" />
      <path d="M4 22h16" /><path d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22" />
      <path d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22" />
      <path d="M18 2H6v7a6 6 0 0012 0V2z" />
    </svg>
  )
}
