import axios from 'axios'

export const api = axios.create({
  baseURL: '/api/v1/',
  withCredentials: true,
  timeout: 15000,

  xsrfCookieName: 'csrftoken',
  xsrfHeaderName: 'X-CSRFToken',

  headers: {
    Accept: 'application/json',
  },
})

export default api
