
import api from '../../../core/api/client'


const folderApi = {

  async list() {

    const response = await api.get(
      'folders/'
    )

    return response.data

  },

  async create(name) {

    const response = await api.post(
      'folders/',
      { name }
    )

    return response.data

  },

  async rename(id, name) {

    const response = await api.patch(
      `folders/${id}/`,
      { name }
    )

    return response.data

  },

  async remove(id) {

    const response = await api.delete(
      `folders/${id}/`
    )

    return response.data

  },

}


export default folderApi
