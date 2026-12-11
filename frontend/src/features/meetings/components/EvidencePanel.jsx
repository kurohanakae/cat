
import { useState } from 'react'

import {
  Alert,
  Badge,
  Button,
  FileInput,
  Group,
  Loader,
  Paper,
  Select,
  Stack,
  Text,
  Textarea,
  Title,
  ActionIcon,
  Divider,
  Modal,
  Box,
} from '@mantine/core'

import { notifications } from '@mantine/notifications'

import {
  Paperclip,
  Upload,
  Download,
  Trash2,
  CircleCheck,
  RotateCcw,
  Lock,
  Image,
  Video,
  Mic,
  FileText,
  NotebookPen,
} from 'lucide-react'

import { useAuth } from '../../../core/auth/useAuth'

import {
  getApiError,
} from '../../../core/api/apiError'

import {
  useEvidence,
  useEvidenceMutation,
} from '../hooks/useEvidence'


const evidenceTypes = [

  { value: 'photo', label: 'Photo' },

  { value: 'video', label: 'Video' },

  { value: 'audio', label: 'Audio' },

  { value: 'file', label: 'Document / File' },

  { value: 'note', label: 'Note' },

]


const acceptedFiles = {

  photo: '.jpg,.jpeg,.png,.webp,.gif',

  video: '.mp4,.mov,.webm,.m4v',

  audio: '.mp3,.wav,.m4a,.ogg',

  file: '.pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.txt,.csv',

}


const evidenceIcons = {

  photo: Image,

  video: Video,

  audio: Mic,

  file: FileText,

  note: NotebookPen,

}


