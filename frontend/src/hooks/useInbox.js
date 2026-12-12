import { useContext } from 'react'
import { InboxContext } from '@/context/InboxContext'

export default function useInbox() {
  return useContext(InboxContext)
}
