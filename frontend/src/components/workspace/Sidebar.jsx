import {
    Button,
    Divider,
    NavLink,
    Stack,
    Text,
  } from '@mantine/core'
  
  import {
    Plus,
    LayoutDashboard,
    FileText,
    ChartNoAxesCombined,
    Network,
    Sparkles,
    Settings,
  } from 'lucide-react'
  
  import {
    Link,
    useLocation,
  } from 'react-router-dom'
  
  import { useAuth } from '../../core/auth/useAuth'
  import SidebarFilters from './SidebarFilters'
  
  export default function Sidebar({ onNavigate }) {
    const { isAdmin } = useAuth()
    const location = useLocation()
  
    const items = [
      {
        label: 'Dashboard',
        path: '/',
        icon: LayoutDashboard,
      },
      {
        label: 'Minutes',
        path: '/minutes',
        icon: FileText,
      },
      {
        label: 'Analytics',
        path: '/analytics',
        icon: ChartNoAxesCombined,
      },
      {
        label: 'Graph',
        path: '/graph',
        icon: Network,
      },
      {
        label: 'Ask AI',
        path: '/ai',
        icon: Sparkles,
        adminOnly: true,
      },
    ]
  
    function isActive(path) {
      if (path === '/') {
        return location.pathname === '/'
      }
  
      return (
        location.pathname === path ||
        location.pathname.startsWith(`${path}/`)
      )
    }
  
    return (
      <Stack
        h="100%"
        gap="md"
        className="cat-sidebar"
      >
        <Button
          component={Link}
          to="/minutes/new"
          fullWidth
          leftSection={<Plus size={16} />}
          onClick={onNavigate}
        >
          New MoM
        </Button>
  
        <Stack gap={4}>
          <Text size="xs" fw={600} c="dimmed" mb={4}>
            WORKSPACE
          </Text>
  
          {items
            .filter((item) => !item.adminOnly || isAdmin)
            .map((item) => {
              const Icon = item.icon
  
              return (
                <NavLink
                  key={item.path}
                  component={Link}
                  to={item.path + location.search}
                  label={item.label}
                  leftSection={<Icon size={17} />}
                  active={isActive(item.path)}
                  className="cat-nav-link"
                  onClick={onNavigate}
                />
              )
            })}
        </Stack>
  
        <Divider />
  
        <SidebarFilters />
  
        <Stack gap={4} mt="auto">
          <Divider />
  
          <NavLink
            component={Link}
            to="/settings"
            label="Settings"
            leftSection={<Settings size={17} />}
            active={isActive('/settings')}
            className="cat-nav-link"
            onClick={onNavigate}
          />
  
          <Text size="xs" c="dimmed" px={12}>
            Kafka · v0.1.0
          </Text>
        </Stack>
      </Stack>
    )
  }
  