
import {
    useQuery,
    useMutation,
    useQueryClient,
  } from '@tanstack/react-query'
  
  import evidenceApi from '../api/evidenceApi'
  
  
  export function useEvidence(actionId) {
  
    return useQuery({
  
      queryKey: [
        'evidence',
        actionId,
      ],
  
      queryFn: () =>
        evidenceApi.list(actionId),
  
      enabled: Boolean(actionId),
  
      staleTime: 0,
  
    })
  
  }
  
  
  export function useEvidenceMutation() {
  
    const queryClient = useQueryClient()
  
    return useMutation({
  
      mutationFn: async ({
        operation,
        actionId,
        evidenceId,
        revision,
        evidenceType,
        file,
        note,
      }) => {
  
        switch (operation) {
  
          case 'upload':
  
            return evidenceApi.upload(
              actionId,
              {
                revision,
                evidence_type: evidenceType,
                file,
                note,
              }
            )
  
          case 'remove':
  
            return evidenceApi.remove(
              evidenceId,
              revision
            )
  
          case 'complete':
  
            return evidenceApi.complete(
              actionId,
              revision
            )
  
          case 'reopen':
  
            return evidenceApi.reopen(
              actionId,
              revision
            )
  
          default:
  
            throw new Error(
              'Unsupported evidence operation.'
            )
  
        }
  
      },
  
      onSuccess: async () => {
  
        await Promise.all([
  
          queryClient.invalidateQueries({
            queryKey: ['evidence'],
          }),
  
          queryClient.invalidateQueries({
            queryKey: ['meetings'],
          }),
  
          queryClient.invalidateQueries({
            queryKey: ['dashboard'],
          }),
  
        ])
  
      },
  
    })
  
  }
  