import { Button, Select, Stack, Text } from '@mantine/core'
import { RotateCcw } from 'lucide-react'
import { useSearchParams } from 'react-router-dom'
import { useState } from 'react'
import { useDebouncedValue } from '@mantine/hooks'
import { useDivisions, usePlants } from '../../features/organization/hooks/useOrganization'
import { useWorkspaceData } from '../../features/meetings/api/workspaceApi'

export default function SidebarFilters() {
  const [params, setParams] = useSearchParams()
  const [search, setSearch] = useState('')
  const [keyword] = useDebouncedValue(search, 250)
  const divisions = useDivisions(), plants = usePlants()
  const pics = useWorkspaceData('pics', {division: params.get('division') || undefined, plant: params.get('plant') || undefined, search: keyword})
  function update(key, value) {
    setParams(old => {
      const next = new URLSearchParams(old)
      if (value) next.set(key, value); else next.delete(key)
      if (key !== 'pic') next.delete('pic')
      next.delete('page'); return next
    })
  }
  function reset() {
    setParams(old => { const next = new URLSearchParams(old); ['division','plant','pic','page'].forEach(k => next.delete(k)); return next })
    setSearch('')
  }
  function opts(query, key) {
    const items = (query.data || []).map(p => ({value: String(p.id), label: key === 'pic' && p.email ? `${p.name} (${p.email})` : p.name}))
    const selected = params.get(key)
    if (selected && !items.some(p => p.value === selected)) items.unshift({value: selected, label: `Selected #${selected}`})
    return items
  }
  return <Stack gap="xs">
    <Text size="xs" fw={600} c="dimmed">FILTERS</Text>
    {[['division','All divisions',divisions],['plant','All plants',plants],['pic','All PICs',pics]].map(([key,label,query]) => <Select key={key} aria-label={label} placeholder={label} searchable clearable data={opts(query,key)} value={params.get(key)} onChange={v=>update(key,v)} {...(key==='pic'?{searchValue:search,onSearchChange:setSearch,filter:({options})=>options}:{})} disabled={query.isError} error={query.isError?'Unable to load':undefined}/>)}
    <Button variant="subtle" color="gray" size="xs" leftSection={<RotateCcw size={13}/>} onClick={reset}>Reset filters</Button>
  </Stack>
}
export { SidebarFilters }
