
export function formatDate(value) {

    if (!value) return '—'
  
    const date = new Date(
      `${value.slice(0, 10)}T00:00:00+07:00`
    )
  
    if (Number.isNaN(date.getTime())) {
      return '—'
    }
  
    return new Intl.DateTimeFormat('en-GB', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
      timeZone: 'Asia/Jakarta',
    }).format(date)
  
  }
  
  
  export function getMonthLabel(value) {
  
    if (!value) return 'Unknown date'
  
    const date = new Date(
      `${value.slice(0, 10)}T00:00:00+07:00`
    )
  
    if (Number.isNaN(date.getTime())) {
      return 'Unknown date'
    }
  
    return new Intl.DateTimeFormat('en-GB', {
      month: 'long',
      year: 'numeric',
      timeZone: 'Asia/Jakarta',
    }).format(date)
  
  }
  
  
  export function getMeetingStats(meeting) {
  
    const actions = meeting.action_items || []
  
    const done = actions.filter(
      action => action.status === 'done'
    ).length
  
    const overdue = actions.filter(
      action => getDeadlineStatus(action) === 'overdue'
    ).length
  
    const total = actions.length
  
    return {
      total,
      done,
      open: total - done,
      overdue,
      completion: total
        ? Math.round((done / total) * 100)
        : 0,
    }
  
  }
  
  
  export function getDeadlineStatus(action) {
  
    if (action.status === 'done') {
      return 'done'
    }
  
    if (!action.due_date) {
      return 'no_deadline'
    }
  
    const deadline = new Date(
      `${action.due_date}T23:59:59.999+07:00`
    ).getTime()
  
    const remaining = deadline - Date.now()
  
    if (remaining < 0) {
      return 'overdue'
    }
  
    if (remaining <= 24 * 60 * 60 * 1000) {
      return 'due_soon'
    }
  
    return 'on_track'
  
  }
  
  
  export function getStatusLabel(status) {
  
    const labels = {
      open: 'Open',
      in_progress: 'In progress',
      done: 'Done',
    }
  
    return labels[status] || status
  
  }
  
  
  export function getStatusColor(status) {
  
    const colors = {
      open: 'gray',
      in_progress: 'blue',
      done: 'green',
    }
  
    return colors[status] || 'gray'
  
  }
  
  
  export function getPriorityColor(priority) {
  
    const colors = {
      low: 'gray',
      medium: 'yellow',
      high: 'red',
    }
  
    return colors[priority] || 'gray'
  
  }
  
  
  export function getDeadlineLabel(status) {
  
    const labels = {
      done: 'Completed',
      overdue: 'Overdue',
      due_soon: 'Due soon',
      on_track: 'On track',
      no_deadline: 'No deadline',
    }
  
    return labels[status] || status
  
  }
  
  
  export function getDeadlineColor(status) {
  
    const colors = {
      done: 'green',
      overdue: 'red',
      due_soon: 'orange',
      on_track: 'gray',
      no_deadline: 'gray',
    }
  
    return colors[status] || 'gray'
  
  }
  