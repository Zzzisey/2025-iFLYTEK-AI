"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import {
  ArrowLeft,
  Building2,
  MapPin,
  DollarSign,
  Calendar,
  FileText,
  Edit3,
  Save,
  X,
  Mic,
  GraduationCap,
  Tag,
  StickyNote,
} from "lucide-react"
import type { JobFile } from "@/types/job"
import { MockInterviewDialog } from "@/components/mock-interview-dialog"

interface JobDetailProps {
  job: JobFile
  onBack: () => void
  onUpdateJob: (jobId: string, updates: Partial<JobFile>) => void
}

export function JobDetail({ job, onBack, onUpdateJob }: JobDetailProps) {
  const [isEditing, setIsEditing] = useState(false)
  const [showMockInterview, setShowMockInterview] = useState(false)
  const [editData, setEditData] = useState({
    company: job.company,
    position: job.position,
    level: job.level,
    city: job.city,
    salary: job.salary,
    education: job.education,
    status: job.status,
    description: job.description,
    requirements: job.requirements,
    notes: job.notes || "",
    skills: job.skills.join(", "),
    benefits: job.benefits.join(", "),
    tags: job.tags.join(", "),
  })

  const handleSave = () => {
    onUpdateJob(job.id, {
      ...editData,
      skills: editData.skills
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
      benefits: editData.benefits
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
      tags: editData.tags
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
    })
    setIsEditing(false)
  }

  const handleCancel = () => {
    setEditData({
      company: job.company,
      position: job.position,
      level: job.level,
      city: job.city,
      salary: job.salary,
      education: job.education,
      status: job.status,
      description: job.description,
      requirements: job.requirements,
      notes: job.notes || "",
      skills: job.skills.join(", "),
      benefits: job.benefits.join(", "),
      tags: job.tags.join(", "),
    })
    setIsEditing(false)
  }

  return (
    <div className="flex-1 bg-gray-50">
      {/* 头部 */}
      <div className="bg-white border-b border-gray-200 p-6">
        <div className="flex items-center space-x-4">
          <Button variant="ghost" size="sm" onClick={onBack}>
            <ArrowLeft className="w-4 h-4 mr-2" />
            返回
          </Button>
          <div className="flex-1">
            <h1 className="text-2xl font-bold text-gray-900">{job.position}</h1>
            <p className="text-gray-600">{job.company}</p>
          </div>
          <div className="flex space-x-2">
            <Button variant="outline" onClick={() => setShowMockInterview(true)}>
              <Mic className="w-4 h-4 mr-2" />
              模拟面试
            </Button>
            {isEditing ? (
              <>
                <Button variant="outline" onClick={handleCancel}>
                  <X className="w-4 h-4 mr-2" />
                  取消
                </Button>
                <Button onClick={handleSave}>
                  <Save className="w-4 h-4 mr-2" />
                  保存
                </Button>
              </>
            ) : (
              <Button variant="outline" onClick={() => setIsEditing(true)}>
                <Edit3 className="w-4 h-4 mr-2" />
                编辑
              </Button>
            )}
          </div>
        </div>
      </div>

      <div className="p-6 space-y-6 overflow-y-auto">
        {/* 基本信息 */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <FileText className="w-5 h-5" />
              <span>基本信息</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            {isEditing ? (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">公司</label>
                  <Input
                    value={editData.company}
                    onChange={(e) => setEditData({ ...editData, company: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">职位</label>
                  <Input
                    value={editData.position}
                    onChange={(e) => setEditData({ ...editData, position: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">级别</label>
                  <Input value={editData.level} onChange={(e) => setEditData({ ...editData, level: e.target.value })} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">城市</label>
                  <Input value={editData.city} onChange={(e) => setEditData({ ...editData, city: e.target.value })} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">薪资</label>
                  <Input
                    value={editData.salary}
                    onChange={(e) => setEditData({ ...editData, salary: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">学历要求</label>
                  <Input
                    value={editData.education}
                    onChange={(e) => setEditData({ ...editData, education: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">状态</label>
                  <Select
                    value={editData.status}
                    onValueChange={(value) => setEditData({ ...editData, status: value })}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="待申请">待申请</SelectItem>
                      <SelectItem value="已投递">已投递</SelectItem>
                      <SelectItem value="一面">一面</SelectItem>
                      <SelectItem value="二面">二面</SelectItem>
                      <SelectItem value="Offer">Offer</SelectItem>
                      <SelectItem value="已拒绝">已拒绝</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
            ) : (
              <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
                <div className="flex items-center space-x-2">
                  <Building2 className="w-4 h-4 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">公司</p>
                    <p className="font-medium">{job.company}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <MapPin className="w-4 h-4 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">城市</p>
                    <p className="font-medium">{job.city}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <DollarSign className="w-4 h-4 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">薪资</p>
                    <p className="font-medium">{job.salary}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <GraduationCap className="w-4 h-4 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">学历要求</p>
                    <p className="font-medium">{job.education}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Calendar className="w-4 h-4 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">状态</p>
                    <Badge>{job.status}</Badge>
                  </div>
                </div>
              </div>
            )}

            {/* 标签 */}
            <div>
              <div className="flex items-center space-x-2 mb-2">
                <Tag className="w-4 h-4 text-gray-500" />
                <p className="text-sm font-medium text-gray-700">标签</p>
              </div>
              {isEditing ? (
                <Input
                  placeholder="用逗号分隔多个标签"
                  value={editData.tags}
                  onChange={(e) => setEditData({ ...editData, tags: e.target.value })}
                />
              ) : (
                <div className="flex flex-wrap gap-2">
                  {job.tags.map((tag) => (
                    <Badge key={tag} variant="outline" className="bg-blue-50 text-blue-700">
                      {tag}
                    </Badge>
                  ))}
                </div>
              )}
            </div>

            {/* 备注 */}
            <div>
              <div className="flex items-center space-x-2 mb-2">
                <StickyNote className="w-4 h-4 text-gray-500" />
                <p className="text-sm font-medium text-gray-700">备注</p>
              </div>
              {isEditing ? (
                <Textarea
                  placeholder="添加个人备注..."
                  value={editData.notes}
                  onChange={(e) => setEditData({ ...editData, notes: e.target.value })}
                  rows={3}
                />
              ) : (
                <p className="text-gray-700 bg-gray-50 p-3 rounded-lg">{job.notes || "暂无备注"}</p>
              )}
            </div>
          </CardContent>
        </Card>

        {/* 岗位描述 */}
        <Card>
          <CardHeader>
            <CardTitle>岗位描述</CardTitle>
          </CardHeader>
          <CardContent>
            {isEditing ? (
              <Textarea
                value={editData.description}
                onChange={(e) => setEditData({ ...editData, description: e.target.value })}
                rows={6}
              />
            ) : (
              <p className="text-gray-700 leading-relaxed">{job.description}</p>
            )}
          </CardContent>
        </Card>

        {/* 任职要求 */}
        <Card>
          <CardHeader>
            <CardTitle>任职要求</CardTitle>
          </CardHeader>
          <CardContent>
            {isEditing ? (
              <Textarea
                value={editData.requirements}
                onChange={(e) => setEditData({ ...editData, requirements: e.target.value })}
                rows={6}
              />
            ) : (
              <p className="text-gray-700 leading-relaxed">{job.requirements}</p>
            )}
          </CardContent>
        </Card>
      </div>

      {/* 模拟面试对话框 */}
      {showMockInterview && <MockInterviewDialog job={job} onClose={() => setShowMockInterview(false)} />}
    </div>
  )
}
