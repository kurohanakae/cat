
import api from '../../../core/api/client'

export const organizationApi = {

  async getDivisions() {
    const response = await api.get(
      'organization/divisions/'
    )

    return response.data
  },

  async getPlants() {
    const response = await api.get(
      'organization/plants/'
    )

    return response.data
  },

}

export default organizationApi
