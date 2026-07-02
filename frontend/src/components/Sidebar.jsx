import React from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, Upload, Trophy, BarChart2, FileText,
  Settings, Zap, Sun, Moon, Activity, Database
} from 'lucide-react'
import { useApp } from '../App'

const navItems = [
  { to: '/dashboard',  icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/upload-jd',  icon: Upload,          label: 'Upload JD' },
  { to: '/uploads',    icon: Database,         label: 'Uploads' },
  { to: '/results',    icon: Trophy,           label: 'Top 100 Results' },
  { to: '/analytics',  icon: BarChart2,        label: 'Analytics' },
  { to: '/reports',    icon: FileText,          label: 'Reports' },
  { to: '/settings',   icon: Settings,          label: 'Settings' },
]

export default function Sidebar() {
  const { theme, toggleTheme, rankResults, systemStatus } = useApp()

  return (
    <nav className="sidebar">
      {/* Logo */}
      <div className="sidebar-logo">
        <div className="sidebar-logo-icon">
          <Zap size={18} color="white" />
        </div>
        <div>
          <div className="sidebar-logo-text">TalentMatch AI</div>
          <div className="sidebar-logo-sub">Redrob AI</div>
        </div>
      </div>

      {/* System Status Pill */}
      <div style={{ padding: '12px 20px' }}>
        <div style={{
          display: 'flex', alignItems: 'center', gap: 8,
          padding: '8px 12px', borderRadius: 8,
          background: systemStatus.indexed
            ? 'rgba(16,185,129,0.08)'
            : 'rgba(245,158,11,0.08)',
          border: `1px solid ${systemStatus.indexed ? 'rgba(16,185,129,0.2)' : 'rgba(245,158,11,0.2)'}`,
          fontSize: 12, fontWeight: 600,
          color: systemStatus.indexed ? 'var(--success)' : 'var(--warning)',
        }}>
          <Activity size={12} />
          {systemStatus.indexed
            ? `${systemStatus.n_candidates?.toLocaleString() || '?'} candidates ready`
            : 'System loading...'}
        </div>
      </div>

      {/* Nav Items */}
      <div className="sidebar-nav">
        <div className="sidebar-section-label">Navigation</div>
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}
          >
            <Icon className="nav-icon" />
            {label}
            {label === 'Top 100 Results' && rankResults && (
              <span className="nav-badge">100</span>
            )}
          </NavLink>
        ))}
      </div>

      {/* Footer */}
      <div className="sidebar-footer">
        <button className="theme-toggle" onClick={toggleTheme} id="theme-toggle-btn">
          {theme === 'dark' ? <Sun size={14} /> : <Moon size={14} />}
          {theme === 'dark' ? 'Light Mode' : 'Dark Mode'}
        </button>
      </div>
    </nav>
  )
}
