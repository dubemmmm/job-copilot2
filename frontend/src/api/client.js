import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// Applications
export const getApplications = () => api.get('/applications/')
export const getApplication = (id) => api.get(`/applications/${id}`)
export const deleteApplication = (id) => api.delete(`/applications/${id}`)

// Scan
export const runScan = () => api.post('/scan/run')
export const getRecentEmails = (limit = 50) => api.get(`/scan/emails?limit=${limit}`)

// Resume
export const analyzeResume = (resumeText, jobDescription) =>
  api.post('/resume/analyze', {
    resume_text: resumeText,
    job_description: jobDescription,
  })
export const getResumeSessions = (limit = 20) => api.get(`/resume/sessions?limit=${limit}`)

export default api
