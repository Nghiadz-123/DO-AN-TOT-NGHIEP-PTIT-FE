import { useCallback, useEffect, useMemo, useState } from 'react'
import favoriteApi from '@/api/favoriteApi'
import useAuth from '@/hooks/useAuth'
import { ROLES } from '@/utils/constants'
import { FavoritesContext } from './FavoritesContext'

const TYPES = {
  job: { key: 'jobs', add: favoriteApi.addJob, remove: favoriteApi.removeJob },
  company: { key: 'companies', add: favoriteApi.addCompany, remove: favoriteApi.removeCompany },
}

const emptyState = (owner = null, failed = false) => ({ owner, failed, jobs: new Set(), companies: new Set() })

export function FavoritesProvider({ children }) {
  const { user } = useAuth()
  const candidateId = user?.role === ROLES.CANDIDATE ? user.id : null
  const [state, setState] = useState(emptyState)

  useEffect(() => {
    if (!candidateId) return
    let active = true
    favoriteApi
      .getIds()
      .then(
        (data) =>
          active &&
          setState({ owner: candidateId, failed: false, jobs: new Set(data.jobs), companies: new Set(data.companies) }),
      )
      .catch(() => active && setState(emptyState(candidateId, true)))
    return () => {
      active = false
    }
  }, [candidateId])

  const ready = candidateId !== null && state.owner === candidateId

  const setMember = useCallback(
    (key, id, member) =>
      setState((s) => {
        const next = new Set(s[key])
        if (member) next.add(id)
        else next.delete(id)
        return { ...s, [key]: next }
      }),
    [],
  )

  const toggle = useCallback(
    async (type, id) => {
      const { key, add, remove } = TYPES[type]
      const wasFavorite = state[key].has(id)
      setMember(key, id, !wasFavorite)
      try {
        await (wasFavorite ? remove(id) : add(id))
      } catch (err) {
        setMember(key, id, wasFavorite)
        throw err
      }
    },
    [state, setMember],
  )

  const value = useMemo(() => {
    const loaded = ready && !state.failed
    return {
      enabled: candidateId !== null,
      loaded,
      isFavorite: (type, id) => ready && state[TYPES[type].key].has(id),
      count: (type) => (loaded ? state[TYPES[type].key].size : null),
      toggle,
    }
  }, [candidateId, ready, state, toggle])

  return <FavoritesContext.Provider value={value}>{children}</FavoritesContext.Provider>
}
