import axios from 'axios'

const client = axios.create({
  baseURL: '/api',
})

client.interceptors.request.use((config) => {
  const token = localStorage.getItem('footprint_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('footprint_token')
      localStorage.removeItem('footprint_user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const authApi = {
  login: (username, password) => {
    const form = new URLSearchParams()
    form.append('username', username)
    form.append('password', password)
    return client.post('/auth/login', form, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })
  },
  register: (username, password, role) =>
    client.post('/auth/register', { username, password, role }),
  logout: () => client.post('/auth/logout'),
  me: () => client.get('/auth/me'),
}

export const investigationApi = {
  run: (identifier_value, identifier_type, modules_selected) =>
    client.post('/investigations', { identifier_value, identifier_type, modules_selected }),
  list: () => client.get('/investigations'),
  get: (queryId) => client.get(`/investigations/${queryId}`),
}

export const reportApi = {
  export: (queryId) =>
    client.post(`/reports/${queryId}/export`, {}, { responseType: 'blob' }),
}

export const auditApi = {
  list: () => client.get('/audit'),
}

export default client
