
import {
    Alert,
    Avatar,
    Badge,
    Box,
    Button,
    Group,
    Paper,
    SimpleGrid,
    Stack,
    Text,
    Title,
    useMantineColorScheme,
  } from '@mantine/core'
  
  import {
    UserRound,
    Monitor,
    Trash2,
    ShieldCheck,
    Sun,
    Moon,
    Laptop,
    Lock,
  } from 'lucide-react'
  
  import { Link } from 'react-router-dom'
  
  import { useAuth } from '../core/auth/useAuth'
  
  
  export default function SettingsPage() {
  
    const { user, device, isAdmin } = useAuth()
  
    const {
      colorScheme,
      setColorScheme,
    } = useMantineColorScheme()
  
    const initial = (
      user?.username || 'U'
    ).charAt(0).toUpperCase()
  
    return (
  
      <Box maw={1000} mx="auto">
  
        <Stack gap="lg">
  
          <Box>
  
            <Title order={2}>
              Settings
            </Title>
  
            <Text size="sm" c="dimmed">
              Manage your Kafka workspace preferences.
            </Text>
  
          </Box>
  
          <Paper withBorder p="lg">
  
            <Stack gap="md">
  
              <Group gap="sm">
  
                <UserRound size={20} />
  
                <Title order={4}>
                  Account
                </Title>
  
              </Group>
  
              <Group>
  
                <Avatar
                  color="gray"
                  size="lg"
                  radius="xl"
                >
                  {initial}
                </Avatar>
  
                <Box>
  
                  <Text fw={600}>
                    {user?.username}
                  </Text>
  
                  <Badge
                    color="gray"
                    variant="light"
                  >
                    {isAdmin ? 'Admin' : 'User'}
                  </Badge>
  
                </Box>
  
              </Group>
  
              <Text size="sm" c="dimmed">
  
                {user?.email || 'No email configured'}
  
              </Text>
  
            </Stack>
  
          </Paper>
  
          <Paper withBorder p="lg">
  
            <Stack gap="md">
  
              <Group gap="sm">
  
                <Monitor size={20} />
  
                <Title order={4}>
                  Current device
                </Title>
  
              </Group>
  
              <Text fw={600}>
  
                {device?.name || 'Unknown device'}
  
              </Text>
  
              <Text size="sm" c="dimmed">
  
                This device is recorded in the audit
                history when meeting data is changed.
  
              </Text>
  
            </Stack>
  
          </Paper>
  
          <Paper withBorder p="lg">
  
            <Stack gap="md">
  
              <Title order={4}>
                Appearance
              </Title>
  
              <SimpleGrid
                cols={{ base: 1, sm: 3 }}
              >
  
                <Button
  
                  variant={
                    colorScheme === 'light'
                      ? 'filled'
                      : 'default'
                  }
  
                  leftSection={<Sun size={17} />}
  
                  onClick={() =>
                    setColorScheme('light')
                  }
  
                >
                  Light
                </Button>
  
                <Button
  
                  variant={
                    colorScheme === 'dark'
                      ? 'filled'
                      : 'default'
                  }
  
                  leftSection={<Moon size={17} />}
  
                  onClick={() =>
                    setColorScheme('dark')
                  }
  
                >
                  Dark
                </Button>
  
                <Button
  
                  variant={
                    colorScheme === 'auto'
                      ? 'filled'
                      : 'default'
                  }
  
                  leftSection={<Laptop size={17} />}
  
                  onClick={() =>
                    setColorScheme('auto')
                  }
  
                >
                  System
                </Button>
  
              </SimpleGrid>
  
            </Stack>
  
          </Paper>
  
          {isAdmin && (
  
            <Paper withBorder p="lg">
  
              <Stack gap="md">
  
                <Group gap="sm">
  
                  <ShieldCheck size={20} />
  
                  <Title order={4}>
                    Administration
                  </Title>
  
                  <Badge
                    color="gray"
                    variant="outline"
                  >
                    Admin only
                  </Badge>
  
                </Group>
  
                <Group justify="space-between">
  
                  <Group gap="sm">
  
                    <Trash2 size={20} />
  
                    <Box>
  
                      <Text fw={500}>
                        Trash
                      </Text>
  
                      <Text size="xs" c="dimmed">
  
                        View and restore deleted meetings.
  
                      </Text>
  
                    </Box>
  
                  </Group>
  
                  <Button
  
                    component={Link}
  
                    to="/settings/trash"
  
                    variant="default"
  
                  >
                    Open Trash
                  </Button>
  
                </Group>
  
              </Stack>
  
            </Paper>
  
          )}
  
          <Paper withBorder p="lg">
  
            <Stack gap="md">
  
              <Group gap="sm">
  
                <Lock size={20} />
  
                <Title order={4}>
                  Audit policy
                </Title>
  
              </Group>
  
              <Alert
                color="gray"
                variant="light"
              >
  
                Meeting history is read-only for
                all Kafka users, including administrators.
  
              </Alert>
  
            </Stack>
  
          </Paper>
  
          <Text
            size="xs"
            c="dimmed"
            ta="center"
          >
  
            Kafka Minutes of Meeting System
            {' - '}
            Version 0.1.0
  
          </Text>
  
        </Stack>
  
      </Box>
  
    )
  
  }
  