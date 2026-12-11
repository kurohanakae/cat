import { useState } from 'react'
import { Alert, Badge, Button, Group, Loader, Paper, SegmentedControl, Stack, Text, Title } from '@mantine/core'
import { Link } from 'react-router-dom'
import { useWorkspaceData,useWorkspaceFilters } from '../features/meetings/api/workspaceApi'
const kinds=['division','meeting','action','person']
export default function GraphPage(){
 const q=useWorkspaceData('graph',useWorkspaceFilters()), [mode,setMode]=useState('network'), [selected,setSelected]=useState(null)
 if(q.isLoading)return <Loader/>
 if(q.isError)return <Alert color="red">Unable to load graph.</Alert>
 const {nodes,edges,truncated}=q.data, byId=new Map(nodes.map(n=>[n.id,n])), neighbors=new Set(edges.filter(e=>e.source===selected||e.target===selected).flatMap(e=>[e.source,e.target]))
 const layout=new Map(); let max=1
 kinds.forEach((k,i)=>{const group=nodes.filter(n=>n.kind===k);max=Math.max(max,group.length);group.forEach((n,j)=>layout.set(n.id,{x:125+i*245,y:45+j*35}))})
 const active=byId.get(selected)
 return <Stack><Group justify="space-between"><Title order={2}>Graph</Title><SegmentedControl value={mode} onChange={setMode} data={[{label:'Network',value:'network'},{label:'Linear',value:'linear'}]}/></Group>{truncated&&<Alert color="orange">Graph limited to 50 meetings and 150 actions. Narrow the global filters.</Alert>}
 {active&&<Paper p="md" withBorder><Group><Badge>{active.kind}</Badge><Text>{active.label}</Text>{active.meeting_id&&<Button component={Link} to={`/minutes/${active.meeting_id}/edit`} size="xs">Open meeting</Button>}<Button variant="subtle" onClick={()=>setSelected(null)}>Clear selection</Button></Group></Paper>}
 {mode==='network'?<Paper withBorder style={{overflow:'auto',maxHeight:650}}><svg width="1000" height={Math.max(350,max*35+70)} role="img" aria-label="Meeting relationship graph">{kinds.map((k,i)=><text key={k} x={125+i*245} y={18} textAnchor="middle" fill="currentColor" fontSize="13">{k}</text>)}{edges.map((e,i)=>{const a=layout.get(e.source),b=layout.get(e.target);return a&&b?<line key={i} x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="currentColor" opacity={selected?(neighbors.has(e.source)&&neighbors.has(e.target)?0.6:0.06):0.15}/>:null})}{nodes.map(n=>{const p=layout.get(n.id);return <g key={n.id} role="button" tabIndex={0} onClick={()=>setSelected(n.id)} onKeyDown={e=>{if(e.key==='Enter'||e.key===' ')setSelected(n.id)}} style={{cursor:'pointer'}} opacity={selected&&!neighbors.has(n.id)&&selected!==n.id?0.25:1}><rect x={p.x-105} y={p.y-12} width="210" height="25" rx="6" fill="var(--cat-surface, white)" stroke="currentColor"/><text x={p.x} y={p.y+4} textAnchor="middle" fontSize="11" fill="currentColor">{n.label.slice(0,31)}</text><title>{n.label}</title></g>})}</svg></Paper>:<Stack>{nodes.filter(n=>n.kind==='meeting').map(m=><Paper key={m.id} withBorder p="md"><Text fw={600}>{m.label}</Text>{edges.filter(e=>e.source===m.id).map(e=>{const a=byId.get(e.target);return <Text key={a.id} size="sm" ml="md">• {a.label} — {edges.filter(x=>x.source===a.id).map(x=>byId.get(x.target)?.label).join(', ')}</Text>})}<Button component={Link} to={`/minutes/${m.meeting_id}/edit`} variant="subtle" size="xs">Open</Button></Paper>)}</Stack>}
 </Stack>
}
