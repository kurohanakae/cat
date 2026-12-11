
import { useState } from 'react'

import {
  Alert,
  Badge,
  Button,
  Center,
  Group,
  Loader,
  Stack,
  Text,
  Title,
  Box,
} from '@mantine/core'

import { notifications } from '@mantine/notifications'

import {
  ArrowLeft,
  Save,
  AlertCircle,
  RefreshCw,
} from 'lucide-react'

import {
  useNavigate,
  useParams,
} from 'react-router-dom'

import { useAuth } from '../core/auth/useAuth'

import {
  getApiError,
} from '../core/api/apiError'

import {
  useMeeting,
  useCreateMeeting,
  useUpdateMeeting,
} from '../features/meetings/hooks/useMeetings'

import {
  createMeetingForm,
  buildMeetingPayload,
  meetingToForm,
} from '../features/meetings/utils/meetingForm'

import MeetingInformation from
  '../features/meetings/components/MeetingInformation'

import AttendeesSection from
  '../features/meetings/components/AttendeesSection'

import AgendaSection from
  '../features/meetings/components/AgendaSection'

import ActionItemsSection from
  '../features/meetings/components/ActionItemsSection'


function Editor({
  initialMeeting,
  reloadMeeting,
}) {

  const navigate = useNavigate()

  const { isAdmin, device } = useAuth()

  const createMutation = useCreateMeeting()
  const updateMutation = useUpdateMeeting()

  const [form, setForm] = useState(() =>
    initialMeeting
      ? meetingToForm(initialMeeting)
      : createMeetingForm()
  )

  const [error, setError] = useState(null)
  const [dirty, setDirty] = useState(false)
  const [reloading, setReloading] = useState(false)

  const isEditing = Boolean(form.id)

  const saving =
    createMutation.isPending ||
    updateMutation.isPending


  function updateField(key, value) {

    setForm(previous => ({
      ...previous,
      [key]: value,
    }))

    setDirty(true)

  }


  function validateForm() {

    if (!form.subject.trim()) {
      return 'Meeting subject is required.'
    }

    if (!form.date) {
      return 'Meeting date is required.'
    }

    if (
      form.start_time &&
      form.end_time &&
      form.end_time <= form.start_time
    ) {
      return 'End time must be after start time.'
    }

    for (const row of form.attendees) {

      if (
        !row.name.trim() &&
        (
          row.id ||
          row.email.trim() ||
          row.division_name.trim()
        )
      ) {
        return 'Please enter the attendee name.'
      }

    }

    for (const row of form.agenda_items) {

      if (row.id && !row.topic.trim()) {
        return 'Please enter the agenda topic or remove the row.'
      }

    }

    for (const action of form.action_items) {

      const hasContent =
        action.discussion.trim() ||
        action.solution.trim()

      const hasAdditionalData =
        action.id ||
        action.due_date ||
        action.remarks.trim() ||
        action.pic_emails.trim() ||
        action.priority !== 'medium' ||
        action.status !== 'open' ||
        action.reminder_minutes !== 0 ||
        action.assignments.some(person =>
          person.name.trim() ||
          person.email.trim()
        )

      if (!hasContent && hasAdditionalData) {
        return 'Every action needs a discussion or solution.'
      }

      for (const person of action.assignments) {

        if (
          person.email.trim() &&
          !person.name.trim()
        ) {
          return 'Please enter the PIC name.'
        }

      }

    }

    return null

  }


  async function handleSave(event) {

    event.preventDefault()

    if (saving) return

    setError(null)

    const validationError = validateForm()

    if (validationError) {

      setError({
        type: 'validation',
        message: validationError,
        details: [],
      })

      window.scrollTo({
        top: 0,
        behavior: 'smooth',
      })

      return

    }

    try {

      const payload = buildMeetingPayload(form)

      const meeting = isEditing

        ? await updateMutation.mutateAsync({
            id: form.id,
            data: payload,
          })

        : await createMutation.mutateAsync(
            payload
          )

      setForm(meetingToForm(meeting))
      setDirty(false)

      notifications.show({
        title: 'Meeting saved',
        message:
          `${meeting.number} · Revision ${meeting.revision}`,
        color: 'green',
      })

      if (!isEditing) {

        navigate(
          `/minutes/${meeting.id}/edit`,
          { replace: true }
        )

      }

    } catch (err) {

      setError(getApiError(err))

      window.scrollTo({
        top: 0,
        behavior: 'smooth',
      })

    }

  }


  async function handleReload() {

    if (!reloadMeeting) return

    const confirmed = window.confirm(
      'Load the latest meeting? Unsaved changes will be discarded.'
    )

    if (!confirmed) return

    setReloading(true)

    try {

      const latest = await reloadMeeting()

      setForm(meetingToForm(latest))
      setDirty(false)
      setError(null)

    } catch (err) {

      setError(getApiError(err))

    } finally {

      setReloading(false)

    }

  }


  function handleCancel() {

    if (dirty) {

      const confirmed = window.confirm(
        'Discard unsaved changes?'
      )

      if (!confirmed) return

    }

    navigate('/minutes')

  }


  return (

    <Box
      maw={1100}
      mx="auto"
    >

      <form onSubmit={handleSave}>

        <Stack gap="lg">

          <Group justify="space-between">

            <Group gap="sm">

              <Button
                variant="subtle"
                color="gray"
                leftSection={<ArrowLeft size={16} />}
                onClick={handleCancel}
                disabled={saving}
              >
                Minutes
              </Button>

              {isEditing && (

                <Badge
                  variant="light"
                  color="gray"
                >
                  Revision {form.revision}
                </Badge>

              )}

            </Group>

            <Button
              type="submit"
              loading={saving}
              disabled={reloading}
              leftSection={<Save size={16} />}
            >
              Save Minutes
            </Button>

          </Group>

          <div>

            <Title order={2}>

              {
                isEditing
                  ? 'Edit Minutes'
                  : 'Minutes Meeting'
              }

            </Title>

            <Text size="sm" c="dimmed">

              {
                isEditing
                  ? form.number
                  : 'Create a new meeting record.'
              }

            </Text>

            <Text size="xs" c="dimmed" mt={4}>
              Device: {device?.name || 'Unknown'}
            </Text>

          </div>

          {error && (

            <Alert
              color={
                error.type === 'conflict'
                  ? 'orange'
                  : 'red'
              }
              icon={<AlertCircle size={18} />}
              title={
                error.type === 'conflict'
                  ? 'Revision conflict'
                  : 'Unable to save meeting'
              }
            >

              <Stack gap="xs">

                <Text size="sm">
                  {error.message}
                </Text>

                {(error.details || []).map(
                  (detail, index) => (

                    <Text size="xs" key={index}>
                      {detail}
                    </Text>

                  )
                )}

                {error.type === 'conflict' && (

                  <>

                    <Text size="xs">
                      Your unsaved changes are still
                      in this editor. Review them
                      before loading the latest version.
                    </Text>

                    <Group>

                      <Button
                        size="xs"
                        variant="outline"
                        color="orange"
                        loading={reloading}
                        onClick={handleReload}
                        leftSection={
                          <RefreshCw size={14} />
                        }
                      >
                        Load latest version
                      </Button>

                    </Group>

                  </>

                )}

              </Stack>

            </Alert>

          )}

          <fieldset
            disabled={saving || reloading}
            style={{
              border: 0,
              padding: 0,
              margin: 0,
              minWidth: 0,
            }}
          >

            <Stack gap="lg">

              <MeetingInformation
                form={form}
                onChange={updateField}
              />

              <AttendeesSection
                rows={form.attendees}
                onChange={rows =>
                  updateField('attendees', rows)
                }
              />

              <AgendaSection
                rows={form.agenda_items}
                onChange={rows =>
                  updateField('agenda_items', rows)
                }
              />

              <ActionItemsSection
                rows={form.action_items}
                isAdmin={isAdmin}
                onChange={rows =>
                  updateField('action_items', rows)
                }
              />

            </Stack>

          </fieldset>

          <Group justify="space-between">

            <Text size="xs" c="dimmed">

              {
                dirty
                  ? 'Unsaved changes'
                  : isEditing
                    ? 'Meeting loaded'
                    : 'New meeting'
              }

            </Text>

            <Group>

              <Button
                variant="default"
                onClick={handleCancel}
                disabled={saving}
              >
                Cancel
              </Button>

              <Button
                type="submit"
                loading={saving}
                disabled={reloading}
                leftSection={<Save size={16} />}
              >
                Save Minutes
              </Button>

            </Group>

          </Group>

        </Stack>

      </form>

    </Box>

  )

}


export default function MeetingEditorPage() {

  const { meetingId } = useParams()

  const meeting = useMeeting(meetingId)

  if (!meetingId) {

    return <Editor key="new-meeting" />

  }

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
        icon={<AlertCircle size={18} />}
        title="Unable to load meeting"
      >
        {
          getApiError(meeting.error || {}).message
        }
      </Alert>

    )

  }

  return (

    <Editor
      key={meetingId}
      initialMeeting={meeting.data}
      reloadMeeting={async () => {

        const result = await meeting.refetch({
          throwOnError: true,
        })

        return result.data

      }}
    />

  )

}
