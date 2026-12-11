import { Alert, Loader, Stack, Title, Text } from '@mantine/core'
import { useWorkspaceData,useWorkspaceFilters } from '../features/meetings/api/workspaceApi'
import { ActionTable } from '../features/meetings/components/ActionItemsTab'
export default function NotificationsPage(){const q=useWorkspaceData('dashboard',useWorkspaceFilters(),{refetchInterval:60000});return <Stack><Title order={2}>Notifications</Title><Text size="sm" c="dimmed">Live due-soon and overdue actions; no email is sent from this screen.</Text>{q.isLoading?<Loader/>:q.isError?<Alert color="red">Unable to load notifications.</Alert>:<ActionTable rows={q.data.urgent}/>}</Stack>}
