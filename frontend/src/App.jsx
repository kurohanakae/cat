import {
  Alert,
  Center,
  Loader,
  Stack,
  Text,
} from '@mantine/core'

import { useAuth } from './core/auth/useAuth'

import AppRouter from './app/router'
import LoginPage from './pages/LoginPage'
import DeviceRegistrationPage from './pages/DeviceRegistrationPage'

export default function App() {
  const {
    loading,
    error,
    isAuthenticated,
    isDeviceRegistered,
  } = useAuth()

  if (loading) {
    return (
      <Center mih="100dvh">
        <Stack align="center">
          <Loader size="sm" color="gray" />

          <Text size="sm" c="dimmed">
            Loading CAT...
          </Text>
        </Stack>
      </Center>
    )
  }

  if (!isAuthenticated) {
    return (
      <>
        {error && (
          <Alert color="red">
            {error}
          </Alert>
        )}

        <LoginPage />
      </>
    )
  }

  if (!isDeviceRegistered) {
    return <DeviceRegistrationPage />
  }

  return <AppRouter />
}
