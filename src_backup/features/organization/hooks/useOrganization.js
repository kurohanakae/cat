
import { useQuery } from '@tanstack/react-query'

import organizationApi from '../api/organizationApi'


export function useDivisions() {

  return useQuery({
    queryKey: ['organization', 'divisions'],
    queryFn: organizationApi.getDivisions,
    staleTime: 5 * 60 * 1000,
  })

}


export function usePlants() {

  return useQuery({
    queryKey: ['organization', 'plants'],
    queryFn: organizationApi.getPlants,
    staleTime: 5 * 60 * 1000,
  })

}
