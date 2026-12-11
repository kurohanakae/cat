import { useState } from 'react'
import { Stack, Title, TextInput, Tabs } from '@mantine/core'
import { useDebouncedValue } from '@mantine/hooks'
import MeetingsTab from '../features/meetings/components/MeetingsTab'
import ActionItemsTab from '../features/meetings/components/ActionItemsTab'
import PeopleTab from '../features/meetings/components/PeopleTab'
export default function SearchPage(){const [search,setSearch]=useState(''),[term]=useDebouncedValue(search,300);return <Stack><Title order={2}>Search</Title><TextInput label="Search workspace" value={search} onChange={e=>setSearch(e.currentTarget.value)}/><Tabs defaultValue="meetings" keepMounted={false}><Tabs.List><Tabs.Tab value="meetings">Meetings</Tabs.Tab><Tabs.Tab value="actions">Actions</Tabs.Tab><Tabs.Tab value="people">People</Tabs.Tab></Tabs.List><Tabs.Panel value="meetings" pt="md"><MeetingsTab key={term} search={term}/></Tabs.Panel><Tabs.Panel value="actions" pt="md"><ActionItemsTab search={term}/></Tabs.Panel><Tabs.Panel value="people" pt="md"><PeopleTab key={term} search={term}/></Tabs.Panel></Tabs></Stack>}
