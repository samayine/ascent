import { useState, useEffect, useCallback, useRef, type ReactNode } from "react"
import { authApi, type User, type Registration, type Credentials } from "@/api/auth"
import { ApiError, configureTokenRefresh } from "@/api/client"
import { AuthContext } from "./AuthContext"

interface Session {
  user: User
  token: string
  previousToken?: string
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const current = useRef<Session | null>(null)
  const channel = useRef<BroadcastChannel | null>(null)
  const generation = useRef(0)
  const renewal = useRef<Promise<string | null> | null>(null)

  const publish = useCallback((next: Session | null) => {
    current.current = next
    setSession(next)
  }, [])

  const renew = useCallback(async (expiredToken?: string) => {
    const before = current.current
    const started = generation.current
    // Late responses from the previous token can use the completed renewal.
    if (expiredToken && expiredToken !== before?.token) {
      return expiredToken === before?.previousToken ? before.token : null
    }
    if (!renewal.current) {
      renewal.current = (async () => {
        try {
          const { access_token: token } = await authApi.refresh()
          const user = await authApi.getMe(token)
          if (generation.current !== started || current.current !== before) return null
          // The shared cookie may now belong to a different account in another tab.
          if (before && before.user.id !== user.id) {
            publish(null)
            return null
          }
          publish({ token, user, previousToken: before?.token })
          return token
        } catch (error) {
          if (current.current === before && error instanceof ApiError && error.status === 401) {
            publish(null)
          }
          return null
        } finally {
          renewal.current = null
        }
      })()
    }
    return renewal.current
  }, [publish])

  useEffect(() => {
    if (!("BroadcastChannel" in window)) return
    const events = new BroadcastChannel("ascent-session")
    channel.current = events
    events.onmessage = event => {
      if (event.data === "signed-out" || event.data === "signed-in") {
        // Invalidate pending restoration even if this tab has no account yet.
        generation.current++
        publish(null)
      }
    }
    return () => {
      channel.current = null
      events.close()
    }
  }, [publish])

  useEffect(() => {
    configureTokenRefresh(renew)
    // The OAuth handoff already supplies a fresh access token.
    if (window.location.pathname === "/auth/callback") setIsLoading(false)
    else void renew().finally(() => setIsLoading(false))
    return () => configureTokenRefresh(null)
  }, [renew])

  const loginWithToken = useCallback(async (token: string) => {
    const user = await authApi.getMe(token)
    publish({ user, token })
    channel.current?.postMessage("signed-in")
  }, [publish])

  async function login(data: Credentials) {
    const result = await authApi.login(data)
    await loginWithToken(result.access_token)
  }

  async function register(data: Registration) {
    await authApi.register(data)
    await login({ email: data.email, password: data.password })
  }

  async function logout() {
    await authApi.logout()
    publish(null)
    channel.current?.postMessage("signed-out")
  }

  function updateAccount(user: User) {
    const active = current.current
    if (active?.user.id === user.id) publish({ ...active, user })
  }

  return (
    <AuthContext.Provider value={{
      user: session?.user ?? null, token: session?.token ?? null, isLoading,
      login, loginWithToken, register, logout, updateAccount,
    }}>
      {children}
    </AuthContext.Provider>
  )
}
