import axios from 'axios'

const api = axios.create({
  baseURL: 'https://intelligent-document-qa.onrender.com',
})

// Attach JWT automatically to protected API requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')

      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }

    return Promise.reject(error)
  }
)

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
}

export const documentAPI = {
  list: () => api.get('/documents/'),
  upload: (file, onUploadProgress) => {
    const formData = new FormData()
    formData.append('file', file)

    return api.post('/documents/upload', formData, {
      onUploadProgress: (event) => {
        if (onUploadProgress && event.total) {
          const percent = Math.round(
            (event.loaded * 100) / event.total
          )
          onUploadProgress(percent)
        }
      },
    })
  },
}

export const chatAPI = {
  sendMessage: (data) => api.post('/chat/', data),
}

export const searchAPI = {
  search: (data) => api.post('/search/', data),
}

export default api