import { useState } from 'react'
import { Alert, Badge, Button, Group, Loader, Pagination, Paper, Select, Stack, Table, Text } from '@mantine/core'
import { Link, useSearchParams } from 'react-router-dom'
import { useWorkspaceData, useWorkspaceFilters } from '../api/workspaceApi'
import { formatDate, getDeadlineStatus, getDeadlineLabel, getDeadlineColor, getStatusLabel, getStatusColor } from '../utils/meetingDisplay'

export function ActionTable({rows}) {
  return <Paper withBorder><Table.ScrollContainer minWidth={850}><Table verticalSpacing="sm" highlightOnHover>
    <Table.Thead><Table.Tr>{['Meeting','Discussion / solution','PIC','Due date','Priority','Status','Action'].map(x=><Table.Th key={x}>{x}</Table.Th>)}</Table.Tr></Table.Thead>
    <Table.Tbody>{rows.map(a=><Table.Tr key={a.id}>
      <Table.Td><Text size="xs" c="dimmed">{a.meeting_number}</Text>{a.meeting_subject}</Table.Td>
      <Table.Td><Text size="sm" fw={500}>{a.discussion || '—'}</Text><Text size="xs" c="dimmed">{a.solution || '—'}</Text></Table.Td>
      <Table.Td>{a.assignments.map(p=>p.name).join(', ') || 'Unassigned'}</Table.Td>
      <Table.Td>{formatDate(a.due_date)}<br/><Badge size="xs" color={getDeadlineColor(getDeadlineStatus(a))}>{getDeadlineLabel(getDeadlineStatus(a))}</Badge></Table.Td>
      <Table.Td>{a.priority}</Table.Td><Table.Td><Badge color={getStatusColor(a.status)}>{getStatusLabel(a.status)}</Badge></Table.Td>
      <Table.Td><Button component={Link} to={`/minutes/${a.meeting_id}/activity`} size="xs" variant="default">Open</Button></Table.Td>
    </Table.Tr>)}</Table.Tbody>
  </Table></Table.ScrollContainer>{!rows.length&&<Text p="lg" c="dimmed">No action items found.</Text>}</Paper>
}
function ActionList({search,filters}) {
  const [params,setParams]=useSearchParams(), [page,setPage]=useState(1)
  const allowed=['all','outstanding','open','in_progress','done','overdue','due_soon']
  const status=allowed.includes(params.get('status'))?params.get('status'):'all'
  function setStatus(value){setParams(old=>{const next=new URLSearchParams(old);next.set('status',value);return next})}
  const q=useWorkspaceData('actions',{...filters,search,status,page})
  return <Stack><Group justify="space-between"><Text size="sm" c="dimmed">{q.data?.count??'—'} action items</Text><Select aria-label="Status" value={status} allowDeselect={false} onChange={v=>{setStatus(v);setPage(1)}} data={['all','outstanding','open','in_progress','done','overdue','due_soon'].map(v=>({value:v,label:v.replaceAll('_',' ')}))}/></Group>
    {q.isLoading?<Loader/>:q.isError?<Alert color="red">Unable to load actions. <Button size="xs" onClick={()=>{setPage(1);q.refetch()}}>Retry</Button></Alert>:<><ActionTable rows={q.data?.results||[]}/>{q.data?.count>20&&<Pagination total={Math.ceil(q.data.count/20)} value={page} onChange={setPage}/>}</>}
  </Stack>
}
export default function ActionItemsTab({search=''}) {const filters=useWorkspaceFilters();return <ActionList key={JSON.stringify([filters,search])} filters={filters} search={search}/>}
