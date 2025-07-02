// API基础URL
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

import { Resume } from '../types/job'
import type { JobFile, JobFolder } from "@/types/job"

// 通用API请求函数
export async function apiRequest(
  endpoint: string,
  options: RequestInit = {}
): Promise<any> {
  const url = `${API_BASE_URL}${endpoint}`
  
  // 获取token
  const token = localStorage.getItem('token')
  
  const config: RequestInit = {
    headers: {
      'Content-Type': 'application/json',
      ...(token && { 'Authorization': `Bearer ${token}` }),
      ...options.headers,
    },
    ...options,
  }

  console.log(`API请求: ${url}`, { method: config.method, body: config.body })

  try {
    const response = await fetch(url, config)
    const data = await response.json()

    console.log(`API响应: ${url}`, { status: response.status, data })

    if (!response.ok) {
      // 如果是401错误（未授权），可能是token过期
      if (response.status === 401) {
        console.log('Token已过期，清除本地数据')
        clearUserData()
        // 触发页面刷新以重新显示登录页面
        window.location.reload()
      }
      throw new Error(data.detail || `HTTP error! status: ${response.status}`)
    }

    return data
  } catch (error) {
    console.error('API request failed:', error)
    throw error
  }
}

// 认证相关API
export const authAPI = {
  // 用户注册
  register: async (userData: {
    username: string
    email: string
    phone: string
    password: string
    confirm_password: string
  }) => {
    return apiRequest('/auth/register', {
      method: 'POST',
      body: JSON.stringify(userData),
    })
  },

  // 用户登录
  login: async (credentials: {
    email: string
    password: string
  }) => {
    return apiRequest('/auth/login', {
      method: 'POST',
      body: JSON.stringify(credentials),
    })
  },

  // 获取当前用户信息
  getCurrentUser: async () => {
    return apiRequest('/auth/me')
  },

  // 用户登出
  logout: async () => {
    const url = `${API_BASE_URL}/auth/logout`
    
    const config: RequestInit = {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
    }

    console.log(`登出API请求: ${url}`)

    try {
      const response = await fetch(url, config)
      const data = await response.json()

      console.log(`登出API响应: ${url}`, { status: response.status, data })

      if (!response.ok) {
        throw new Error(data.detail || `HTTP error! status: ${response.status}`)
      }

      return data
    } catch (error) {
      console.error('登出API请求失败:', error)
      throw error
    }
  },
}

// 检查用户是否已登录
export const isAuthenticated = (): boolean => {
  const token = localStorage.getItem('token')
  return !!token
}

// 获取当前用户信息
export const getCurrentUser = () => {
  const userStr = localStorage.getItem('user')
  if (userStr) {
    try {
      return JSON.parse(userStr)
    } catch (error) {
      console.error('Failed to parse user data:', error)
      return null
    }
  }
  return null
}

// 清除用户数据
export const clearUserData = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
}

// 设置用户数据
export const setUserData = (token: string, user: any) => {
  localStorage.setItem('token', token)
  localStorage.setItem('user', JSON.stringify(user))
}

export async function getProfile() {
  return apiRequest('/user/profile')
}

export async function updateProfile(data: { username: string; email: string; phone: string }) {
  return apiRequest('/user/profile', {
    method: "PUT",
    body: JSON.stringify(data),
  })
}

export async function getResumes(): Promise<Resume[]> {
  return apiRequest('/user/resumes/')
}

export async function uploadResume(files: FileList) {
  const formData = new FormData()
  Array.from(files).forEach(file => formData.append("file", file))
  const token = localStorage.getItem('token')
  return fetch(`${API_BASE_URL}/user/resumes/upload`, {
    method: "POST",
    body: formData,
    headers: {
      ...(token ? { 'Authorization': `Bearer ${token}` } : {})
    },
  }).then(res => res.json())
}

