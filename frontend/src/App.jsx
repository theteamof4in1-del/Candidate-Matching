import React, { createContext, useContext, useState, useEffect } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import Sidebar from './components/Sidebar'
import Dashboard from './pages/Dashboard'
import RankCandidates from './pages/RankCandidates'
import Top100Results from './pages/Top100Results'
import Analytics from './pages/Analytics'
import Reports from './pages/Reports'
import Settings from './pages/Settings'
import Uploads from './pages/Uploads'

// ─── App Context ──────────────────────────────────────────────────────────────
export const AppContext = createContext(null)

export function useApp() {
  return useContext(AppContext)
}

export default function App() {
  const [theme, setTheme] = useState(() => localStorage.getItem('theme') || 'dark')
  const [rankResults, setRankResults] = useState(null)
  const [isRanking, setIsRanking] = useState(false)
  const [lastStats, setLastStats] = useState(null)
  const [systemStatus, setSystemStatus] = useState({ loaded: false, indexed: false, n_candidates: 0 })

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme)
    localStorage.setItem('theme', theme)
  }, [theme])

  const toggleTheme = () => setTheme(t => t === 'dark' ? 'light' : 'dark')

  const ctx = {
    theme, toggleTheme,
    rankResults, setRankResults,
    isRanking, setIsRanking,
    lastStats, setLastStats,
    systemStatus, setSystemStatus,
  }

  return (
    <AppContext.Provider value={ctx}>
      <div className="app-layout">
        <Sidebar />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/upload-jd" element={<RankCandidates />} />
            <Route path="/rank" element={<RankCandidates />} />
            <Route path="/results" element={<Top100Results />} />
            <Route path="/analytics" element={<Analytics />} />
            <Route path="/reports" element={<Reports />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="/uploads" element={<Uploads />} />
          </Routes>
        </main>
      </div>
    </AppContext.Provider>
  )
}
