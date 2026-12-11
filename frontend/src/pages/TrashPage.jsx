
import { useState } from 'react'

import {
  Alert,
  Badge,
  Box,
  Button,
  Center,
  Group,
  Loader,
  Modal,
  Pagination,
  Paper,
  Stack,
  Text,
  Title,
} from '@mantine/core'

import { notifications } from '@mantine/notifications'

import {
  Trash2,
  RotateCcw,
  History,
  ShieldCheck,
  ArrowLeft,
  CalendarDays,
  Users,
  Paperclip,
} from 'lucide-react'

import { Link } from 'react-router-dom'

import { useAuth } from '../core/auth/useAuth'

import {
  getApiError,
} from '../core/api/apiError'

import {
  useDeletedMeetings,
  useRestoreMeeting,
} from '../features/meetings/hooks/useMeetings'

import {
  formatDate,
} from '../features/meetings/utils/meetingDisplay'

import MeetingHistory from
  '../features/meetings/components/MeetingHistory'


function formatTimestamp(value) {

  if (!value) return 'Unknown'

  return new Date(value).toLocaleString(
    'en-GB',
    {
      timeZone: 'Asia/Jakarta',
      dateStyle: 'medium',
      timeStyle: 'short',
    }
  ) + ' WIB'

}


function DeletedMeetingCard({
  meeting,
  onRestore,
  onHistory,
  busy,
}) {

  const actions = meeting.action_items || []

  const evidenceCount = actions.reduce(
    (total, action) =>
      total + (action.evidence_count || 0),
    0
  )

  return (

    <Paper
      withBorder
      p="lg"
      className="cat-paper"
    >

      <Stack gap="md">

        <Group justify="space-between">

          <Text size="xs" c="dimmed" fw={600}>
            {meeting.number}
          </Text>

          <Badge
            color="gray"
            variant="light"
          >
            Deleted
          </Badge>

        </Group>

        <Title order={4}>
          {meeting.subject}
        </Title>

        <Group gap="xs">

          {meeting.division_name && (

            <Badge
              variant="outline"
              color="gray"
            >
              {meeting.division_name}
            </Badge>

          )}

          {meeting.plant_name && (

            <Badge
              variant="outline"
              color="gray"
            >
              {meeting.plant_name}
            </Badge>

          )}

        </Group>

        <Group gap="xs">

          <CalendarDays size={16} />

          <Text size="sm" c="dimmed">
            {formatDate(meeting.date)}
          </Text>

        </Group>

        <Group gap="lg">

          <Group gap={6}>

            <Users size={16} />

            <Text size="sm" c="dimmed">
              {(meeting.attendees || []).length}
              {' attendees'}
            </Text>

          </Group>

          <Group gap={6}>

            <Paperclip size={16} />

            <Text size="sm" c="dimmed">
              {evidenceCount} evidence
            </Text>

          </Group>

        </Group>

        <Box>

          <Text size="xs" c="dimmed">
            Deleted at
          </Text>

          <Text size="sm">
            {formatTimestamp(meeting.deleted_at)}
          </Text>

        </Box>

        <Group justify="space-between">

          <Text size="xs" c="dimmed">
            Revision {meeting.revision}
          </Text>

          <Group gap="xs">

            <Button
              variant="default"
              size="xs"
              disabled={busy}
              leftSection={<History size={15} />}
              onClick={() => onHistory(meeting)}
            >
              History
            </Button>

            <Button
              variant="light"
              color="green"
              size="xs"
              disabled={busy}
              leftSection={<RotateCcw size={15} />}
              onClick={() => onRestore(meeting)}
            >
              Restore
            </Button>

          </Group>

        </Group>

      </Stack>

    </Paper>

  )

}


