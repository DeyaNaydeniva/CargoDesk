import axios from 'axios'

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api/v1',
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  res => res,
  async err => {
    if (err.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

export default api

export const authApi = {
  login: (data) => api.post('/auth/login/', data),
}

export const coursesApi = {
  list: () => api.get('/courses/'),
  create: (data) => api.post('/courses/', data),
  changeStatus: (id, status) => api.post(`/courses/${id}/change_status/`, { status }),
}

export const driversApi = {
  list: () => api.get('/courses/drivers/'),
  create: (data) => api.post('/courses/drivers/', data),
}

export const customersApi = {
  list: () => api.get('/customers/'),
}

export const vehiclesApi = {
  list: () => api.get('/vehicles/'),
}