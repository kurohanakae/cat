
import {
    useQuery,
    useMutation,
    useQueryClient,
  } from '@tanstack/react-query'
  
  import meetingApi from '../api/meetingApi'
  
  
  export const meetingKeys = {
  
    all: ['meetings'],
  
    list: (params = {}) => [
      'meetings',
      'list',
      params,
    ],
  
    detail: (id) => [
      'meetings',
      'detail',
      id,
    ],
  
    history: (id, params = {}) => [
      'meetings',
      'history',
      id,
      params,
    ],
  
    deleted: (params = {}) => [
      'meetings',
      'deleted',
      params,
    ],
  
  }
  
  
  export function useMeetings(params = {}) {
  
    return useQuery({
      queryKey: meetingKeys.list(params),
      queryFn: () => meetingApi.list(params),
    })
  
  }
  
  
  export function useMeeting(id) {
  
    return useQuery({
      queryKey: meetingKeys.detail(id),
      queryFn: () => meetingApi.get(id),
      enabled: Boolean(id),
    })
  
  }
  
  
  export function useMeetingHistory(id, params = {}) {
  
    return useQuery({
      queryKey: meetingKeys.history(id, params),
      queryFn: () => meetingApi.history(id, params),
      enabled: Boolean(id),
    })
  
  }
  
  
  export function useDeletedMeetings(
    params = {},
    enabled = true
  ) {
  
    return useQuery({
      queryKey: meetingKeys.deleted(params),
      queryFn: () => meetingApi.deleted(params),
      enabled,
    })
  
  }
  
  
  async function invalidateMeetingData(queryClient) {
  
    await Promise.all([
  
      queryClient.invalidateQueries({
        queryKey: meetingKeys.all,
      }),
  
      queryClient.invalidateQueries({
        queryKey: ['people'],
      }),
  
      queryClient.invalidateQueries({
        queryKey: ['dashboard'],
      }),
  
    ])
  
  }
  
  
  export function useCreateMeeting() {
  
    const queryClient = useQueryClient()
  
    return useMutation({
  
      mutationFn: (data) =>
        meetingApi.create(data),
  
      onSuccess: async (meeting) => {
  
        queryClient.setQueryData(
          meetingKeys.detail(meeting.id),
          meeting
        )
  
        await invalidateMeetingData(queryClient)
  
      },
  
    })
  
  }
  
  
  export function useUpdateMeeting() {
  
    const queryClient = useQueryClient()
  
    return useMutation({
  
      mutationFn: ({ id, data }) =>
        meetingApi.update(id, data),
  
      onSuccess: async (meeting) => {
  
        queryClient.setQueryData(
          meetingKeys.detail(meeting.id),
          meeting
        )
  
        await invalidateMeetingData(queryClient)
  
      },
  
    })
  
  }
  
  
  export function useDeleteMeeting() {
  
    const queryClient = useQueryClient()
  
    return useMutation({
  
      mutationFn: ({ id, revision }) =>
        meetingApi.remove(id, revision),
  
      onSuccess: async (_, variables) => {
  
        queryClient.removeQueries({
          queryKey: meetingKeys.detail(
            variables.id
          ),
        })
  
        await invalidateMeetingData(queryClient)
  
      },
  
    })
  
  }
  
  
  export function useRestoreMeeting() {
  
    const queryClient = useQueryClient()
  
    return useMutation({
  
      mutationFn: ({ id, revision }) =>
        meetingApi.restore(id, revision),
  
      onSuccess: async (meeting) => {
  
        queryClient.setQueryData(
          meetingKeys.detail(meeting.id),
          meeting
        )
  
        await invalidateMeetingData(queryClient)
  
      },
  
    })
  
  }
  