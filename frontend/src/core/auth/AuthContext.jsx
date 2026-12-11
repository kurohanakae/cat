import {
    createContext,
    useEffect,
    useState,
  } from 'react'
  
  import { useQueryClient } from '@tanstack/react-query'
  
  import { authApi } from './authApi'
  
  export const AuthContext = createContext(null)
  
  function deviceStorageKey(user) {
    return `cat.device.${user.id}`
  }
  
  export function AuthProvider({ children }) {
    const queryClient = useQueryClient()
  
    const [user, setUser] = useState(null)
    const [device, setDevice] = useState(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState(null)
  
    const restoreDevice = async (currentUser) => {
      const current = await authApi.currentDevice()
  
      if (current.registered) {
        localStorage.setItem(
          deviceStorageKey(currentUser),
          JSON.stringify(current.device)
        )
  
        return current.device
      }
  
      const saved = localStorage.getItem(
        deviceStorageKey(currentUser)
      )
  
      if (!saved) return null
  
      let cached
  
      try {
        cached = JSON.parse(saved)
      } catch {
        localStorage.removeItem(
          deviceStorageKey(currentUser)
        )
        return null
      }
  
      if (!cached?.id || !cached?.name) return null
  
      const result = await authApi.registerDevice({
        device_id: cached.id,
        name: cached.name,
        browser: cached.browser || '',
        operating_system:
          cached.operating_system || '',
      })
  
      localStorage.setItem(
        deviceStorageKey(currentUser),
        JSON.stringify(result.device)
      )
  
      return result.device
    }
  
    useEffect(() => {
      let active = true
  
      async function initialize() {
        try {
          const currentUser = await authApi.me()
  
          const currentDevice = await restoreDevice(
            currentUser
          )
  
          if (active) {
            setUser(currentUser)
            setDevice(currentDevice)
          }
        } catch (err) {
          if (!active) return
  
          const status = err.response?.status
  
          if (status !== 401 && status !== 403) {
            setError('Unable to connect to CAT server.')
          }
  
          setUser(null)
          setDevice(null)
        } finally {
          if (active) setLoading(false)
        }
      }
  
      initialize()
  
      return () => {
        active = false
      }
    }, [])
  
    async function login(credentials) {
      const result = await authApi.login(credentials)
  
      queryClient.clear()
  
      setUser(result.user)
      setDevice(null)
  
      const currentDevice = await restoreDevice(
        result.user
      )
  
      setDevice(currentDevice)
      setError(null)
  
      return result.user
    }
  
    async function registerDevice(name) {
      const result = await authApi.registerDevice({
        name,
        browser: '',
        operating_system: navigator.platform || '',
      })
  
      localStorage.setItem(
        deviceStorageKey(user),
        JSON.stringify(result.device)
      )
  
      setDevice(result.device)
  
      return result.device
    }
  
    async function logout() {
      await authApi.logout()
  
      queryClient.clear()
  
      setUser(null)
      setDevice(null)
      setError(null)
    }
  
    const isAdmin = Boolean(
      user?.is_superuser ||
      user?.roles?.includes('Admin')
    )
  
    return (
      <AuthContext.Provider
        value={{
          user,
          device,
          loading,
          error,
          isAdmin,
          isAuthenticated: Boolean(user),
          isDeviceRegistered: Boolean(device),
          login,
          logout,
          registerDevice,
        }}
      >
        {children}
      </AuthContext.Provider>
    )
  }
  