import React from 'react'
import { X, GitBranch, MapPin, Briefcase, GraduationCap, Star, AlertTriangle, CheckCircle, Clock, Award } from 'lucide-react'

function BreakdownBar({ label, value, color }) {
  return (
    <div className="breakdown-item">
      <div className="breakdown-label">{label}</div>
      <div className="breakdown-bar">
        <div className="breakdown-bar-fill" style={{ width: `${value}%`, background: color || 'var(--gradient-brand)' }} />
      </div>
      <div className="breakdown-score" style={{ color: value >= 70 ? 'var(--success)' : value >= 50 ? 'var(--brand-400)' : 'var(--warning)' }}>
        {value.toFixed(1)}
      </div>
    </div>
  )
}

export default function CandidateModal({ result, onClose }) {
  if (!result) return null
  const { candidate, breakdown, reasoning, rank, score, flags } = result
  const sigs = candidate?.behavioral_signals || {}
  const edu = candidate?.education || {}
  const career = candidate?.career_history || []

  const breakdownItems = [
    { label: 'Skill Match', value: breakdown?.skill_score ?? 0, color: 'var(--gradient-brand)' },
    { label: 'Experience', value: breakdown?.experience_score ?? 0, color: 'linear-gradient(90deg,#10b981,#06b6d4)' },
    { label: 'Behavioral', value: breakdown?.behavioral_score ?? 0, color: 'linear-gradient(90deg,#a855f7,#6366f1)' },
    { label: 'Career Stability', value: breakdown?.career_stability ?? 0, color: 'linear-gradient(90deg,#f59e0b,#f97316)' },
    { label: 'Education', value: breakdown?.education_score ?? 0, color: 'linear-gradient(90deg,#06b6d4,#3b82f6)' },
    { label: 'GitHub Activity', value: breakdown?.github_score ?? 0, color: 'linear-gradient(90deg,#10b981,#a855f7)' },
  ]

  return (
    <div className="modal-overlay" onClick={e => e.target === e.currentTarget && onClose()}>
      <div className="modal" role="dialog" aria-modal="true">
        {/* Header */}
        <div className="modal-header">
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 8 }}>
              <div style={{
                width: 48, height: 48, borderRadius: '50%',
                background: 'var(--gradient-brand)',
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                fontSize: 18, fontWeight: 700, color: 'white', flexShrink: 0,
              }}>
                {(result.name || 'C')[0]}
              </div>
              <div>
                <h2 style={{ fontSize: 20, fontWeight: 800, letterSpacing: '-0.3px' }}>{result.name}</h2>
                <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginTop: 4 }}>
                  <span style={{ fontSize: 12, color: 'var(--text-tertiary)', fontFamily: 'var(--font-mono)' }}>{result.candidate_id}</span>
                  <span className={`badge ${rank <= 10 ? 'badge-info' : 'badge-neutral'}`}>Rank #{rank}</span>
                  {flags?.is_honeypot && <span className="flag-honeypot">⚠ Honeypot</span>}
                </div>
              </div>
            </div>

            {/* Score */}
            <div style={{
              display: 'inline-flex', alignItems: 'center', gap: 10,
              padding: '10px 16px', borderRadius: 12,
              background: 'rgba(99,102,241,0.08)',
              border: '1px solid rgba(99,102,241,0.2)',
            }}>
              <span style={{ fontSize: 28, fontWeight: 900, fontFamily: 'var(--font-mono)', background: 'var(--gradient-brand)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
                {score.toFixed(1)}
              </span>
              <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>/100 Match Score</span>
            </div>
          </div>
          <button className="modal-close" onClick={onClose} id="modal-close-btn"><X size={16} /></button>
        </div>

        <div className="modal-body">
          {/* Quick Info */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 16, marginBottom: 24 }}>
            <div className="info-row"><MapPin size={14} /><strong>{result.location}</strong></div>
            <div className="info-row"><Briefcase size={14} /><strong>{result.years_of_experience} years exp</strong></div>
            <div className="info-row"><Clock size={14} /><strong>{sigs.notice_period_days || 0}d notice</strong></div>
            <div className="info-row"><GitBranch size={14} /><strong>GitHub {sigs.github_activity_score?.toFixed(0)}/100</strong></div>
            {sigs.open_to_work && <span className="badge badge-success"><CheckCircle size={10} /> Open to Work</span>}
          </div>

          {/* Reasoning */}
          <div className="reasoning-box" style={{ marginBottom: 24 }}>
            💡 {reasoning || 'No reasoning generated yet.'}
          </div>

          {/* Score Breakdown */}
          <h3 style={{ fontSize: 14, fontWeight: 700, marginBottom: 12, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.6px' }}>Score Breakdown</h3>
          <div className="breakdown-grid" style={{ marginBottom: 24 }}>
            {breakdownItems.map(item => (
              <BreakdownBar key={item.label} {...item} />
            ))}
          </div>

          {/* Penalties */}
          {(breakdown?.total_penalty < -1) && (
            <div style={{
              background: 'rgba(244,63,94,0.06)', border: '1px solid rgba(244,63,94,0.15)',
              borderRadius: 10, padding: '12px 16px', marginBottom: 24,
            }}>
              <div style={{ fontSize: 12, fontWeight: 700, color: 'var(--danger)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.6px' }}>
                ⚠ Penalties Applied
              </div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
                {breakdown.penalty_long_notice < -0.5 && <span className="badge badge-warning">Long Notice ({breakdown.penalty_long_notice.toFixed(1)}pts)</span>}
                {breakdown.penalty_inactive < -0.5 && <span className="badge badge-warning">Inactive ({breakdown.penalty_inactive.toFixed(1)}pts)</span>}
                {breakdown.penalty_suspicious < -0.5 && <span className="badge badge-danger">Disqualifier ({breakdown.penalty_suspicious.toFixed(1)}pts)</span>}
                {breakdown.penalty_honeypot < -0.5 && <span className="badge badge-danger">Honeypot ({breakdown.penalty_honeypot.toFixed(1)}pts)</span>}
              </div>
            </div>
          )}

          <div className="divider" />

          {/* Skills */}
          <h3 style={{ fontSize: 14, fontWeight: 700, marginBottom: 12, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.6px' }}>Skills</h3>
          <div className="skill-tags" style={{ marginBottom: 24 }}>
            {(candidate?.skills || []).map(s => (
              <span key={s} className="skill-tag">{s}</span>
            ))}
          </div>

          {/* Career History */}
          {career.length > 0 && (
            <>
              <h3 style={{ fontSize: 14, fontWeight: 700, marginBottom: 12, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.6px' }}>Career History</h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginBottom: 24 }}>
                {career.slice(0, 5).map((job, i) => (
                  <div key={i} style={{
                    padding: '12px 16px', borderRadius: 10, background: 'var(--bg-elevated)',
                    border: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                  }}>
                    <div>
                      <div style={{ fontWeight: 600, fontSize: 14 }}>{job.role}</div>
                      <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{job.company}</div>
                    </div>
                    <div style={{ fontSize: 12, color: 'var(--text-tertiary)', textAlign: 'right' }}>
                      {job.start?.slice(0,7)} – {job.end?.slice(0,7) || 'Present'}
                      <div style={{ fontWeight: 600 }}>{job.duration_years}yr{job.duration_years > 1 ? 's' : ''}</div>
                    </div>
                  </div>
                ))}
              </div>
            </>
          )}

          {/* Education & Certs */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            <div>
              <h3 style={{ fontSize: 14, fontWeight: 700, marginBottom: 10, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.6px' }}>Education</h3>
              <div style={{ padding: '12px 14px', borderRadius: 10, background: 'var(--bg-elevated)', border: '1px solid var(--border)' }}>
                <div style={{ fontWeight: 600 }}>{edu.degree} in {edu.field}</div>
                <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 4 }}>{edu.university}</div>
                <div style={{ fontSize: 11, color: 'var(--text-tertiary)', marginTop: 4 }}>Tier {edu.tier} · Class of {edu.graduation_year}</div>
              </div>
            </div>
            {(candidate?.certifications || []).length > 0 && (
              <div>
                <h3 style={{ fontSize: 14, fontWeight: 700, marginBottom: 10, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.6px' }}>Certifications</h3>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                  {candidate.certifications.slice(0, 4).map((c, i) => (
                    <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 12 }}>
                      <Award size={12} color="var(--brand-400)" />
                      <span>{c}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Behavioral Signals */}
          <div className="divider" />
          <h3 style={{ fontSize: 14, fontWeight: 700, marginBottom: 12, color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.6px' }}>Behavioral Signals</h3>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 10 }}>
            {[
              { label: 'Profile Views', value: sigs.profile_views?.toLocaleString() },
              { label: 'Applications', value: sigs.applications_submitted },
              { label: 'Recruiter Response', value: `${((sigs.recruiter_response_rate||0)*100).toFixed(0)}%` },
              { label: 'Interview Rate', value: `${((sigs.interview_completion_rate||0)*100).toFixed(0)}%` },
              { label: 'Offer Accept Rate', value: `${((sigs.offer_acceptance_rate||0)*100).toFixed(0)}%` },
              { label: 'Profile Complete', value: `${((sigs.profile_completeness_score||0)*100).toFixed(0)}%` },
              { label: 'Last Active', value: sigs.last_active_date },
              { label: 'Endorsements', value: sigs.endorsements },
              { label: 'Recruiter Saves', value: sigs.recruiter_saves },
            ].map(({ label, value }) => (
              <div key={label} style={{ padding: '10px 12px', borderRadius: 8, background: 'var(--bg-elevated)', border: '1px solid var(--border)' }}>
                <div style={{ fontSize: 10, fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.5px', color: 'var(--text-tertiary)', marginBottom: 4 }}>{label}</div>
                <div style={{ fontWeight: 700, fontSize: 15, fontFamily: 'var(--font-mono)' }}>{value ?? '—'}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
