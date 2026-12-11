
function flattenErrors(value, prefix = '') {

    if (typeof value === 'string') {
  
      return [
        prefix
          ? `${prefix}: ${value}`
          : value,
      ]
  
    }
  
    if (Array.isArray(value)) {
  
      return value.flatMap((item, index) =>
        flattenErrors(
          item,
          typeof item === 'string'
            ? prefix
            : `${prefix}[${index + 1}]`
        )
      )
  
    }
  
    if (value && typeof value === 'object') {
  
      return Object.entries(value).flatMap(
        ([key, item]) =>
          flattenErrors(
            item,
            prefix ? `${prefix}.${key}` : key
          )
      )
  
    }
  
    return []
  
  }
  
  
  export function getApiError(error) {
  
    const status = error.response?.status
    const data = error.response?.data
  
  
    if (!error.response) {
  
      return {
        type: 'network',
        message: 'Unable to connect to CAT server.',
        details: [],
      }
  
    }
  
  
    if (status === 409) {
  
      return {
        type: 'conflict',
        message: 'This meeting has been changed by another device.',
        details: [],
        currentRevision: Number(
          data?.current_revision
        ) || null,
      }
  
    }
  
  
    if (status === 401) {
  
      return {
        type: 'authentication',
        message: 'Please sign in again.',
        details: [],
      }
  
    }
  
  
    if (status === 403) {
  
      return {
        type: 'permission',
        message:
          data?.message ||
          data?.detail ||
          'You do not have permission to perform this action.',
        details: [],
      }
  
    }
  
  
    if (status === 400) {
  
      return {
        type: 'validation',
        message: 'Please check the entered information.',
        details: flattenErrors(data),
      }
  
    }
  
  
    if (status === 404) {
  
      return {
        type: 'not_found',
        message: 'The requested record could not be found.',
        details: [],
      }
  
    }
  
  
    if (status >= 500) {
  
      return {
        type: 'server',
        message: 'CAT encountered a server error.',
        details: [],
      }
  
    }
  
  
    return {
      type: 'unknown',
      message: 'An unexpected error occurred.',
      details: [],
    }
  
  }
  