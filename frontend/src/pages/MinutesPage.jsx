
import { useState } from 'react'

import {
  Box,
  Button,
  Group,
  Modal,
  Stack,
  Tabs,
  Text,
  TextInput,
  Title,
} from '@mantine/core'

import {
  useDebouncedValue,
} from '@mantine/hooks'

import {
  FileText,
  FolderCog,
  ListChecks,
  Plus,
  Search,
  Users,
  X,
} from 'lucide-react'

import {
  Link,
  useSearchParams,
} from 'react-router-dom'

import MeetingsTab from
  '../features/meetings/components/MeetingsTab'

import ActionItemsTab from
  '../features/meetings/components/ActionItemsTab'

import PeopleTab from
  '../features/meetings/components/PeopleTab'

import FolderManager from
  '../features/meetings/components/FolderManager'


const validTabs = [
  'meetings',
  'actions',
  'people',
]


export default function MinutesPage() {

  const [params, setParams] = useSearchParams()

  const [search, setSearch] = useState('')

  const [foldersOpened, setFoldersOpened] =
    useState(false)

  const [debouncedSearch] =
    useDebouncedValue(search, 300)

  const selectedTab = params.get('tab')

  const activeTab = validTabs.includes(
    selectedTab
  )

    ? selectedTab

    : 'meetings'


  function changeTab(value) {

    if (!value) return

    setSearch('')

    setParams(previous => {

      const next = new URLSearchParams(previous)

      next.set('tab', value)

      next.delete('page')

      return next

    })

  }


  function changeSearch(value) {

    setSearch(value)

    if (params.has('page')) {

      setParams(previous => {

        const next = new URLSearchParams(previous)

        next.delete('page')

        return next

      }, { replace: true })

    }

  }


  const searchPlaceholder = {

    meetings: 'Search meetings...',

    actions: 'Search action items...',

    people: 'Search people...',

  }[activeTab]


  return (

    <Stack gap="lg">

      <Group justify="space-between">

        <Box>

          <Title order={2}>
            Minutes
          </Title>

          <Text size="sm" c="dimmed" mt={4}>

            Manage meeting records,
            action items, and people.

          </Text>

        </Box>

        <Group gap="xs">

          <Button

            variant="default"

            leftSection={
              <FolderCog size={17} />
            }

            onClick={() =>
              setFoldersOpened(true)
            }

          >

            Manage folders

          </Button>

          <Button

            component={Link}

            to="/minutes/new"

            leftSection={<Plus size={17} />}

          >

            New MoM

          </Button>

        </Group>

      </Group>

      <Tabs

        value={activeTab}

        onChange={changeTab}

        keepMounted={false}

      >

        <Tabs.List>

          <Tabs.Tab

            value="meetings"

            leftSection={<FileText size={16} />}

          >

            Meetings

          </Tabs.Tab>

          <Tabs.Tab

            value="actions"

            leftSection={<ListChecks size={16} />}

          >

            Action items

          </Tabs.Tab>

          <Tabs.Tab

            value="people"

            leftSection={<Users size={16} />}

          >

            People

          </Tabs.Tab>

        </Tabs.List>

        <Box py="lg">

          <TextInput

            aria-label={searchPlaceholder}

            placeholder={searchPlaceholder}

            leftSection={<Search size={17} />}

            value={search}

            onChange={event =>
              changeSearch(event.currentTarget.value)
            }

            rightSection={

              search ? (

                <Box

                  component="button"

                  type="button"

                  aria-label="Clear search"

                  onClick={() =>
                    changeSearch('')
                  }

                  style={{

                    border: 0,

                    background: 'transparent',

                    color: 'inherit',

                    cursor: 'pointer',

                    display: 'flex',

                  }}

                >

                  <X size={15} />

                </Box>

              ) : null

            }

            maw={420}

          />

        </Box>

        <Tabs.Panel value="meetings">

          <MeetingsTab
            search={debouncedSearch}
          />

        </Tabs.Panel>

        <Tabs.Panel value="actions">

          <ActionItemsTab
            search={debouncedSearch}
          />

        </Tabs.Panel>

        <Tabs.Panel value="people">

          <PeopleTab

            key={debouncedSearch}

            search={debouncedSearch}

          />

        </Tabs.Panel>

      </Tabs>

      <Modal

        opened={foldersOpened}

        onClose={() =>
          setFoldersOpened(false)
        }

        title="Folder management"

        centered

        size="lg"

      >

        {foldersOpened && <FolderManager />}

      </Modal>

    </Stack>

  )

}
