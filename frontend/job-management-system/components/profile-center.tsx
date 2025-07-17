"use client"

import React, { useState, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { X, Upload, FileText, User, Trash2, Download, Eye } from "lucide-react"
import { getProfile, updateProfile, getResumes, uploadResume, uploadResumeWithProgress, deleteResume, downloadResume } from "@/lib/api"
import { useAuth } from "@/hooks/use-auth"

interface ProfileCenterProps {
  onClose: () => void
}

interface Resume {
  id: string
  name: string
  uploadTime: Date
  size: string
  type: string
  url?: string
  deleting?: boolean
}

export function ProfileCenter({ onClose }: ProfileCenterProps) {
  const { user, updateUser } = useAuth()
  const [profile, setProfile] = useState({
    username: user?.username || "",
    email: user?.email || "",
    phone: user?.phone || "",
  })
  const [resumes, setResumes] = useState<Resume[]>([])
  const [loading, setLoading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState<number | null>(null)
  const [error, setError] = useState<string | null>(null)
  const fileInputRef = React.useRef<HTMLInputElement>(null)
  const [saving, setSaving] = useState(false)
  const [uploading, setUploading] = useState(false)

  useEffect(() => {
    async function fetchData() {
      setLoading(true)
      try {
        const profileData = await getProfile()
        setProfile({
          username: profileData.username,
          email: profileData.email,
          phone: profileData.phone,
        })
      } catch (e) {
        setError("获取用户信息失败")
      }
      try {
        const resumesData = await getResumes()
        setResumes(resumesData.map((r: any) => ({
          id: r.id,
          name: r.resume_name,
          uploadTime: new Date(r.created_at),
          size: r.size || "-",
          type: r.resume_name.split('.').pop() || "unknown",
          url: r.resume_url,
        })))
      } catch (e) {
        setError("获取简历列表失败")
      }
      setLoading(false)
    }
    fetchData()
  }, [])

  const handleSave = async () => {
    setSaving(true)
    setError(null)
    try {
      const res = await updateProfile(profile)
      if (res && res.detail) {
        setError(res.detail)
      } else {
        if (user && typeof user.id === 'number') {
          updateUser({ ...user, ...profile, id: user.id })
        }
        onClose()
      }
    } catch (e: any) {
      setError(e?.message || "保存失败")
      onClose()
    } finally {
      setSaving(false)
    }
  }

  const handleCancel = () => {
    onClose()
  }

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (files && files.length > 0) {
      setUploadProgress(0)
      setUploading(true)
      setError(null)
      try {
        const uploaded = await uploadResumeWithProgress(files, (percent: number) => setUploadProgress(percent)) as any | any[]
        setUploadProgress(100)
        let newResumes: Resume[] = []
        if (Array.isArray(uploaded)) {
          newResumes = uploaded.map((r: any) => ({
            id: r.id,
            name: r.resume_name,
            uploadTime: new Date(r.created_at),
            size: r.size ? r.size + 'B' : "-",
            type: r.resume_name.split('.').pop() || "unknown",
            url: r.resume_url,
          }))
        } else if (uploaded) {
          newResumes = [{
            id: uploaded.id,
            name: uploaded.resume_name,
            uploadTime: new Date(uploaded.created_at),
            size: uploaded.size ? uploaded.size + 'B' : "-",
            type: uploaded.resume_name.split('.').pop() || "unknown",
            url: uploaded.resume_url,
          }]
        }
        setResumes(prev => [...prev, ...newResumes])
        setTimeout(() => setUploadProgress(null), 800)
      } catch (e: any) {
        setError(e?.detail || e?.message || "上传失败，请重试")
        setUploadProgress(null)
        try {
          const resumesData = await getResumes()
          setResumes(resumesData.map((r: any) => ({
            id: r.id,
            name: r.resume_name,
            uploadTime: new Date(r.created_at),
            size: r.size ? r.size + 'B' : "-",
            type: r.resume_name.split('.').pop() || "unknown",
            url: r.resume_url,
          })))
        } catch {}
      }
      setUploading(false)
      if (fileInputRef.current) fileInputRef.current.value = ""
    }
  }

  const deleteResumeHandler = async (id: string) => {
    setError(null)
    setResumes(prev => prev.map(r => r.id === id ? { ...r, deleting: true } : r))
    try {
      await deleteResume(Number(id))
      setResumes(prev => prev.filter(r => r.id !== id))
    } catch (e: any) {
      setError(e?.detail || e?.message || "删除失败")
      try {
        const resumesData = await getResumes()
        setResumes(resumesData.map((r: any) => ({
          id: r.id,
          name: r.resume_name,
          uploadTime: new Date(r.created_at),
          size: r.size ? r.size + 'B' : "-",
          type: r.resume_name.split('.').pop() || "unknown",
          url: r.resume_url,
        })))
      } catch {}
    }
  }

  const previewResume = (id: string) => {
    downloadResume(Number(id))
  }

  const getFileIcon = (type: string) => {
    switch (type.toLowerCase()) {
      case "pdf":
        return "📄"
      case "doc":
      case "docx":
        return "📝"
      default:
        return "📄"
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-4xl max-h-[90vh] overflow-y-auto">
        {/* 错误提示 */}
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-2 rounded relative m-4">
            {error}
            <button className="absolute top-1 right-2" onClick={() => setError(null)}><X className="w-4 h-4" /></button>
          </div>
        )}
        {/* 头部 */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold text-gray-900">个人中心</h2>
              <p className="text-gray-600">管理个人信息和简历</p>
            </div>
            <Button variant="ghost" onClick={onClose}>
              <X className="w-5 h-5" />
            </Button>
          </div>
        </div>

        <div className="p-6 space-y-6">
          {/* 基本信息 */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <User className="w-5 h-5" />
                <span>基本信息</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">用户名</label>
                  <Input
                    value={profile.username}
                    onChange={(e) => setProfile({ ...profile, username: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">邮箱</label>
                  <Input
                    type="email"
                    value={profile.email}
                    onChange={(e) => setProfile({ ...profile, email: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">手机号</label>
                  <Input value={profile.phone} onChange={(e) => setProfile({ ...profile, phone: e.target.value })} />
                </div>
              </div>
            </CardContent>
          </Card>

          {/* 简历管理 */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <FileText className="w-5 h-5" />
                  <span>简历管理</span>
                </div>
                <div>
                  <input
                    type="file"
                    multiple
                    accept=".pdf,.doc,.docx"
                    onChange={handleFileUpload}
                    className="hidden"
                    id="resume-upload"
                    ref={fileInputRef}
                  />
                  <Button asChild variant="outline" size="sm" disabled={loading}>
                    <label htmlFor="resume-upload" className="cursor-pointer">
                      <Upload className="w-4 h-4 mr-2 animate-bounce" />
                      {uploading ? "上传中..." : "上传简历"}
                    </label>
                  </Button>
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent>
              {uploadProgress !== null && (
                <div className="w-full bg-gray-200 rounded-full h-2.5 mb-4">
                  <div className="bg-blue-500 h-2.5 rounded-full transition-all duration-200" style={{ width: `${uploadProgress}%` }}></div>
                </div>
              )}
              {loading ? (
                <div className="flex flex-col items-center justify-center py-8">
                  <svg className="animate-spin h-8 w-8 text-gray-400 mb-2" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path></svg>
                  <span className="text-gray-500">正在加载...</span>
                </div>
              ) : resumes.length === 0 ? (
                <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
                  <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-gray-900 mb-2">还没有上传简历</h3>
                  <p className="text-gray-600 mb-4">支持 PDF、Word 格式，可上传多份简历</p>
                  <Button asChild disabled={uploading}>
                    <label htmlFor="resume-upload" className="cursor-pointer">
                      <Upload className="w-4 h-4 mr-2 animate-bounce" />
                      {uploading ? "上传中..." : "选择文件"}
                    </label>
                  </Button>
                </div>
              ) : (
                <div className="space-y-3">
                  {resumes.map((resume) => (
                    <div
                      key={resume.id}
                      className="flex items-center justify-between p-4 bg-gray-50 border border-gray-200 rounded-lg hover:bg-gray-100 transition-colors"
                    >
                      <div className="flex items-center space-x-3">
                        <div className="text-2xl">{getFileIcon(resume.type)}</div>
                        <div>
                          <p className="font-medium text-gray-900">{resume.name}</p>
                          <div className="flex items-center space-x-4 text-sm text-gray-600">
                            <span>上传时间: {resume.uploadTime.toLocaleDateString()}</span>
                            <span>大小: {resume.size}</span>
                            <Badge variant="outline" className="text-xs">
                              {resume.type.toUpperCase()}
                            </Badge>
                          </div>
                        </div>
                      </div>
                      <div className="flex space-x-2">
                        <Button variant="ghost" size="sm" title="下载" onClick={() => previewResume(resume.id)}>
                          <Download className="w-4 h-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => deleteResumeHandler(resume.id)}
                          className="text-red-600 hover:text-red-700"
                          title="删除"
                          disabled={!!resume.deleting}
                        >
                          {resume.deleting ? (
                            <svg className="animate-spin w-4 h-4" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"></path></svg>
                          ) : (
                            <Trash2 className="w-4 h-4" />
                          )}
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              )}
              {/* 上传简历建议提示 */}
              <div className="mt-6 text-sm text-blue-700 bg-blue-50 border border-blue-100 rounded px-3 py-2">
                简历仅支持PDF格式，建议命名为期望岗位。
              </div>
            </CardContent>
          </Card>

          {/* 操作按钮 */}
          <div className="flex justify-end space-x-3 pt-4 border-t border-gray-200">
            <Button variant="outline" onClick={handleCancel} disabled={saving}>
              取消
            </Button>
            <Button onClick={handleSave} disabled={saving}>{saving ? "保存中..." : "保存更改"}</Button>
          </div>
        </div>
      </div>
    </div>
  )
}
