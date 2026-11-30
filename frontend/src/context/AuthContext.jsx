
import { createContext, useContext, useState } from 'react'
import { authAPI } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [token, setToken] = useState(
    () => localStorage.getItem('access_token')
  )

  const login = async (email, password) => {
    const response = await authAPI.login({ email, password })
    const accessToken = response.data.access_token

    localStorage.setItem('access_token', accessToken)
    setToken(accessToken)
  }

  const register = async (email, password) => {
    return authAPI.register({ email, password })
  }

  const logout = () => {
    localStorage.removeItem('access_token')
    setToken(null)
  }

  return (
    <AuthContext.Provider
      value={{
        token,
        isAuthenticated: Boolean(token),
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
