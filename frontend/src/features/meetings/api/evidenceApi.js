
import api from '../../../core/api/client'


export const evidenceApi = {

  async list(actionId) {

    const response = await api.get(
      `actions/${actionId}/evidence/`
    )

    return response.data

  },


  async upload(actionId, data) {

    const formData = new FormData()

    formData.append(
      'revision',
      String(data.revision)
    )

    formData.append(
      'evidence_type',
      data.evidence_type
    )

    if (data.file) {

      formData.append(
        'file',
        data.file
      )

    }

    if (data.note) {

      formData.append(
        'note',
        data.note
      )

    }

    const response = await api.post(
      `actions/${actionId}/evidence/`,
      formData,
      {
        timeout: 180000,
      }
    )

    return response.data

  },


  async remove(evidenceId, revision) {

    const response = await api.delete(
      `evidence/${evidenceId}/`,
      {
        data: {
          revision,
        },
      }
    )

    return response.data

  },


  async complete(actionId, revision) {

    const response = await api.post(
      `actions/${actionId}/complete/`,
      {
        revision,
      }
    )

    return response.data

  },


  async reopen(actionId, revision) {

    const response = await api.post(
      `actions/${actionId}/reopen/`,
      {
        revision,
      }
    )

    return response.data

  },


  downloadUrl(evidenceId) {

    return (
      `/api/v1/evidence/` +
      `${evidenceId}/download/`
    )

  },

}


export default evidenceApi
