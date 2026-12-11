import { useQuery } from '@tanstack/react-query'
import { useSearchParams } from 'react-router-dom'
import api from '../../../core/api/client'

export function useWorkspaceFilters() {
  const [params] = useSearchParams()
  return Object.fromEntries(['division', 'plant', 'pic'].filter(k => params.get(k)).map(k => [k, params.get(k)]))
}
export function useWorkspaceData(endpoint, filters = {}, options = {}) {
  return useQuery({
    queryKey: ['dashboard', endpoint, filters],
    queryFn: async () => (await api.get(`workspace/${endpoint}/`, { params: filters })).data,
    ...options,
  })
}
export async function askWorkspace(question, filters) {
  return (await api.post('workspace/ask/', { question, approved: true }, { params: filters, timeout: 35000 })).data
}
