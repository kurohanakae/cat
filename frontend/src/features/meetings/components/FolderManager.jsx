
import { useState } from 'react'

import {
  ActionIcon,
  Alert,
  Button,
  Group,
  Loader,
  Modal,
  Paper,
  Stack,
  Text,
  TextInput,
  Title,
} from '@mantine/core'

import { notifications } from '@mantine/notifications'

import {
  Folder,
  FolderPlus,
  Pencil,
  Trash2,
} from 'lucide-react'

import {
  useFolders,
  useFolderMutation,
} from '../hooks/useFolders'


export default function FolderManager() {

  const folders = useFolders()
  const mutation = useFolderMutation()

  const [dialog, setDialog] = useState(null)
  const [name, setName] = useState('')
  const [error, setError] = useState('')


  function openDialog(operation, folder = null) {

    setError('')

    setName(folder?.name || '')

    setDialog({
      operation,
      folder,
    })

    folders.refetch()

  }


  async function handleSubmit(event) {

    event.preventDefault()

    if (!dialog || mutation.isPending) return

    setError('')

    if (
      dialog.operation !== 'remove' &&
      !name.trim()
    ) {

      setError('Folder name is required.')

      return

    }

    try {

      await mutation.mutateAsync({

        operation: dialog.operation,

        id: dialog.folder?.id,

        name: name.trim(),

      })

      notifications.show({

        title: 'Folder updated',

        message: 'Folder operation completed.',

        color: 'green',

      })

      setDialog(null)

    } catch (err) {

      const data = err.response?.data

      setError(

        data?.detail ||

        (
          Array.isArray(data?.name)
            ? data.name.join(' ')
            : data?.name
        ) ||

        'Unable to update folder.'

      )

    }

  }


  return (

    <Paper withBorder p="md">

      <Stack gap="md">

        <Group justify="space-between">

          <Group gap="xs">

            <Folder size={19} />

            <Title order={4}>
              Custom folders
            </Title>

          </Group>

          <Button

            variant="default"

            size="xs"

            leftSection={
              <FolderPlus size={16} />
            }

            onClick={() =>
              openDialog('create')
            }

          >
            New folder
          </Button>

        </Group>

        {folders.isLoading && (

          <Loader size="sm" />

        )}

        {folders.isError && (

          <Alert color="red">

            Unable to load folders.

          </Alert>

        )}

        {folders.isSuccess &&
          folders.data.length === 0 && (

          <Text size="sm" c="dimmed">

            No custom folders yet.

          </Text>

        )}

        {(folders.data || []).map(folder => (

          <Group

            key={folder.id}

            justify="space-between"

            wrap="nowrap"

            p="xs"

            style={{

              border: '1px solid var(--cat-border)',

              borderRadius: 6,

            }}

          >

            <Group gap="sm">

              <Folder size={20} />

              <div>

                <Text size="sm" fw={500}>
                  {folder.name}
                </Text>

                <Text size="xs" c="dimmed">
                  {folder.meeting_count} active meetings
                </Text>

              </div>

            </Group>

            <Group gap="xs" wrap="nowrap">

              <ActionIcon

                variant="subtle"

                color="gray"

                aria-label="Rename folder"

                onClick={() =>
                  openDialog('rename', folder)
                }

              >

                <Pencil size={15} />

              </ActionIcon>

              <ActionIcon

                variant="subtle"

                color="red"

                aria-label="Delete empty folder"

                disabled={folder.meeting_count > 0}

                onClick={() =>
                  openDialog('remove', folder)
                }

              >

                <Trash2 size={15} />

              </ActionIcon>

            </Group>

          </Group>

        ))}

      </Stack>

      <Modal

        opened={Boolean(dialog)}

        onClose={() => setDialog(null)}

        centered

        title={

          dialog?.operation === 'remove'

            ? 'Delete folder'

            : dialog?.operation === 'rename'

              ? 'Rename folder'

              : 'Create folder'

        }

        closeOnClickOutside={!mutation.isPending}

        closeOnEscape={!mutation.isPending}

        withCloseButton={!mutation.isPending}

      >

        <form onSubmit={handleSubmit}>

          <Stack gap="md">

            {dialog?.operation === 'remove' ? (

              <Text size="sm">

                Delete "{dialog.folder?.name}"?

                Only empty folders can be deleted.

              </Text>

            ) : (

              <TextInput

                label="Folder name"

                placeholder="Engineering Weekly"

                value={name}

                maxLength={100}

                required

                disabled={mutation.isPending}

                onChange={event =>
                  setName(event.currentTarget.value)
                }

              />

            )}

            {error && (

              <Alert color="red">
                {error}
              </Alert>

            )}

            <Group justify="flex-end">

              <Button

                type="button"

                variant="default"

                disabled={mutation.isPending}

                onClick={() => setDialog(null)}

              >

                Cancel

              </Button>

              <Button

                type="submit"

                loading={mutation.isPending}

                color={

                  dialog?.operation === 'remove'

                    ? 'red'

                    : undefined

                }

              >

                {

                  dialog?.operation === 'remove'

                    ? 'Delete'

                    : 'Save'

                }

              </Button>

            </Group>

          </Stack>

        </form>

      </Modal>

    </Paper>

  )

}
