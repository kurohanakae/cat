import { Alert, Loader, Paper, Stack, Table, Text, Title } from '@mantine/core'
import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { useWorkspaceData,useWorkspaceFilters } from '../features/meetings/api/workspaceApi'
export default function AnalyticsPage(){
 const q=useWorkspaceData('dashboard',useWorkspaceFilters())
 if(q.isLoading)return <Loader/>
 if(q.isError)return <Alert color="red">Unable to load analytics.</Alert>
 const divisions=q.data.divisions.map(d=>({name:d.meeting__division__name||'No division',done:d.done,outstanding:d.total-d.done}))
 return <Stack gap="lg"><Title order={2}>Analytics</Title><Text c="dimmed" size="sm">Current filtered records, not historical trends.</Text><Paper withBorder p="md"><Title order={4}>Division performance</Title><ResponsiveContainer width="100%" height={320}><BarChart data={divisions}><XAxis dataKey="name" tick={{fontSize:11}}/><YAxis allowDecimals={false}/><Tooltip/><Legend/><Bar dataKey="done" stackId="a" fill="#16a34a"/><Bar dataKey="outstanding" stackId="a" fill="#737373"/></BarChart></ResponsiveContainer></Paper><Paper withBorder p="md"><Title order={4}>PIC performance</Title><Table.ScrollContainer minWidth={450}><Table><Table.Thead><Table.Tr><Table.Th>PIC</Table.Th><Table.Th>Assigned</Table.Th><Table.Th>Done</Table.Th><Table.Th>Completion</Table.Th></Table.Tr></Table.Thead><Table.Tbody>{q.data.people.map(p=><Table.Tr key={p.person_id}><Table.Td>{p.person__name}</Table.Td><Table.Td>{p.total}</Table.Td><Table.Td>{p.done}</Table.Td><Table.Td>{Math.round(100*p.done/p.total)}%</Table.Td></Table.Tr>)}</Table.Tbody></Table></Table.ScrollContainer><Text size="xs" c="dimmed">Top 100 PICs by assignments. Shared actions count once for each assigned PIC.</Text></Paper></Stack>
}
