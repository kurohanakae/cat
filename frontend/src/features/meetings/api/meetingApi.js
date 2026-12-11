
import api from '../../../core/api/client'


export const meetingApi = {

  async list(params = {}) {

    const response = await api.get(
      'meetings/',
      { params }
    )

    return response.data

  },


  async get(id) {

    const response = await api.get(
      `meetings/${id}/`
    )

    return response.data

  },


  async create(data) {

    const response = await api.post(
      'meetings/',
      data
    )

    return response.data

  },


  async update(id, data) {

    const response = await api.patch(
      `meetings/${id}/`,
      data
    )

    return response.data

  },


  async remove(id, revision) {

    const response = await api.delete(
      `meetings/${id}/`,
      {
        data: {
          revision,
        },
      }
    )

    return response.data

  },


  async deleted(params = {}) {

    const response = await api.get(
      'meetings/deleted/',
      { params }
    )

    return response.data

  },


  async restore(id, revision) {

    const response = await api.post(
      `meetings/${id}/restore/`,
      {
        revision,
      }
    )

    return response.data

  },


  async history(id, params = {}) {

    const response = await api.get(
      `meetings/${id}/history/`,
      { params }
    )

    return response.data

  },

}


export default meetingApi
