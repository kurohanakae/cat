import { useState } from 'react'

import {
  ActionIcon,
  Alert,
  Box,
  Button,
  Center,
  Paper,
  PasswordInput,
  Stack,
  Text,
  TextInput,
  Title,
  useMantineColorScheme,
  useComputedColorScheme,
} from '@mantine/core'

import { useForm } from '@mantine/form'

import {
  ArrowRight,
  NotebookPen as Cat,
  Moon,
  Sun,
  AlertCircle,
} from 'lucide-react'

import { useAuth } from '../core/auth/useAuth'

export default function LoginPage() {
  const { login } = useAuth()

  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const { setColorScheme } = useMantineColorScheme()
  const scheme = useComputedColorScheme('light')

  const form = useForm({
    initialValues: {
      username: '',
      password: '',
    },

    validate: {
      username: (value) =>
        value.trim() ? null : 'Username is required',

      password: (value) =>
        value ? null : 'Password is required',
    },
  })

  async function handleSubmit(values) {
    setSubmitting(true)
    setError('')

    try {
      await login(values)
    } catch (err) {
      const status = err.response?.status

      if (status === 401) {
        setError('Invalid username or password.')
      } else if (status === 403) {
        setError('Access denied. Please refresh and try again.')
      } else {
        setError('Unable to complete sign in. Please try again.')
      }
    } finally {
      setSubmitting(false)
      form.setFieldValue('password', '')
    }
  }

  return (
    <Box
      mih="100dvh"
      style={{
        position: 'relative',
        background: 'var(--cat-background)',
      }}
    >
      <ActionIcon
        variant="default"
        size="lg"
        aria-label="Toggle color scheme"
        style={{
          position: 'absolute',
          top: 24,
          right: 24,
        }}
        onClick={() =>
          setColorScheme(
            scheme === 'dark' ? 'light' : 'dark'
          )
        }
      >
        {scheme === 'dark'
          ? <Sun size={18} />
          : <Moon size={18} />}
      </ActionIcon>

      <Center mih="100dvh" p="md">
        <Stack
          gap="xl"
          w="100%"
          maw={360}
        >
          <Stack align="center" gap="xs">
            <Cat size={48} strokeWidth={1.6} />

            <Title order={1}>Kafka</Title>

            <Text c="dimmed" size="sm">
              Minutes of Meeting System
            </Text>
          </Stack>

          <Paper
            withBorder
            p="xl"
            style={{
              background: 'var(--cat-surface)',
            }}
          >
            <form onSubmit={form.onSubmit(handleSubmit)}>
              <Stack gap="md">
                <div>
                  <Title order={3}>Sign in</Title>

                  <Text c="dimmed" size="sm" mt={4}>
                    Enter your credentials to access CAT.
                  </Text>
                </div>

                {error && (
                  <Alert
                    color="red"
                    icon={<AlertCircle size={16} />}
                  >
                    {error}
                  </Alert>
                )}

                <TextInput
                  label="Username"
                  placeholder="Enter username"
                  autoComplete="username"
                  {...form.getInputProps('username')}
                />

                <PasswordInput
                  label="Password"
                  placeholder="Enter password"
                  autoComplete="current-password"
                  {...form.getInputProps('password')}
                />

                <Button
                  type="submit"
                  fullWidth
                  loading={submitting}
                  rightSection={<ArrowRight size={16} />}
                >
                  Sign in
                </Button>
              </Stack>
            </form>
          </Paper>

          <Text c="dimmed" size="xs" ta="center">
            Kafka · Internal workspace
          </Text>
        </Stack>
      </Center>
    </Box>
  )
}
