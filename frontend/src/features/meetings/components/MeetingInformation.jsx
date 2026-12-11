
import {
  Paper,
  Stack,
  Title,
  Text,
  TextInput,
  Textarea,
  Select,
  SimpleGrid,
} from '@mantine/core'

import {
  useDivisions,
  usePlants,
} from '../../organization/hooks/useOrganization'

import {
  useFolders,
} from '../hooks/useFolders'


export default function MeetingInformation({
  form,
  onChange,
}) {

  const divisions = useDivisions()
  const plants = usePlants()
  const folders = useFolders()


  function options(records) {

    return (records || []).map(item => ({

      value: String(item.id),

      label: item.name,

    }))

  }


  const divisionOptions = options(
    divisions.data
  )

  const plantOptions = options(
    plants.data
  )

  const folderOptions = options(
    folders.data
  )


  return (

    <Paper withBorder p="lg" className="cat-paper">

      <Stack gap="lg">

        <div>

          <Title order={4}>
            Meeting information
          </Title>

          <Text size="sm" c="dimmed">
            General information about the meeting.
          </Text>

        </div>

        <TextInput

          label="Subject"

          placeholder="Meeting subject"

          value={form.subject}

          onChange={event =>
            onChange(
              'subject',
              event.currentTarget.value
            )
          }

          required

          maxLength={255}

        />

        <SimpleGrid cols={{ base: 1, sm: 2 }}>

          <TextInput

            type="date"

            label="Date"

            value={form.date}

            onChange={event =>
              onChange(
                'date',
                event.currentTarget.value
              )
            }

            required

          />

          <TextInput

            label="Place"

            placeholder="Room or meeting link"

            value={form.location}

            onChange={event =>
              onChange(
                'location',
                event.currentTarget.value
              )
            }

            maxLength={255}

          />

          <Select

            label="Division"

            placeholder="Select division"

            data={divisionOptions}

            value={form.division}

            onChange={value =>
              onChange('division', value)
            }

            searchable

            clearable

            disabled={
              divisions.isLoading ||
              divisions.isError
            }

            error={
              divisions.isError
                ? 'Unable to load divisions'
                : undefined
            }

          />

          <Select

            label="Plant"

            placeholder="Select plant"

            data={plantOptions}

            value={form.plant}

            onChange={value =>
              onChange('plant', value)
            }

            searchable

            clearable

            disabled={
              plants.isLoading ||
              plants.isError
            }

            error={
              plants.isError
                ? 'Unable to load plants'
                : undefined
            }

          />

          <TextInput

            type="time"

            label="Start time"

            value={form.start_time}

            onChange={event =>
              onChange(
                'start_time',
                event.currentTarget.value
              )
            }

          />

          <TextInput

            type="time"

            label="End time"

            value={form.end_time}

            onChange={event =>
              onChange(
                'end_time',
                event.currentTarget.value
              )
            }

          />

        </SimpleGrid>

        <Select

          label="Folder"

          description={
            'Leave empty to group this meeting automatically by month.'
          }

          placeholder="Automatic monthly folder"

          data={folderOptions}

          value={form.folder}

          onChange={value =>
            onChange('folder', value)
          }

          searchable

          clearable

          disabled={
            folders.isLoading ||
            folders.isError
          }

          error={
            folders.isError
              ? 'Unable to load folders'
              : undefined
          }

        />

        <Textarea

          label="CC emails"

          placeholder="name@company.com"

          description="Separate multiple emails with commas."

          value={form.cc_emails}

          onChange={event =>
            onChange(
              'cc_emails',
              event.currentTarget.value
            )
          }

          autosize

          minRows={2}

        />

      </Stack>

    </Paper>

  )

}
