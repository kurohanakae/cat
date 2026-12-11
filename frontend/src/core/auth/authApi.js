
import api from '../api/client'

export const authApi = {
  async csrf() {
    const response = await api.get('auth/csrf/')
    return response.data
  },

  async login(credentials) {
    const { csrfToken } = await this.csrf()

    const response = await api.post(
      'auth/login/',
      credentials,
      {
        headers: {
          'X-CSRFToken': csrfToken,
        },
      }
    )

    return response.data
  },

  async logout() {
    const response = await api.post('auth/logout/')
    return response.data
  },

  async me() {
    const response = await api.get('auth/me/')
    return response.data
  },

  async currentDevice() {
    const response = await api.get('devices/current/')
    return response.data
  },

  async registerDevice(data) {
    const response = await api.post(
      'devices/register/',
      data
    )

    return response.data
  },
}
