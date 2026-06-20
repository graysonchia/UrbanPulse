import { useMemo, useState } from "react"
import { AuthContext } from "./auth-context"
const decode = (token) => {
  try { return JSON.parse(atob(token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))) } catch { return null }
}
export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem("urbanpulse_token"))
  const value = useMemo(() => ({
    token,
    user: token ? decode(token) : null,
    login: (next) => { localStorage.setItem("urbanpulse_token", next); setToken(next) },
    logout: () => { localStorage.removeItem("urbanpulse_token"); setToken(null) },
  }), [token])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
