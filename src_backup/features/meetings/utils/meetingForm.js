
let rowSequence = 0


export function createRowKey() {

  rowSequence += 1

  return (
    `${Date.now()}-${rowSequence}`
  )

}


export function localDate() {

  const now = new Date()

  const year = now.getFullYear()

  const month = String(
    now.getMonth() + 1
  ).padStart(2, '0')

  const day = String(
    now.getDate()
  ).padStart(2, '0')

  return `${year}-${month}-${day}`

}


export function createAttendee() {

  return {
    key: createRowKey(),
    id: null,
    person_id: null,
    name: '',
    email: '',
    division_name: '',
    attendance: 'present',
  }

}


export function createAgenda() {

  return {
    key: createRowKey(),
    id: null,
    topic: '',
  }

}


export function createAssignment() {

  return {
    key: createRowKey(),
    person_id: null,
    name: '',
    email: '',
  }

}


export function createAction() {

  return {
    key: createRowKey(),
    id: null,
    discussion: '',
    solution: '',
    due_date: '',
    status: 'open',
    priority: 'medium',
    remarks: '',
    reminder_minutes: 0,
    pic_emails: '',
    assignments: [
      createAssignment(),
    ],
    evidence_count: 0,
  }

}


export function createMeetingForm() {

  return {
    id: null,
    revision: null,
    number: '',
    subject: '',
    date: localDate(),
    start_time: '09:00',
    end_time: '10:00',
    location: '',
    division: null,
    plant: null,
    folder: null,
    cc_emails: '',

    attendees: [
      createAttendee(),
    ],

    agenda_items: [
      createAgenda(),
    ],

    action_items: [
      createAction(),
    ],
  }

}


export function splitEmails(value) {

  if (Array.isArray(value)) {
    return value
  }

  return [
    ...new Set(
      String(value || '')
        .split(/[,;\n]+/)
        .map(email => email.trim())
        .filter(Boolean)
    ),
  ]

}


function includeId(row) {

  return row.id
    ? { id: row.id }
    : {}

}


function includePerson(row) {

  return row.person_id
    ? { person_id: Number(row.person_id) }
    : {}

}


export function buildMeetingPayload(form) {

  const payload = {

    subject: form.subject.trim(),
    date: form.date,

    start_time:
      form.start_time || null,

    end_time:
      form.end_time || null,

    location: form.location.trim(),

    division: form.division
      ? Number(form.division)
      : null,

    plant: form.plant
      ? Number(form.plant)
      : null,

    folder: form.folder
      ? Number(form.folder)
      : null,

    cc_emails: splitEmails(
      form.cc_emails
    ),

    attendees: form.attendees
      .filter(row =>
        row.id || row.name.trim()
      )
      .map(row => ({

        ...includeId(row),
        ...includePerson(row),

        name: row.name.trim(),
        email: row.email.trim(),
        division_name:
          row.division_name.trim(),

        attendance: row.attendance,

      })),

    agenda_items: form.agenda_items
      .filter(row =>
        row.id || row.topic.trim()
      )
      .map(row => ({

        ...includeId(row),

        topic: row.topic.trim(),

      })),

    action_items: form.action_items
      .filter(row =>
        row.id ||
        row.discussion.trim() ||
        row.solution.trim()
      )
      .map(row => ({

        ...includeId(row),

        discussion:
          row.discussion.trim(),

        solution:
          row.solution.trim(),

        due_date:
          row.due_date || null,

        status: row.status,
        priority: row.priority,

        remarks:
          row.remarks.trim(),

        reminder_minutes:
          Number(row.reminder_minutes),

        pic_emails: splitEmails(
          row.pic_emails
        ),

        assignments: row.assignments
          .filter(person =>
            person.name.trim()
          )
          .map(person => ({

            ...includePerson(person),

            name: person.name.trim(),
            email: person.email.trim(),

          })),

      })),

  }

  if (form.revision !== null) {

    payload.revision = form.revision

  }

  return payload

}


export function meetingToForm(meeting) {

  return {

    id: meeting.id,
    number: meeting.number,
    revision: meeting.revision,

    subject: meeting.subject || '',
    date: meeting.date || localDate(),

    start_time:
      meeting.start_time?.slice(0, 5) || '',

    end_time:
      meeting.end_time?.slice(0, 5) || '',

    location:
      meeting.location || '',

    division:
      meeting.division !== null
        ? String(meeting.division)
        : null,

    plant:
      meeting.plant !== null
        ? String(meeting.plant)
        : null,

    folder:
      meeting.folder !== null
        ? String(meeting.folder)
        : null,

    cc_emails:
      (meeting.cc_emails || []).join(', '),

    attendees: (meeting.attendees || [])
      .map(row => ({

        ...createAttendee(),

        id: row.id,
        person_id: row.person,
        name: row.name || '',
        email: row.email || '',

        division_name:
          row.division_name || '',

        attendance:
          row.attendance || 'present',

      })),

    agenda_items: (meeting.agenda_items || [])
      .map(row => ({

        ...createAgenda(),

        id: row.id,
        topic: row.topic || '',

      })),

    action_items: (meeting.action_items || [])
      .map(row => ({

        ...createAction(),

        id: row.id,

        discussion:
          row.discussion || '',

        solution:
          row.solution || '',

        due_date:
          row.due_date || '',

        status:
          row.status || 'open',

        priority:
          row.priority || 'medium',

        remarks:
          row.remarks || '',

        reminder_minutes:
          row.reminder_minutes || 0,

        pic_emails:
          (row.pic_emails || []).join(', '),

        evidence_count:
          row.evidence_count || 0,

        assignments: (row.assignments || [])
          .map(person => ({

            ...createAssignment(),

            person_id: person.person,
            name: person.name || '',
            email: person.email || '',

          })),

      })),

  }

}
