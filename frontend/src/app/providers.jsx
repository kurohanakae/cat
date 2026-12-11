
import { MantineProvider } from '@mantine/core'
import { Notifications } from '@mantine/notifications'

import {
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query'

import { BrowserRouter } from 'react-router-dom'

import { theme } from '../core/theme/theme'
import { AuthProvider } from '../core/auth/AuthContext'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30 * 1000,
      retry: 1,
      refetchOnWindowFocus: true,
    },
    mutations: {
      retry: false,
    },
  },
})

export default function AppProviders({ children }) {
  return (
    <MantineProvider
      theme={theme}
      defaultColorScheme="auto"
    >
      <Notifications
        position="top-right"
        limit={3}
      />

      <QueryClientProvider client={queryClient}>
        <BrowserRouter>
          <AuthProvider>
            {children}
          </AuthProvider>
        </BrowserRouter>
      </QueryClientProvider>
    </MantineProvider>
  )
}
