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
export const exportCSV = async () => {
  const response = await api.get('/export/csv', { responseType: 'blob' })
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', 'top100_candidates.csv')
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
}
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
