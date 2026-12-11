
import { useQuery } from '@tanstack/react-query'

import peopleApi from '../api/peopleApi'


export function usePeople(search = '', page = 1) {

  return useQuery({

    queryKey: [
      'people',
      {
        search,
        page,
      },
    ],

    queryFn: () =>
      peopleApi.list({
        search,
        page,
      }),

    staleTime: 30 * 1000,

  })

}
