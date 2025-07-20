'use client'

import React, { createContext, useContext, useState, useEffect } from "react"
import { authAPI, isAuthenticated, getCurrentUser, setUserData, clearUserData } from "@/lib/api"

interface User {
  id: number // 新增唯一标识
  username: string
  email: string
  phone: string
}

interface AuthState {
  isLoggedIn: boolean
  user: User | null
  isLoading: boolean
  login: (email: string, password: string) => Promise<any>
  register: (userData: any) => Promise<any>
  logout: () => Promise<void>
  updateUser: (user: User) => void
}

const AuthContext = createContext<AuthState | undefined>(undefined)

export const AuthProvider = ({ children }: { children: React.ReactNode }) => {
  const [isLoggedIn, setIsLoggedIn] = useState(false)
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    const init = async () => {
      if (isAuthenticated()) {
        const user = getCurrentUser()
        try {
          await authAPI.getCurrentUser()
          setIsLoggedIn(true)
          setUser(user)
        } catch {
          clearUserData()
          setIsLoggedIn(false)
          setUser(null)
        }
      } else {
        setIsLoggedIn(false)
        setUser(null)
      }
      setIsLoading(false)
    }
    init()
  }, [])

  const login = async (email: string, password: string) => {
    try {
      const data = await authAPI.login({ email, password })
      setUserData(data.access_token, data.user)
      setIsLoggedIn(true)
      setUser(data.user)
      return { success: true }
    } catch (error) {
      return { success: false, error: error instanceof Error ? error.message : "登录失败" }
    }
  }

  const register = async (userData: any) => {
    try {
      await authAPI.register(userData)
      return await login(userData.email, userData.password)
    } catch (error) {
      return { success: false, error: error instanceof Error ? error.message : "注册失败" }
    }
  }

  const logout = async () => {
    try {
      await authAPI.logout()
    } catch {}
    clearUserData()
    setIsLoggedIn(false)
    setUser(null)
  }

  const updateUser = (user: User) => {
    setUser(user)
    setUserData(localStorage.getItem('token') || '', user)
  }

  return (
    <AuthContext.Provider value={{ isLoggedIn, user, isLoading, login, register, logout, updateUser }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error("useAuth must be used within AuthProvider")
  return ctx
} 


