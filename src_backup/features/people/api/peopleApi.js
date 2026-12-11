import api from '../../../core/api/client'


export const peopleApi = {

  async list(params = {}) {

    const response = await api.get(
      'people/',
      { params }
    )

    return response.data

  },

}


export default peopleApi