export default function TrashPage() {

  const { isAdmin } = useAuth()

  const [page, setPage] = useState(1)

  const [selectedMeeting, setSelectedMeeting] =
    useState(null)

  const [historyMeeting, setHistoryMeeting] =
    useState(null)

  const [error, setError] = useState(null)

  const meetings = useDeletedMeetings(
    { page },
    isAdmin
  )

  const restoreMutation = useRestoreMeeting()

  const records = meetings.data?.results || []

  const totalPages = Math.max(
    1,
    Math.ceil(
      (meetings.data?.count || 0) / 20
    )
  )


  async function handleRestore() {

    if (
      !selectedMeeting ||
      restoreMutation.isPending
    ) return

    setError(null)

    try {

      const restored =
        await restoreMutation.mutateAsync({

          id: selectedMeeting.id,

          revision:
            selectedMeeting.revision,

        })

      notifications.show({

        title: 'Meeting restored',

        message:
          `${restored.number} · Revision ${restored.revision}`,

        color: 'green',

      })

      setSelectedMeeting(null)

      if (records.length === 1 && page > 1) {

        setPage(page - 1)

      }

    } catch (err) {

      setError(getApiError(err))

    }

  }


  if (!isAdmin) {

    return (

      <Alert color="red" title="Access denied">

        Only administrators can access Trash.

      </Alert>

    )

  }


  return (

    <Box maw={1100} mx="auto">

      <Stack gap="lg">

        <Group justify="space-between">

          <Button
            component={Link}
            to="/minutes"
            variant="subtle"
            color="gray"
            leftSection={<ArrowLeft size={16} />}
          >
            Minutes
          </Button>

          <Badge
            variant="outline"
            color="gray"
          >
            Admin only
          </Badge>

        </Group>

        <Group gap="sm">

          <Trash2 size={26} />

          <Title order={2}>
            Trash
          </Title>

        </Group>

        <Text size="sm" c="dimmed">

          Restore deleted meeting records.

        </Text>

        <Alert
          color="gray"
          icon={<ShieldCheck size={18} />}
          title="Protected records"
        >

          Deleted meetings retain their attendees,
          action items, evidence, and audit history.

          Permanent deletion is not available.

        </Alert>

        <Group justify="space-between">

          <Text size="sm" c="dimmed">

            {meetings.data?.count || 0}
            {' deleted meetings'}

          </Text>

          <Button
            size="xs"
            variant="default"
            loading={meetings.isFetching}
            onClick={() => meetings.refetch()}
          >
            Refresh
          </Button>

        </Group>

        {meetings.isLoading && (

          <Center mih={250}>

            <Loader />

          </Center>

        )}

        {meetings.isError && (

          <Alert color="red">

            <Stack gap="xs">

              {getApiError(meetings.error).message}

              <Group>

                <Button
                  variant="default"
                  size="xs"
                  onClick={() => setPage(1)}
                >
                  First page
                </Button>

                <Button
                  variant="default"
                  size="xs"
                  onClick={() => meetings.refetch()}
                >
                  Retry
                </Button>

              </Group>

            </Stack>

          </Alert>

        )}

        {meetings.isSuccess &&
          records.length === 0 && (

          <Paper withBorder p={50}>

            <Stack align="center">

              <Trash2
                size={44}
                strokeWidth={1.3}
              />

              <Title order={4}>
                Trash is empty
              </Title>

              <Text size="sm" c="dimmed">
                Deleted meetings will appear here.
              </Text>

            </Stack>

          </Paper>

        )}

        {records.map(meeting => (

          <DeletedMeetingCard

            key={meeting.id}

            meeting={meeting}

            busy={restoreMutation.isPending}

            onRestore={record => {

              setError(null)

              setSelectedMeeting(record)

            }}

            onHistory={setHistoryMeeting}

          />

        ))}

        {totalPages > 1 && (

          <Group justify="center">

            <Pagination

              value={page}

              total={totalPages}

              onChange={setPage}

            />

          </Group>

        )}

      </Stack>

      <Modal

        opened={Boolean(selectedMeeting)}

        onClose={() => setSelectedMeeting(null)}

        title="Restore meeting"

        centered

        closeOnClickOutside={
          !restoreMutation.isPending
        }

        closeOnEscape={
          !restoreMutation.isPending
        }

        withCloseButton={
          !restoreMutation.isPending
        }

      >

        <Stack gap="md">

          <Text size="sm">

            Restore {selectedMeeting?.number}?

          </Text>

          <Text size="sm" c="dimmed">

            The meeting and its related records
            will become available in Minutes again.

          </Text>

          {error && (

            <Alert color="red">

              <Stack gap="xs">

                {error.message}

                {error.type === 'conflict' && (

                  <Button
                    size="xs"
                    variant="default"
                    onClick={() => {

                      setSelectedMeeting(null)

                      meetings.refetch()

                    }}
                  >
                    Refresh records
                  </Button>

                )}

              </Stack>

            </Alert>

          )}

          <Group justify="flex-end">

            <Button

              variant="default"

              disabled={restoreMutation.isPending}

              onClick={() =>
                setSelectedMeeting(null)
              }

            >
              Cancel
            </Button>

            <Button

              color="green"

              loading={restoreMutation.isPending}

              onClick={handleRestore}

            >
              Restore
            </Button>

          </Group>

        </Stack>

      </Modal>

      <Modal

        opened={Boolean(historyMeeting)}

        onClose={() => setHistoryMeeting(null)}

        title={`History - ${historyMeeting?.number || ''}`}

        size="xl"

        centered

      >

        {historyMeeting && (

          <MeetingHistory

            key={historyMeeting.id}

            meetingId={historyMeeting.id}

          />

        )}

      </Modal>

    </Box>

  )

}
