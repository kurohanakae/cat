
import {
    useQuery,
    useMutation,
    useQueryClient,
  } from '@tanstack/react-query'
  
  import folderApi from '../api/folderApi'
  
  
  export function useFolders() {
  
    return useQuery({
  
      queryKey: ['folders'],
  
      queryFn: folderApi.list,
  
      staleTime: 30000,
  
    })
  
  }
  
  
  export function useFolderMutation() {
  
    const queryClient = useQueryClient()
  
    return useMutation({
  
      mutationFn: ({
        operation,
        id,
        name,
      }) => {
  
        switch (operation) {
  
          case 'create':
  
            return folderApi.create(name)
  
          case 'rename':
  
            return folderApi.rename(
              id,
              name
            )
  
          case 'remove':
  
            return folderApi.remove(id)
  
          default:
  
            throw new Error(
              'Unsupported folder operation'
            )
  
        }
  
      },
  
      onSuccess: async () => {
  
        await Promise.all([
  
          queryClient.invalidateQueries({
            queryKey: ['folders'],
          }),
  
          queryClient.invalidateQueries({
            queryKey: ['meetings'],
          }),
  
        ])
  
      },
  
    })
  
  }
  