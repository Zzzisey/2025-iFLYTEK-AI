"use client"

import { useState, useEffect, useRef } from "react"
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
  Trash2,
} from "lucide-react"
import type { JobFile } from "@/types/job"
import { MockInterviewDialog } from "@/components/mock-interview-dialog"
import { getEnterpriseById, deleteJob as deleteJobAPI, getFolders, getJobs } from "@/lib/api"
import { apiRequest } from "@/lib/api"
import { getStatusBadgeClass } from "@/lib/utils"

interface JobDetailProps {
  job: JobFile
  onBack: () => void
  onUpdateJob: (jobId: number, updates: Partial<JobFile>) => void
}

// 教育水平映射
const educationLevelMap: Record<string, string> = {
  associate: '大专',
  bachelor: '本科',
  master: '硕士',
  doctor: '博士',
  none: '学历不限',
};

export function JobDetail({ job, onBack, onUpdateJob }: JobDetailProps) {
  const [isEditing, setIsEditing] = useState(false)
  const [showMockInterview, setShowMockInterview] = useState(false)
  const [companyName, setCompanyName] = useState<string>("")
  const [editData, setEditData] = useState({
    position_name: job.position_name,
    workplace: job.workplace,
    min_salary: String(job.min_salary),
    max_salary: String(job.max_salary),
    education_level: job.education_level,
    education_special: job.education_special || "",
    status: job.status,
    responsibilities: job.responsibilities,
    requirement: job.requirement,
    user_comment: job.user_comment || "",
    tags: job.tags ? [...job.tags] : [],
  })
  const [deleting, setDeleting] = useState(false)
  const [tagInput, setTagInput] = useState("");
  const tagInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    async function fetchCompany() {
      if (job.enterprise_id) {
        try {
          const res = await getEnterpriseById(job.enterprise_id)
          setCompanyName(res.name)
        } catch {
          setCompanyName("")
        }
      }
    }
    fetchCompany()
  }, [job.enterprise_id])

  const handleSave = async () => {
    // 1. 先为没有id的标签创建新标签
    const tagsWithId = [];
    for (const tag of editData.tags) {
      if (!tag.id || typeof tag.id !== 'number' || String(tag.id).startsWith('temp')) {
        // 创建新标签
        const created = await apiRequest('/tag/', {
          method: 'POST',
          body: JSON.stringify({ name: tag.name }),
        });
        tagsWithId.push(created);
      } else {
        tagsWithId.push(tag);
      }
    }
    // 2. 只提取真实数字类型的 tag id
    const tag_ids = tagsWithId.map(t => t.id).filter(id => typeof id === 'number' && Number.isFinite(id));
    // 3. 调用onUpdateJob，传递tag_ids
    onUpdateJob(Number(job.id), {
      position_name: editData.position_name,
      workplace: editData.workplace,
      min_salary: Number(editData.min_salary),
      max_salary: Number(editData.max_salary),
      education_level: editData.education_level,
      education_special: editData.education_special,
      status: editData.status,
      responsibilities: editData.responsibilities,
      requirement: editData.requirement,
      user_comment: editData.user_comment,
      tag_ids: tag_ids,
    })
    setIsEditing(false)
  }

  const handleCancel = () => {
    setEditData({
      position_name: job.position_name,
      workplace: job.workplace,
      min_salary: String(job.min_salary),
      max_salary: String(job.max_salary),
      education_level: job.education_level,
      education_special: job.education_special || "",
      status: job.status,
      responsibilities: job.responsibilities,
      requirement: job.requirement,
      user_comment: job.user_comment || "",
      tags: job.tags ? [...job.tags] : [],
    })
    setIsEditing(false)
  }

  const handleDelete = async () => {
    if (!window.confirm("确定要删除该岗位吗？")) return
    setDeleting(true)
    try {
      await deleteJobAPI(String(job.id))
      // 删除后刷新岗位和文件夹数据
      if (onBack) onBack()
      // 可选：可在父组件刷新folders/jobs
    } catch (e) {
      alert("删除失败，请稍后重试")
    } finally {
      setDeleting(false)
    }
  }

  const handleTagInputKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && tagInput.trim()) {
      if (!editData.tags.find((t: any) => t.name === tagInput.trim())) {
        setEditData({
          ...editData,
          tags: [...editData.tags, { id: `temp_${Date.now()}`, name: tagInput.trim() }],
        });
      }
      setTagInput("");
      e.preventDefault();
    }
  };

  const handleRemoveTag = (name: string) => {
    setEditData({
      ...editData,
      tags: editData.tags.filter((t: any) => t.name !== name),
    });
  };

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
            <h1 className="text-2xl font-bold text-gray-900">{job.position_name}</h1>
            <p className="text-gray-600">{companyName}</p>
          </div>
          <div className="flex flex-col space-y-2">
            <Button variant="outline" onClick={() => setShowMockInterview(true)}>
              <Mic className="w-4 h-4 mr-2" />
              模拟面试
            </Button>
          </div>
          {isEditing ? (
            <div className="flex space-x-2">
              <Button variant="outline" onClick={handleSave}>
                <Save className="w-4 h-4 mr-2" />
                保存
              </Button>
              <Button variant="outline" onClick={handleCancel}>
                <X className="w-4 h-4 mr-2" />
                取消
              </Button>
            </div>
          ) : (
            <Button variant="outline" onClick={() => setIsEditing(true)}>
              <Edit3 className="w-4 h-4 mr-2" />
              编辑
            </Button>
          )}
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
                    value={companyName}
                    disabled
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">职位</label>
                  <Input
                    value={editData.position_name}
                    onChange={(e) => setEditData({ ...editData, position_name: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">工作地点</label>
                  <Input value={editData.workplace} onChange={(e) => setEditData({ ...editData, workplace: e.target.value })} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">学历要求</label>
                  <Select
                    value={editData.education_level}
                    onValueChange={(value) => setEditData({ ...editData, education_level: value })}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="请选择学历要求" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="associate">大专</SelectItem>
                      <SelectItem value="bachelor">本科</SelectItem>
                      <SelectItem value="master">硕士</SelectItem>
                      <SelectItem value="doctor">博士</SelectItem>
                      <SelectItem value="none">学历不限</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">专业要求</label>
                  <Input value={editData.education_special} onChange={(e) => setEditData({ ...editData, education_special: e.target.value })} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">薪资下限</label>
                  <Input
                    value={editData.min_salary}
                    onChange={(e) => setEditData({ ...editData, min_salary: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">薪资上限</label>
                  <Input
                    value={editData.max_salary}
                    onChange={(e) => setEditData({ ...editData, max_salary: e.target.value })}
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
                      <SelectItem value="待投递">待投递</SelectItem>
                      <SelectItem value="初筛中">初筛中</SelectItem>
                      <SelectItem value="笔试中">笔试中</SelectItem>
                      <SelectItem value="一面中">一面中</SelectItem>
                      <SelectItem value="二面中">二面中</SelectItem>
                      <SelectItem value="n面中">n面中</SelectItem>
                      <SelectItem value="offer">offer</SelectItem>
                      <SelectItem value="初筛挂">初筛挂</SelectItem>
                      <SelectItem value="笔试挂">笔试挂</SelectItem>
                      <SelectItem value="一面挂">一面挂</SelectItem>
                      <SelectItem value="二面挂">二面挂</SelectItem>
                      <SelectItem value="n面挂">n面挂</SelectItem>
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
                    <p className="font-medium">{companyName}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <MapPin className="w-4 h-4 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">城市</p>
                    <p className="font-medium">{job.workplace}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <DollarSign className="w-4 h-4 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">薪资</p>
                    <p className="font-medium">{job.min_salary}k - {job.max_salary}k</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <GraduationCap className="w-4 h-4 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">学历要求</p>
                    <p className="font-medium">{educationLevelMap[job.education_level] || job.education_level}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <Calendar className="w-4 h-4 text-gray-500" />
                  <div>
                    <p className="text-sm text-gray-500">状态</p>
                    <Badge className={getStatusBadgeClass(job.status)}>{job.status}</Badge>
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
                <div className="flex flex-wrap gap-2 items-center">
                  {editData.tags.map((tag: any) => (
                    <Badge key={tag.name} variant="outline" className="bg-blue-50 text-blue-700 flex items-center">
                      {tag.name}
                      <span
                        className="ml-1 cursor-pointer text-gray-400 hover:text-red-500"
                        onClick={() => handleRemoveTag(tag.name)}
                      >×</span>
                    </Badge>
                  ))}
                  <input
                    ref={tagInputRef}
                    className="border rounded px-2 py-1 text-sm outline-none"
                    style={{ minWidth: 60 }}
                    placeholder="回车添加标签"
                    value={tagInput}
                    onChange={e => setTagInput(e.target.value)}
                    onKeyDown={handleTagInputKeyDown}
                  />
                </div>
              ) : (
                <div className="flex flex-wrap gap-2">
                  {(job.tags || []).map((tag) => (
                    <Badge key={tag.name} variant="outline" className="bg-blue-50 text-blue-700">
                      {tag.name}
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
                  value={editData.user_comment}
                  onChange={(e) => setEditData({ ...editData, user_comment: e.target.value })}
                  rows={3}
                />
              ) : (
                <p className="text-gray-700 bg-gray-50 p-3 rounded-lg">{job.user_comment || "暂无备注"}</p>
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
                value={editData.responsibilities}
                onChange={(e) => setEditData({ ...editData, responsibilities: e.target.value })}
                rows={6}
              />
            ) : (
              <pre className="text-gray-700 leading-relaxed whitespace-pre-wrap">{job.responsibilities}</pre>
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
                value={editData.requirement}
                onChange={(e) => setEditData({ ...editData, requirement: e.target.value })}
                rows={6}
              />
            ) : (
              <pre className="text-gray-700 leading-relaxed whitespace-pre-wrap">{job.requirement}</pre>
            )}
          </CardContent>
        </Card>
      </div>

      {showMockInterview && (
        <MockInterviewDialog
          job={job}
          companyName={companyName}
          onClose={() => setShowMockInterview(false)}
        />
      )}
    </div>
  )
}
