import { Routes, Route, Navigate, Link, useParams } from 'react-router-dom'
import { Box, Button, Group, Stack } from '@mantine/core'
import { History, Paperclip } from 'lucide-react'
import { useAuth } from '../core/auth/useAuth'
import WorkspaceLayout from '../layouts/WorkspaceLayout'
import DashboardPage from '../pages/DashboardPage'
import MinutesPage from '../pages/MinutesPage'
import MeetingEditorPage from '../pages/MeetingEditorPage'
import MeetingActivityPage from '../pages/MeetingActivityPage'
import SettingsPage from '../pages/SettingsPage'
import TrashPage from '../pages/TrashPage'
import AnalyticsPage from '../pages/AnalyticsPage'
import GraphPage from '../pages/GraphPage'
import AskAIPage from '../pages/AskAIPage'
import SearchPage from '../pages/SearchPage'
import NotificationsPage from '../pages/NotificationsPage'
function AdminRoute({children}) {return useAuth().isAdmin?children:<Navigate to="/" replace/>}
function MeetingEditRoute(){const {meetingId}=useParams();return <Stack gap="md"><Box maw={1100} w="100%" mx="auto"><Group justify="flex-end"><Button component={Link} to={`/minutes/${meetingId}/activity`} variant="default" leftSection={<Paperclip size={16}/>} rightSection={<History size={15}/>} onClick={e=>{if(!window.confirm('Save any unsaved meeting changes before continuing. Open Evidence & History?'))e.preventDefault()}}>Evidence & History</Button></Group></Box><MeetingEditorPage/></Stack>}
export default function AppRouter(){return <Routes><Route path="/" element={<WorkspaceLayout/>}><Route index element={<DashboardPage/>}/><Route path="minutes" element={<MinutesPage/>}/><Route path="minutes/new" element={<MeetingEditorPage/>}/><Route path="minutes/:meetingId/edit" element={<MeetingEditRoute/>}/><Route path="minutes/:meetingId/activity" element={<MeetingActivityPage/>}/><Route path="analytics" element={<AnalyticsPage/>}/><Route path="graph" element={<GraphPage/>}/><Route path="ai" element={<AdminRoute><AskAIPage/></AdminRoute>}/><Route path="settings" element={<SettingsPage/>}/><Route path="settings/trash" element={<AdminRoute><TrashPage/></AdminRoute>}/><Route path="search" element={<SearchPage/>}/><Route path="notifications" element={<NotificationsPage/>}/><Route path="*" element={<Navigate to="/" replace/>}/></Route></Routes>}
export {AppRouter}
