import {
    Paper,
    Stack,
    Text,
    Title,
  } from '@mantine/core'
  
  import { Construction } from 'lucide-react'
  
  export default function PlaceholderPage({ title }) {
    return (
      <Stack gap="lg">
        <Title order={2}>{title}</Title>
  
        <Paper withBorder p="xl">
          <Stack
            align="center"
            justify="center"
            mih={300}
            gap="sm"
          >
            <Construction
              size={40}
              strokeWidth={1.3}
            />
  
            <Title order={4}>
              {title}
            </Title>
  
            <Text size="sm" c="dimmed">
              This module is under development.
            </Text>
          </Stack>
        </Paper>
      </Stack>
    )
  }
  