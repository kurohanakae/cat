
import { useState } from 'react'

import {
  Alert,
  Badge,
  Box,
  Button,
  Center,
  Group,
  Loader,
  Paper,
  Select,
  Stack,
  Tabs,
  Text,
  Title,
} from '@mantine/core'

import {
  ArrowLeft,
  History,
  Paperclip,
  Pencil,
  ListChecks,
} from 'lucide-react'

import {
  Link,
  useParams,
} from 'react-router-dom'

import {
  useMeeting,
} from '../features/meetings/hooks/useMeetings'

import {
  getApiError,
} from '../core/api/apiError'

import {
  getStatusColor,
  getStatusLabel,
} from '../features/meetings/utils/meetingDisplay'

import EvidencePanel from
  '../features/meetings/components/EvidencePanel'

import MeetingHistory from
  '../features/meetings/components/MeetingHistory'


function ActivityContent({ meeting }) {

  const [selectedAction, setSelectedAction] =
    useState(null)

  const actions = meeting.action_items || []

  const actionOptions = actions.map(
    (action, index) => ({

      value: action.id,

      label: (
        `${index + 1}. ` +
        (
          action.discussion ||
          action.solution ||
          'Action item'
        ).slice(0, 100)
      ),

    })
  )

  const action = actions.find(
    item => item.id === selectedAction
  ) || actions[0]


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

          <Button
            component={Link}
            to={`/minutes/${meeting.id}/edit`}
            variant="default"
            leftSection={<Pencil size={16} />}
          >
            Edit minutes
          </Button>

        </Group>

        <Stack gap={5}>

          <Group gap="xs">

            <Text size="sm" c="dimmed">
              {meeting.number}
            </Text>

            <Badge
              variant="light"
              color="gray"
            >
              Revision {meeting.revision}
            </Badge>

          </Group>

          <Title order={2}>
            {meeting.subject}
          </Title>

          <Text size="sm" c="dimmed">
            Evidence, action completion, and
            meeting activity.
          </Text>

        </Stack>

        <Tabs
          defaultValue="evidence"
          keepMounted={false}
        >

          <Tabs.List>

            <Tabs.Tab
              value="evidence"
              leftSection={<Paperclip size={16} />}
            >
              Evidence & actions
            </Tabs.Tab>

            <Tabs.Tab
              value="history"
              leftSection={<History size={16} />}
            >
              History
            </Tabs.Tab>

          </Tabs.List>

          <Tabs.Panel
            value="evidence"
            pt="lg"
          >

            <Stack gap="md">

              {actions.length === 0 ? (

                <Paper withBorder p="xl">

                  <Stack align="center">

                    <ListChecks size={36} />

                    <Text fw={500}>
                      No action items
                    </Text>

                    <Text
                      size="sm"
                      c="dimmed"
                    >
                      Add an action item to this
                      meeting before attaching evidence.
                    </Text>

                    <Button
                      component={Link}
                      to={`/minutes/${meeting.id}/edit`}
                    >
                      Edit minutes
                    </Button>

                  </Stack>

                </Paper>

              ) : (

                <>

                  <Paper withBorder p="md">

                    <Stack gap="sm">

                      <Select

                        label="Select action item"

                        searchable

                        allowDeselect={false}

                        data={actionOptions}

                        value={action.id}

                        onChange={setSelectedAction}

                      />

                      <Group>

                        <Badge
                          variant="light"
                          color={
                            getStatusColor(
                              action.status
                            )
                          }
                        >
                          {
                            getStatusLabel(
                              action.status
                            )
                          }
                        </Badge>

                        <Text
                          size="xs"
                          c="dimmed"
                        >
                          {
                            (action.assignments || [])
                              .map(person => person.name)
                              .join(', ') ||
                            'No PIC assigned'
                          }
                        </Text>

                      </Group>

                    </Stack>

                  </Paper>

                  <EvidencePanel
                    key={action.id}
                    meeting={meeting}
                    action={action}
                  />

                </>

              )}

            </Stack>

          </Tabs.Panel>

          <Tabs.Panel
            value="history"
            pt="lg"
          >

            <MeetingHistory
              meetingId={meeting.id}
            />

          </Tabs.Panel>

        </Tabs>

      </Stack>

    </Box>

  )

}


export default function MeetingActivityPage() {

  const { meetingId } = useParams()

  const meeting = useMeeting(meetingId)

  if (meeting.isLoading) {

    return (

      <Center mih={300}>
        <Loader />
      </Center>

    )

  }

  if (meeting.isError || !meeting.data) {

    return (

      <Alert
        color="red"
        title="Unable to load meeting"
      >

        <Stack gap="sm">

          <Text size="sm">
            {
              getApiError(
                meeting.error || {}
              ).message
            }
          </Text>

          <Group>

            <Button
              variant="default"
              onClick={() => meeting.refetch()}
            >
              Retry
            </Button>

          </Group>

        </Stack>

      </Alert>

    )

  }

  return (

    <ActivityContent
      key={meetingId}
      meeting={meeting.data}
    />

  )

}