export async function deleteResume(id: number) {
  const token = localStorage.getItem('token')
  await fetch(`${API_BASE_URL}/user/resumes/${id}`, {
    method: "DELETE",
    headers: {
      ...(token ? { 'Authorization': `Bearer ${token}` } : {})
    },
  })
}

export async function downloadResume(resume_id: number) {
  const token = localStorage.getItem('token')
  
  try {
    // 先获取简历列表以获取正确的文件名
    const resumes = await getResumes()
    const resume = resumes.find((r: Resume) => r.id === resume_id)
    if (!resume) {
      throw new Error('简历不存在')
    }

    const response = await fetch(`${API_BASE_URL}/user/resumes/${resume_id}/download`, {
      headers: {
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
      }
    })

    if (!response.ok) {
      throw new Error('下载失败')
    }

    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = resume.resume_name // 使用数据库中存储的原始文件名
    document.body.appendChild(a)
    a.click()
    window.URL.revokeObjectURL(url)
    document.body.removeChild(a)
  } catch (error) {
    console.error('下载文件失败:', error)
    throw error
  }
}

export async function uploadResumeWithProgress(
  files: FileList,
  onProgress: (percent: number) => void
) {
  const formData = new FormData();
  Array.from(files).forEach(file => formData.append("file", file));
  const token = localStorage.getItem('token')
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API_BASE_URL}/user/resumes/upload`);
    if (token) xhr.setRequestHeader('Authorization', `Bearer ${token}`)
    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable) {
        const percent = Math.round((event.loaded / event.total) * 100);
        onProgress(percent);
      }
    };
    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(JSON.parse(xhr.responseText));
      } else {
        reject(xhr.responseText);
      }
    };
    xhr.onerror = () => reject(xhr.statusText);
    xhr.send(formData);
  });
}

// ===================== Job & Folder API =====================

// 获取所有文件夹
export async function getFolders(): Promise<JobFolder[]> {
  return apiRequest("/folder/")
}

// 新建文件夹
export async function createFolder(data: Partial<JobFolder>) {
  return apiRequest("/folder/", {
    method: "POST",
    body: JSON.stringify({ folder_name: data.folder_name }),
  })
}

// 更新文件夹
export async function updateFolder(id: string, data: Partial<JobFolder>) {
  return apiRequest(`/folder/${id}`, {
    method: "PUT",
    body: JSON.stringify({ folder_name: data.folder_name }),
  })
}

// 删除文件夹
export async function deleteFolder(id: string) {
  return apiRequest(`/folder/${id}`, {
    method: "DELETE",
  })
}

// 获取所有岗位
export async function getJobs(): Promise<JobFile[]> {
  return apiRequest("/job/")
}

// 新建岗位
export async function createJob(data: Partial<JobFile>) {
  return apiRequest('/job/', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

// 更新岗位
export async function updateJob(id: string, data: Partial<JobFile>) {
  return apiRequest(`/job/${id}`, {
    method: 'PUT',
    body: JSON.stringify(data),
  })
}

// 删除岗位
export async function deleteJob(id: string) {
  return apiRequest(`/job/${id}`, {
    method: "DELETE",
  })
}

// 企业相关API
export async function getEnterpriseByName(name: string) {
  return apiRequest(`/enterprise?name=${encodeURIComponent(name)}`)
}

export async function getEnterpriseById(id: number) {
  return apiRequest(`/enterprise/id/${id}`)
}

export async function createEnterprise(data: {
  name: string
  industry: string
  scale?: string
  description?: string
}) {
  return apiRequest('/enterprise', {
    method: 'POST',
    body: JSON.stringify(data),
  })
}

export async function createTag(name: string): Promise<{id: number, name: string}> {
  const token = localStorage.getItem('token');
  return fetch(`${API_BASE_URL}/tag/`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': `Bearer ${token}` } : {})
    },
    body: JSON.stringify({ name })
  }).then(res => res.json())
} 