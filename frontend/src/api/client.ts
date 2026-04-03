import axios from 'axios'
import type { ApiResponse } from '../types'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 60000,
})

api.interceptors.response.use(
  (response) => {
    const data = response.data as ApiResponse
    if (data.code !== 200) {
      return Promise.reject(new Error(data.message))
    }
    return response
  },
  (error) => {
    return Promise.reject(error)
  }
)

export default api
