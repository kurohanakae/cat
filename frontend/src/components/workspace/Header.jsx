import {
    ActionIcon,
    Avatar,
    Box,
    Group,
    Menu,
    Text,
    Burger,
    UnstyledButton,
    useMantineColorScheme,
    useComputedColorScheme,
  } from '@mantine/core'
  
  import {
    NotebookPen as Cat,
    Moon,
    Sun,
    Search,
    Bell,
    Settings,
    LogOut,
    Laptop,
    PanelLeft,
  } from 'lucide-react'
  
  import { Link, useLocation } from 'react-router-dom'
  import { notifications } from '@mantine/notifications'
  import { useAuth } from '../../core/auth/useAuth'
  
  export default function Header({
    mobileOpened,
    toggleMobile,
    toggleDesktop,
  }) {
    const { user, device, isAdmin, logout } = useAuth()
  
    const { setColorScheme } = useMantineColorScheme()
    const scheme = useComputedColorScheme('light')
    const location = useLocation()
  
    const titles = {
      '/': 'Dashboard',
      '/minutes': 'Minutes',
      '/minutes/new': 'New MoM',
      '/analytics': 'Analytics',
      '/graph': 'Graph',
      '/ai': 'Ask AI',
      '/settings': 'Settings',
      '/search': 'Search',
      '/notifications': 'Notifications',
    }
  
    const pageTitle = titles[location.pathname] || 'Workspace'
  
    async function handleLogout() {
      try {
        await logout()
      } catch {
        notifications.show({
          color: 'red',
          message: 'Unable to sign out.',
        })
      }
    }
  
    return (
      <Group
        h="100%"
        px="md"
        justify="space-between"
        wrap="nowrap"
      >
        <Group gap="sm" wrap="nowrap">
          <Burger
            opened={mobileOpened}
            onClick={toggleMobile}
            hiddenFrom="sm"
            size="sm"
            aria-label="Toggle mobile navigation"
          />
  
          <ActionIcon
            variant="subtle"
            color="gray"
            visibleFrom="sm"
            onClick={toggleDesktop}
            aria-label="Toggle sidebar"
          >
            <PanelLeft size={19} />
          </ActionIcon>
  
          <Group
            component={Link}
            to="/"
            gap={8}
            wrap="nowrap"
            style={{
              color: 'inherit',
              textDecoration: 'none',
            }}
          >
            <Cat size={24} strokeWidth={1.7} />
            <Text fw={700} size="lg">Kafka</Text>
          </Group>
  
          <Text c="dimmed" visibleFrom="sm">/</Text>
  
          <Text
            size="sm"
            c="dimmed"
            visibleFrom="sm"
          >
            {pageTitle}
          </Text>
        </Group>
  
        <Group gap={6} wrap="nowrap">
          <ActionIcon
            component={Link}
            to="/search"
            variant="subtle"
            color="gray"
            aria-label="Search"
          >
            <Search size={18} />
          </ActionIcon>
  
          <ActionIcon
            component={Link}
            to="/notifications"
            variant="subtle"
            color="gray"
            aria-label="Notifications"
          >
            <Bell size={18} />
          </ActionIcon>
  
          <ActionIcon
            variant="subtle"
            color="gray"
            aria-label="Toggle color scheme"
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
  
          <Menu
            position="bottom-end"
            width={250}
            shadow="md"
          >
            <Menu.Target>
              <UnstyledButton aria-label="Account menu">
                <Avatar
                  radius="xl"
                  size={30}
                  color="gray"
                >
                  {user.username.slice(0, 2).toUpperCase()}
                </Avatar>
              </UnstyledButton>
            </Menu.Target>
  
            <Menu.Dropdown>
              <Box px="sm" py="xs">
                <Text fw={600}>
                  {user.username}
                </Text>
  
                <Text c="dimmed" size="xs">
                  {isAdmin ? 'Administrator' : 'User'}
                </Text>
  
                <Group gap={6} mt="xs">
                  <Laptop size={14} />
                  <Text size="xs" c="dimmed">
                    {device.name}
                  </Text>
                </Group>
              </Box>
  
              <Menu.Divider />
  
              <Menu.Item
                component={Link}
                to="/settings"
                leftSection={<Settings size={16} />}
              >
                Settings
              </Menu.Item>
  
              <Menu.Item
                color="red"
                leftSection={<LogOut size={16} />}
                onClick={handleLogout}
              >
                Sign out
              </Menu.Item>
            </Menu.Dropdown>
          </Menu>
        </Group>
      </Group>
    )
  }
  