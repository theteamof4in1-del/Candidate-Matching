import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 360000, // 6 minutes for ranking
})

export const getHealth = () => api.get('/health')
export const getStats = () => api.get('/stats')
export const rankCandidates = (payload) => api.post('/rank', payload)
export const getResults = (params) => api.get('/results', { params })
export const getCandidate = (id) => api.get(`/candidates/${id}`)
export const getDefaultJD = () => api.get('/default-jd')
export const getScoreDistribution = () => api.get('/analytics/score-distribution')
export const getSkillInsights = () => api.get('/analytics/skill-insights')
export const getMatchFactors = () => api.get('/analytics/match-factors')
export const exportCSV = () => window.open('/api/export/csv', '_blank')
export const uploadDataset = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return api.post('/upload-dataset', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
}

export default api
