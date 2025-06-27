"use client"

import type React from "react"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { X, Upload, FileText, User, Trash2, Download, Eye } from "lucide-react"

interface ProfileCenterProps {
  user: { username: string; email: string; phone: string }
  onClose: () => void
  onUpdateUser: (user: { username: string; email: string; phone: string }) => void
}

interface Resume {
  id: string
  name: string
  uploadTime: Date
  size: string
  type: string
}

export function ProfileCenter({ user, onClose, onUpdateUser }: ProfileCenterProps) {
  const [profile, setProfile] = useState({
    username: user.username,
    email: user.email,
    phone: user.phone,
  })

  const [resumes, setResumes] = useState<Resume[]>([
    {
      id: "1",
      name: "张三_前端开发工程师_简历.pdf",
      uploadTime: new Date("2024-01-20"),
      size: "2.3 MB",
      type: "pdf",
    },
    {
      id: "2",
      name: "张三_产品经理_简历.docx",
      uploadTime: new Date("2024-01-15"),
      size: "1.8 MB",
      type: "docx",
    },
  ])

  const handleSave = () => {
    onUpdateUser(profile)
    onClose()
  }

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files
    if (files) {
      Array.from(files).forEach((file) => {
        const newResume: Resume = {
          id: Date.now().toString() + Math.random().toString(),
          name: file.name,
          uploadTime: new Date(),
          size: (file.size / 1024 / 1024).toFixed(1) + " MB",
          type: file.name.split(".").pop() || "unknown",
        }
        setResumes((prev) => [...prev, newResume])
      })
    }
  }

  const deleteResume = (id: string) => {
    setResumes((prev) => prev.filter((resume) => resume.id !== id))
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
                  />
                  <Button asChild variant="outline" size="sm">
                    <label htmlFor="resume-upload" className="cursor-pointer">
                      <Upload className="w-4 h-4 mr-2" />
                      上传简历
                    </label>
                  </Button>
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent>
              {resumes.length === 0 ? (
                <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
                  <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-gray-900 mb-2">还没有上传简历</h3>
                  <p className="text-gray-600 mb-4">支持 PDF、Word 格式，可上传多份简历</p>
                  <Button asChild>
                    <label htmlFor="resume-upload" className="cursor-pointer">
                      <Upload className="w-4 h-4 mr-2" />
                      选择文件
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
                        <Button variant="ghost" size="sm" title="预览">
                          <Eye className="w-4 h-4" />
                        </Button>
                        <Button variant="ghost" size="sm" title="下载">
                          <Download className="w-4 h-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => deleteResume(resume.id)}
                          className="text-red-600 hover:text-red-700"
                          title="删除"
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              )}

              {/* 上传提示 */}
              <div className="mt-4 bg-blue-50 border border-blue-200 rounded-lg p-4">
                <h4 className="font-medium text-blue-900 mb-2">简历管理提示</h4>
                <ul className="text-sm text-blue-700 space-y-1">
                  <li>• 支持上传多份简历，针对不同岗位使用不同版本</li>
                  <li>• 支持 PDF、Word 格式，单个文件不超过 10MB</li>
                  <li>• 建议简历命名格式：姓名_职位_简历.pdf</li>
                  <li>• 可以随时预览、下载或删除已上传的简历</li>
                </ul>
              </div>
            </CardContent>
          </Card>

          {/* 操作按钮 */}
          <div className="flex justify-end space-x-3 pt-4 border-t border-gray-200">
            <Button variant="outline" onClick={onClose}>
              取消
            </Button>
            <Button onClick={handleSave}>保存更改</Button>
          </div>
        </div>
      </div>
    </div>
  )
}
