import { useState } from 'react'

import {
  Alert,
  Button,
  Center,
  Paper,
  Stack,
  Text,
  TextInput,
  Title,
} from '@mantine/core'

import { Laptop, ArrowRight } from 'lucide-react'

import { useAuth } from '../core/auth/useAuth'

export default function DeviceRegistrationPage() {
  const { registerDevice, logout } = useAuth()

  const [name, setName] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()

    if (name.trim().length < 2) return

    setLoading(true)
    setError('')

    try {
      await registerDevice(name.trim())
    } catch {
      setError('Unable to register this device.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <Center mih="100dvh" p="md">
      <Paper
        withBorder
        p="xl"
        w="100%"
        maw={420}
      >
        <form onSubmit={handleSubmit}>
          <Stack gap="md">
            <Laptop size={36} strokeWidth={1.5} />

            <Title order={2}>
              Name this device
            </Title>

            <Text size="sm" c="dimmed">
              Every device needs its own name,
              even when using the same account.
              This name will appear in the edit history.
            </Text>

            {error && (
              <Alert color="red">
                {error}
              </Alert>
            )}

            <TextInput
              label="Device name"
              placeholder="e.g. PC Engineering"
              value={name}
              onChange={(event) =>
                setName(event.currentTarget.value)
              }
              maxLength={100}
              required
            />

            <Button
              type="submit"
              fullWidth
              loading={loading}
              disabled={name.trim().length < 2}
              rightSection={<ArrowRight size={16} />}
            >
              Continue
            </Button>

            <Button
              variant="subtle"
              onClick={async () => {
                try {
                  await logout()
                } catch {
                  setError('Unable to sign out.')
                }
              }}
            >
              Sign out
            </Button>
          </Stack>
        </form>
      </Paper>
    </Center>
  )
}
