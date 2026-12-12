import { useCallback, useEffect, useMemo, useState } from 'react'
import invitationApi from '@/api/invitationApi'
import useAuth from '@/hooks/useAuth'
import { ROLES } from '@/utils/constants'
import { InboxContext } from './InboxContext'

const POLL_INTERVAL = 60_000
const EMPTY = { newInvitations: 0 }

export function InboxProvider({ children }) {
  const { user } = useAuth()
  const userId = user?.role === ROLES.CANDIDATE ? user.id : null
  const [state, setState] = useState({ owner: null, summary: EMPTY })

  const refresh = useCallback(() => {
    if (!userId) return
    invitationApi
      .getUnreadCount()
      .then((newInvitations) => setState({ owner: userId, summary: { newInvitations } }))
      .catch(() => {})
  }, [userId])

  useEffect(() => {
    if (!userId) return undefined
    refresh()
    const timer = setInterval(() => !document.hidden && refresh(), POLL_INTERVAL)
    const onVisible = () => !document.hidden && refresh()
    document.addEventListener('visibilitychange', onVisible)
    return () => {
      clearInterval(timer)
      document.removeEventListener('visibilitychange', onVisible)
    }
  }, [userId, refresh])

  const value = useMemo(
    () => ({ enabled: userId !== null, summary: state.owner === userId ? state.summary : EMPTY, refresh }),
    [userId, state, refresh],
  )

  return <InboxContext.Provider value={value}>{children}</InboxContext.Provider>
}
