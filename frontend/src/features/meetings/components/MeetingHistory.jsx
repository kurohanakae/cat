
import { useState } from 'react'

import {
  Accordion,
  Alert,
  Badge,
  Box,
  Button,
  Center,
  Code,
  Group,
  Loader,
  Pagination,
  Paper,
  SimpleGrid,
  Stack,
  Text,
  Timeline,
  Title,
} from '@mantine/core'

import {
  History,
  Lock,
  Pencil,
  FilePlus,
  Trash2,
  RotateCcw,
  ShieldAlert,
  CircleCheck,
  Paperclip,
  Monitor,
  UserRound,
} from 'lucide-react'

import {
  useMeetingHistory,
} from '../hooks/useMeetings'

import {
  getApiError,
} from '../../../core/api/apiError'


const eventLabels = {

  created: 'Meeting created',

  edited: 'Meeting edited',

  deleted: 'Meeting deleted',

  restored: 'Meeting restored',

  delete_denied: 'Delete attempt denied',

  action_completed: 'Action completed',

  action_reopened: 'Action reopened',

  evidence_added: 'Evidence added',

  evidence_removed: 'Evidence removed',

}


const eventIcons = {

  created: FilePlus,

  edited: Pencil,

  deleted: Trash2,

  restored: RotateCcw,

  delete_denied: ShieldAlert,

  action_completed: CircleCheck,

  action_reopened: RotateCcw,

  evidence_added: Paperclip,

  evidence_removed: Trash2,

}


function formatTimestamp(value) {

  if (!value) return '—'

  return new Date(value).toLocaleString(

    'en-GB',

    {

      timeZone: 'Asia/Jakarta',

      day: '2-digit',

      month: 'short',

      year: 'numeric',

      hour: '2-digit',

      minute: '2-digit',

      second: '2-digit',

      hour12: false,

    }

  )

}


function formatValue(value) {

  if (
    value === null ||
    value === undefined ||
    value === ''
  ) {

    return '—'

  }

  if (typeof value === 'object') {

    return JSON.stringify(
      value,
      null,
      2
    )

  }

  return String(value)

}


function formatField(field) {

  return String(field || 'Change')

    .replaceAll('_', ' ')

    .replaceAll('.', ' / ')

    .replace(/^./, value =>
      value.toUpperCase()
    )

}


function ChangeValue({ label, value }) {

  return (

    <Box style={{ minWidth: 0 }}>

      <Text
        size="xs"
        c="dimmed"
        mb={5}
      >
        {label}
      </Text>

      <Code
        block
        style={{
          whiteSpace: 'pre-wrap',
          overflowWrap: 'anywhere',
          maxHeight: 300,
          overflow: 'auto',
        }}
      >
        {formatValue(value)}
      </Code>

    </Box>

  )

}


export default function MeetingHistory({
  meetingId,
}) {

  const [page, setPage] = useState(1)

  const history = useMeetingHistory(

    meetingId,

    { page }

  )

  const records = history.data?.results || []

  const totalPages = Math.max(

    1,

    Math.ceil(
      (history.data?.count || 0) / 20
    )

  )


  return (

    <Paper
      withBorder
      p="lg"
      className="cat-paper"
    >

      <Stack gap="xl">

        <Group justify="space-between">

          <Group gap="sm">

            <History size={21} />

            <Title order={4}>
              Meeting history
            </Title>

          </Group>

          <Badge
            variant="outline"
            color="gray"
            leftSection={<Lock size={11} />}
          >
            Read-only
          </Badge>

        </Group>

        <Alert
          color="gray"
          variant="light"
          icon={<Lock size={17} />}
        >

          <Text size="sm">
            History is recorded automatically.
            Entries cannot be edited or deleted
            through CAT, including by admins.
          </Text>

        </Alert>

        <Group justify="space-between">

          <Text size="sm" c="dimmed">
            {history.data?.count || 0} recorded events
          </Text>

          <Button
            variant="default"
            size="xs"
            loading={history.isFetching}
            onClick={() => history.refetch()}
          >
            Refresh
          </Button>

        </Group>

        {history.isLoading && (

          <Center mih={150}>
            <Loader />
          </Center>

        )}

        {history.isError && (

          <Alert color="red">
            {getApiError(history.error).message}
          </Alert>

        )}

        {history.isSuccess &&
          records.length === 0 && (

          <Center mih={150}>

            <Stack align="center">

              <History
                size={40}
                strokeWidth={1.3}
              />

              <Text c="dimmed" size="sm">
                No history recorded.
              </Text>

            </Stack>

          </Center>

        )}

        {records.length > 0 && (

          <Timeline
            active={-1}
            bulletSize={34}
            lineWidth={1}
          >

            {records.map(log => {

              const EventIcon =
                eventIcons[log.event] ||
                History

              const changes = Array.isArray(
                log.changes
              )
                ? log.changes
                : []

              return (

                <Timeline.Item

                  key={log.id}

                  bullet={
                    <EventIcon size={16} />
                  }

                  title={

                    <Group gap="xs">

                      <Text fw={600} size="sm">

                        {
                          eventLabels[log.event] ||
                          log.event
                        }

                      </Text>

                      <Badge
                        size="xs"
                        color="gray"
                        variant="light"
                      >
                        Rev. {log.revision}
                      </Badge>

                    </Group>

                  }

                >

                  <Stack gap="xs" mt={8}>

                    <Group gap="md">

                      <Group gap={5}>

                        <UserRound size={14} />

                        <Text
                          size="xs"
                          c="dimmed"
                        >
                          {log.actor_name}
                        </Text>

                      </Group>

                      <Group gap={5}>

                        <Monitor size={14} />

                        <Text
                          size="xs"
                          c="dimmed"
                        >
                          {log.device_name}
                        </Text>

                      </Group>

                    </Group>

                    <Text size="xs" c="dimmed">
                      {formatTimestamp(log.created_at)}
                      {' WIB'}
                    </Text>

                    {changes.length > 0 && (

                      <Accordion
                        variant="contained"
                        radius="sm"
                      >

                        <Accordion.Item value="changes">

                          <Accordion.Control>

                            <Text size="sm">

                              View changes
                              {' '}
                              ({changes.length})

                            </Text>

                          </Accordion.Control>

                          <Accordion.Panel>

                            <Stack gap="md">

                              {changes.map(
                                (change, index) => (

                                  <Paper
                                    key={index}
                                    withBorder
                                    p="sm"
                                  >

                                    <Stack gap="sm">

                                      <Text
                                        size="sm"
                                        fw={500}
                                      >

                                        {
                                          formatField(
                                            change.field
                                          )
                                        }

                                      </Text>

                                      <SimpleGrid
                                        cols={{
                                          base: 1,
                                          sm: 2,
                                        }}
                                      >

                                        <ChangeValue
                                          label="Before"
                                          value={change.before}
                                        />

                                        <ChangeValue
                                          label="After"
                                          value={change.after}
                                        />

                                      </SimpleGrid>

                                    </Stack>

                                  </Paper>

                                )
                              )}

                            </Stack>

                          </Accordion.Panel>

                        </Accordion.Item>

                      </Accordion>

                    )}

                  </Stack>

                </Timeline.Item>

              )

            })}

          </Timeline>

        )}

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

    </Paper>

  )

}
