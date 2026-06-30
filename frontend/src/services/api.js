import axios from 'axios'

// Базовият URL идва от env (VITE_API_URL) за production, с dev fallback.
const baseURL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api/v1'

const api = axios.create({ baseURL })

api.interceptors.request.use(config => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  res => {
    // Разопакова DRF пагинацията: { count, results } -> results масив,
    // за да остане UI логиката проста (списъците работят с масиви).
    if (res.data && Array.isArray(res.data.results) && 'count' in res.data) {
      res.data = res.data.results
    }
    return res
  },
  async err => {
    if (err.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      if (!window.location.pathname.startsWith('/login')) {
        window.location.href = '/login'
      }
    }
    return Promise.reject(err)
  }
)

export default api

// Сваля бинарен отговор (PDF) като файл в браузъра.
async function downloadFile(url, filename) {
  const res = await api.get(url, { responseType: 'blob' })
  const blobUrl = window.URL.createObjectURL(res.data)
  const a = document.createElement('a')
  a.href = blobUrl
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  window.URL.revokeObjectURL(blobUrl)
}

export const authApi = {
  login: (data) => api.post('/auth/login/', data),
  me: () => api.get('/auth/me/'),
}

export const dashboardApi = {
  stats: () => api.get('/dashboard/stats/'),
}

export const coursesApi = {
  list: (params) => api.get('/courses/', { params }),
  get: (id) => api.get(`/courses/${id}/`),
  create: (data) => api.post('/courses/', data),
  update: (id, data) => api.patch(`/courses/${id}/`, data),
  delete: (id) => api.delete(`/courses/${id}/`),
  changeStatus: (id, status) => api.post(`/courses/${id}/change_status/`, { status }),
  downloadOrder: (id, number) => downloadFile(`/courses/${id}/order_pdf/`, `narejdane-${number}.pdf`),
  emailOrder: (id) => api.post(`/courses/${id}/email_order/`),
}

export const driversApi = {
  list: () => api.get('/drivers/'),
  create: (data) => api.post('/drivers/', data),
  update: (id, data) => api.patch(`/drivers/${id}/`, data),
  delete: (id) => api.delete(`/drivers/${id}/`),
}

export const customersApi = {
  list: () => api.get('/customers/'),
  create: (data) => api.post('/customers/', data),
  update: (id, data) => api.patch(`/customers/${id}/`, data),
  delete: (id) => api.delete(`/customers/${id}/`),
}

export const vehiclesApi = {
  list: () => api.get('/vehicles/'),
  create: (data) => api.post('/vehicles/', data),
  update: (id, data) => api.patch(`/vehicles/${id}/`, data),
  delete: (id) => api.delete(`/vehicles/${id}/`),
}

export const invoicesApi = {
  list: () => api.get('/invoices/'),
  get: (id) => api.get(`/invoices/${id}/`),
  generate: (courseId) => api.post('/invoices/generate/', { course_id: courseId }),
  downloadPdf: (id, number) => downloadFile(`/invoices/${id}/pdf/`, `faktura-${number}.pdf`),
  email: (id) => api.post(`/invoices/${id}/email/`),
}

export const documentsApi = {
  listForCourse: (courseId) => api.get('/documents/', { params: { course: courseId } }),
  upload: (formData) => api.post('/documents/', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  delete: (id) => api.delete(`/documents/${id}/`),
}
