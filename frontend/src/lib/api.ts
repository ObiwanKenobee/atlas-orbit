import axios from 'axios'

const api = axios.create({ baseURL: '/api/v1' })

// Attach token from localStorage
api.interceptors.request.use(cfg => {
  const token = localStorage.getItem('atlas_token')
  if (token) cfg.headers.Authorization = `Bearer ${token}`
  return cfg
})

export default api

// Auth
export const login = (username: string, password: string) => {
  const form = new URLSearchParams({ username, password })
  return api.post('/auth/token', form, { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } })
}

// Simulation
export const getSimState = () => api.get('/simulation/state')
export const startSim = () => api.post('/simulation/start')
export const pauseSim = () => api.post('/simulation/pause')
export const resumeSim = () => api.post('/simulation/resume')
export const stepSim = () => api.post('/simulation/step')
export const resetSim = (seed?: number) => api.post('/simulation/reset', { seed })
export const configSim = (speed: number) => api.patch('/simulation/config', { speed_multiplier: speed })

// Nodes
export const getNodes = () => api.get('/nodes')
export const createNode = (data: object) => api.post('/nodes', data)
export const failNode = (id: string) => api.post(`/nodes/${id}/fail`)
export const restoreNode = (id: string) => api.post(`/nodes/${id}/restore`)
export const restartNode = (id: string) => api.post(`/nodes/${id}/restart`)

// Network
export const getTopology = () => api.get('/network/topology')
export const getLinks = () => api.get('/network/links')
export const createLink = (data: object) => api.post('/network/links', data)
export const updateLink = (id: string, data: object) => api.patch(`/network/links/${id}`, data)
export const partitionNetwork = (nodeIds: string[]) => api.post('/network/partitions', { node_ids: nodeIds })

// Workloads
export const getWorkloads = () => api.get('/workloads')
export const createWorkload = (data: object) => api.post('/workloads', data)
export const cancelWorkload = (id: string) => api.post(`/workloads/${id}/cancel`)
export const getWorkloadCatalogue = () => api.get('/workloads/catalogue')

// Inference
export const runInference = (nodeId: string, features?: number[]) =>
  api.post('/inference', { node_id: nodeId, features: features ?? null })
export const getInferenceResults = () => api.get('/inference/results')
export const getInferenceSample = () => api.get('/inference/sample')

// Events
export const getEvents = () => api.get('/events')

// Experiments
export const getExperiments = () => api.get('/experiments')
export const getScenarios = () => api.get('/experiments/scenarios')
export const createExperiment = (data: object) => api.post('/experiments', data)
export const exportExperiment = (id: string) => api.get(`/experiments/${id}/export`)