function formatFileSize(bytes) {

  if (!bytes) return ''

  if (bytes < 1024) {

    return `${bytes} B`

  }

  if (bytes < 1024 * 1024) {

    return `${(bytes / 1024).toFixed(1)} KB`

  }

  return (
    `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  )

}


function formatTimestamp(value) {

  if (!value) return '—'

  return new Date(value).toLocaleString(
    'en-GB',
    {
      timeZone: 'Asia/Jakarta',
      dateStyle: 'medium',
      timeStyle: 'short',
    }
  )

}


export default function EvidencePanel({
  meeting,
  action,
}) {

  const { isAdmin } = useAuth()

  const evidence = useEvidence(action.id)

  const mutation = useEvidenceMutation()

  const [evidenceType, setEvidenceType] =
    useState('photo')

  const [file, setFile] = useState(null)

  const [note, setNote] = useState('')

  const [error, setError] = useState(null)

  const [confirmation, setConfirmation] =
    useState(null)


  const records = evidence.data?.results || []

  const isDone = action.status === 'done'

  const canModify = !isDone || isAdmin

  const busy = mutation.isPending

  const revisionMismatch =
    evidence.data &&
    evidence.data.revision !== meeting.revision

  const ready =
    evidence.isSuccess &&
    !evidence.isFetching &&
    !revisionMismatch &&
    !busy


  async function execute(operation, extra = {}) {

    setError(null)

    try {

      const result = await mutation.mutateAsync({

        operation,

        actionId: action.id,

        revision: meeting.revision,

        ...extra,

      })

      notifications.show({

        title: 'Success',

        message:
          result.message ||
          'Evidence updated successfully.',

        color: 'green',

      })

      return true

    } catch (err) {

      setError(getApiError(err))

      return false

    }

  }


  async function handleUpload() {

    if (!ready || !canModify) return

    setError(null)

    if (
      evidenceType === 'note' &&
      !note.trim()
    ) {

      setError({

        message: 'Please enter an evidence note.',

        details: [],

      })

      return

    }

    if (
      evidenceType !== 'note' &&
      !file
    ) {

      setError({

        message: 'Please select a file.',

        details: [],

      })

      return

    }

    if (
      file &&
      file.size > 50 * 1024 * 1024
    ) {

      setError({

        message: 'Maximum file size is 50 MB.',

        details: [],

      })

      return

    }

    const success = await execute(

      'upload',

      {

        evidenceType,

        file:
          evidenceType === 'note'
            ? null
            : file,

        note: note.trim(),

      }

    )

    if (success) {

      setFile(null)

      setNote('')

    }

  }


  async function confirmOperation() {

    if (!confirmation || !ready) return

    const success = await execute(

      confirmation.operation,

      {

        evidenceId:
          confirmation.evidenceId,

      }

    )

    if (success) {

      setConfirmation(null)

    }

  }


  return (

    <Paper
      withBorder
      p="lg"
      className="cat-paper"
    >

      <Stack gap="lg">

        <Group justify="space-between">

          <Group gap="sm">

            <Paperclip size={20} />

            <Title order={4}>
              Evidence
            </Title>

            <Badge
              variant="light"
              color="gray"
            >
              {records.length}
            </Badge>

          </Group>

          {isDone && (

            <Badge color="green">
              Done
            </Badge>

          )}

        </Group>

        <Text size="sm" c="dimmed">
          {action.discussion || action.solution}
        </Text>

        {error && (

          <Alert
            color="red"
            title="Operation failed"
          >

            <Stack gap={4}>

              <Text size="sm">
                {error.message}
              </Text>

              {(error.details || []).map(
                (detail, index) => (

                  <Text
                    key={index}
                    size="xs"
                  >
                    {detail}
                  </Text>

                )
              )}

              {error.type === 'conflict' && (

                <Button
                  size="xs"
                  variant="default"
                  onClick={() =>
                    window.location.reload()
                  }
                >
                  Reload latest meeting
                </Button>

              )}

            </Stack>

          </Alert>

        )}

        {revisionMismatch && (

          <Alert
            color="orange"
            title="Meeting revision changed"
          >

            <Stack gap="xs">

              <Text size="sm">
                Reload the latest meeting before
                modifying evidence.
              </Text>

              <Button
                size="xs"
                variant="default"
                onClick={() =>
                  window.location.reload()
                }
              >
                Reload meeting
              </Button>

            </Stack>

          </Alert>

        )}

        {evidence.isLoading && (

          <Group justify="center" p="lg">

            <Loader size="sm" />

          </Group>

        )}

        {evidence.isError && (

          <Alert color="red">

            <Stack gap="xs">

              Unable to load evidence.

              <Button
                size="xs"
                variant="default"
                onClick={() => evidence.refetch()}
              >
                Retry
              </Button>

            </Stack>

          </Alert>

        )}

        {evidence.isSuccess &&
          records.length === 0 && (

          <Paper
            withBorder
            p="lg"
          >

            <Stack align="center" gap="xs">

              <Paperclip
                size={32}
                strokeWidth={1.3}
              />

              <Text size="sm" c="dimmed">
                No evidence attached.
              </Text>

            </Stack>

          </Paper>

        )}

        {records.map(item => {

          const EvidenceIcon =
            evidenceIcons[item.evidence_type] ||
            FileText

          const cannotRemove =
            !canModify ||
            !ready ||
            (isDone && records.length <= 1)

          return (

            <Paper
              key={item.id}
              withBorder
              p="md"
            >

              <Stack gap="xs">

                <Group
                  wrap="nowrap"
                  align="flex-start"
                >

                  <EvidenceIcon size={22} />

                  <Box
                    style={{
                      flex: 1,
                      minWidth: 0,
                    }}
                  >

                    <Text
                      fw={500}
                      size="sm"
                      style={{
                        overflowWrap: 'anywhere',
                      }}
                    >
                      {
                        item.original_name ||
                        'Evidence note'
                      }
                    </Text>

                    <Text
                      size="xs"
                      c="dimmed"
                    >
                      {
                        formatFileSize(
                          item.file_size
                        )
                      }
                    </Text>

                  </Box>

                  {item.download_url && (

                    <ActionIcon
                      component="a"
                      href={item.download_url}
                      variant="default"
                      aria-label="Download evidence"
                    >
                      <Download size={16} />
                    </ActionIcon>

                  )}

                  <ActionIcon
                    variant="subtle"
                    color="red"
                    disabled={cannotRemove}
                    aria-label="Remove evidence"
                    onClick={() =>

                      setConfirmation({

                        operation: 'remove',

                        evidenceId: item.id,

                        title: 'Remove evidence',

                        description:
                          'Remove this evidence from the action item?',

                      })

                    }
                  >
                    <Trash2 size={16} />
                  </ActionIcon>

                </Group>

                {item.note && (

                  <Text
                    size="sm"
                    style={{
                      whiteSpace: 'pre-wrap',
                      overflowWrap: 'anywhere',
                    }}
                  >
                    {item.note}
                  </Text>

                )}

                <Text size="xs" c="dimmed">

                  {item.uploaded_by_name}
                  {' · '}
                  {item.device_name}

                </Text>

                <Text size="xs" c="dimmed">
                  {formatTimestamp(item.created_at)}
                </Text>

              </Stack>

            </Paper>

          )

        })}

        {canModify ? (

          <>

            <Divider />

            <Title order={5}>
              Attach evidence
            </Title>

            <Select
              label="Evidence type"
              data={evidenceTypes}
              value={evidenceType}
              allowDeselect={false}
              disabled={busy}
              onChange={value => {

                setEvidenceType(value)

                setFile(null)

              }}
            />

            {evidenceType !== 'note' && (

              <FileInput
                label="Select file"
                placeholder="Choose evidence file"
                accept={
                  acceptedFiles[evidenceType]
                }
                value={file}
                onChange={setFile}
                clearable
                disabled={busy}
                description="Maximum file size: 50 MB"
                leftSection={<Paperclip size={16} />}
              />

            )}

            <Textarea
              label={
                evidenceType === 'note'
                  ? 'Evidence note'
                  : 'Description (optional)'
              }
              placeholder="Enter evidence details..."
              value={note}
              onChange={event =>
                setNote(event.currentTarget.value)
              }
              autosize
              minRows={3}
              maxLength={10000}
              disabled={busy}
            />

            <Group>

              <Button
                leftSection={<Upload size={16} />}
                loading={busy}
                disabled={!ready}
                onClick={handleUpload}
              >
                Upload evidence
              </Button>

            </Group>

          </>

        ) : (

          <Alert
            color="gray"
            icon={<Lock size={16} />}
          >
            Evidence on completed actions
            can only be modified by an admin.
          </Alert>

        )}

        <Divider />

        {isAdmin ? (

          <Group justify="flex-end">

            {isDone ? (

              <Button
                variant="outline"
                color="gray"
                leftSection={<RotateCcw size={16} />}
                disabled={!ready}
                onClick={() =>

                  setConfirmation({

                    operation: 'reopen',

                    title: 'Reopen action',

                    description:
                      'Change this action back to Open?',

                  })

                }
              >
                Reopen action
              </Button>

            ) : (

              <Button
                color="green"
                leftSection={<CircleCheck size={17} />}
                disabled={
                  !ready ||
                  records.length === 0
                }
                onClick={() =>

                  setConfirmation({

                    operation: 'complete',

                    title: 'Complete action',

                    description:
                      'Confirm that the attached evidence proves this action has been completed.',

                  })

                }
              >
                Mark as Done
              </Button>

            )}

          </Group>

        ) : (

          <Group gap="xs">

            <Lock size={15} />

            <Text size="xs" c="dimmed">
              Only admins can complete
              or reopen action items.
            </Text>

          </Group>

        )}

        <Modal
          opened={Boolean(confirmation)}
          onClose={() => setConfirmation(null)}
          title={confirmation?.title}
          centered
          closeOnClickOutside={!busy}
          closeOnEscape={!busy}
          withCloseButton={!busy}
        >

          <Stack gap="md">

            <Text size="sm">
              {confirmation?.description}
            </Text>

            <Group justify="flex-end">

              <Button
                variant="default"
                disabled={busy}
                onClick={() =>
                  setConfirmation(null)
                }
              >
                Cancel
              </Button>

              <Button
                color={
                  confirmation?.operation === 'remove'
                    ? 'red'
                    : confirmation?.operation === 'complete'
                      ? 'green'
                      : undefined
                }
                loading={busy}
                disabled={!ready}
                onClick={confirmOperation}
              >
                Confirm
              </Button>

            </Group>

          </Stack>

        </Modal>

      </Stack>

    </Paper>

  )

}
