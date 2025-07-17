"use client"

import { useState, useRef, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Label } from "@/components/ui/label"
import { X, Upload, FileText, ImageIcon, Sparkles } from "lucide-react"
import { Card, CardContent } from "@/components/ui/card"
import { getEnterpriseByName, createEnterprise, createJob, apiRequest } from "@/lib/api"

interface AddJobDialogProps {
  folderId: string
  onClose: () => void
  onJobAdded?: () => void
}

// 标签相关API（直接走后端接口）
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

async function getTagsByName(name: string) {
  const token = localStorage.getItem('token');
  return fetch(`${API_BASE_URL}/tag/?name=${encodeURIComponent(name)}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { 'Authorization': `Bearer ${token}` } : {})
    }
  }).then(res => res.json())
}
async function createTag(name: string) {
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

export function AddJobDialog({ folderId, onClose, onJobAdded }: AddJobDialogProps) {
  const [tab, setTab] = useState<"manual" | "ai">("manual")
  // 手动模式字段
  const [form, setForm] = useState({
    company: "",
    position: "",
    city: "",
    min_salary: "",
    max_salary: "",
    education: "bachelor",
    education_special: "",
    description: "",
    requirements: "",
    notes: "",
    status: "待投递",
  })
  // AI模式字段
  const [aiText, setAiText] = useState("")
  const [aiFile, setAiFile] = useState<File | null>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)
  // 新增企业相关状态
  const [companySearch, setCompanySearch] = useState("")
  const [companyId, setCompanyId] = useState<number | null>(null)
  const [companyLoading, setCompanyLoading] = useState(false)
  const [companyError, setCompanyError] = useState("")
  const [companyOptions, setCompanyOptions] = useState<{ id: number; name: string }[]>([])
  // 标签相关
  const [tagInput, setTagInput] = useState("")
  const [tagOptions, setTagOptions] = useState<{ id: number; name: string }[]>([])
  const [selectedTags, setSelectedTags] = useState<{ id: number; name: string }[]>([])
  const [tagLoading, setTagLoading] = useState(false)

  const handleManualChange = (key: string, value: string) => {
    setForm((prev) => ({ ...prev, [key]: value }))
  }

  // 公司输入框变化时
  const handleCompanyChange = (value: string) => {
    setForm(prev => ({ ...prev, company: value }))
    setCompanySearch(value)
    setCompanyId(null)
    setCompanyError("")
  }

  // 公司输入变化时自动查找
  useEffect(() => {
    if (companySearch.trim()) {
      setCompanyLoading(true)
      getEnterpriseByName(companySearch.trim())
        .then(res => {
          const options = res?.items || (Array.isArray(res) ? res : [])
          setCompanyOptions(options)
        })
        .catch(() => setCompanyOptions([]))
        .finally(() => setCompanyLoading(false))
    } else {
      setCompanyOptions([])
    }
  }, [companySearch])

  // 选择公司
  const handleSelectCompany = (company: { id: number; name: string }) => {
    setForm(prev => ({ ...prev, company: company.name }))
    setCompanyId(company.id)
    setCompanyOptions([])
  }

  // 标签输入变化时自动查找
  useEffect(() => {
    if (tagInput.trim()) {
      setTagLoading(true)
      getTagsByName(tagInput.trim())
        .then(res => setTagOptions(res.items || []))
        .finally(() => setTagLoading(false))
    } else {
      setTagOptions([])
    }
  }, [tagInput])

  // 选择标签
  const handleSelectTag = (tag: { id: number; name: string }) => {
    if (!selectedTags.find(t => t.id === tag.id)) {
      setSelectedTags([...selectedTags, tag])
    }
    setTagInput("")
    setTagOptions([])
  }
  // 新建标签
  const handleCreateTag = async (name: string) => {
    setTagLoading(true)
    try {
      const tag = await createTag(name)
      // 类型校验，确保tag有id和name
      if (tag && typeof tag.id === 'number' && typeof tag.name === 'string') {
        setSelectedTags([...selectedTags, tag])
      }
      setTagInput("")
      setTagOptions([])
    } finally {
      setTagLoading(false)
    }
  }
  // 移除已选标签
  const handleRemoveTag = (id: number) => {
    setSelectedTags(selectedTags.filter(t => t.id !== id))
  }

  // 手动提交岗位
  const handleManualSubmit = async () => {
    let enterpriseId = companyId
    if (!enterpriseId && form.company.trim()) {
      // 自动新建公司
      try {
        const newEnt = await createEnterprise({
          name: form.company.trim(),
          industry: "未知",
          scale: "",
          description: ""
        })
        enterpriseId = newEnt.id
      } catch (err: any) {
        alert("新建公司失败: " + (err.message || "未知错误"))
        return
      }
    }
    if (!enterpriseId) {
      alert("请填写公司名称")
      return
    }
    // 组装岗位数据
    // 只允许selectedTags中有id和name的对象
    const validTags = selectedTags.filter(t => typeof t.id === 'number' && typeof t.name === 'string')
    const tag_ids = validTags.map(t => t.id)
    const tag_names = validTags.filter(t => !t.id && t.name).map(t => t.name)
    const jobData = {
      enterprise_id: enterpriseId,
      folder_id: folderId ? Number(folderId) : null,
      position_name: form.position,
      workplace: form.city,
      min_salary: Number(form.min_salary) || 0,
      max_salary: Number(form.max_salary) || 0,
      education_level: form.education ,
      education_special: form.education_special,
      responsibilities: form.description,
      requirement: form.requirements,
      user_comment: form.notes,
      tag_ids,
      tag_names,
      status: form.status,
    }
    try {
      await createJob(jobData)
      if (typeof onJobAdded === 'function') onJobAdded()
      onClose()
    } catch (err: any) {
      alert("添加岗位失败: " + (err.message || "未知错误"))
    }
  }

  const handleAiSubmit = async () => {
    setIsProcessing(true)
    // TODO: 这里应调用AI解析逻辑
    setTimeout(() => {
      setIsProcessing(false)
      onClose()
    }, 2000)
  }

  const handleFileDrop = (e: React.DragEvent) => {
    e.preventDefault()
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setAiFile(e.dataTransfer.files[0])
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        {/* 头部 */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-bold text-gray-900">创建新的岗位卡片</h2>
            <Button variant="ghost" onClick={onClose}>
              <X className="w-6 h-6" />
            </Button>
          </div>
          <p className="text-gray-600 mt-1">支持单个岗位信息输入，AI将自动提取关键信息</p>
        </div>

        <div className="p-6">
          <div className="mb-6 flex w-full rounded-xl overflow-hidden border border-gray-200 bg-gray-50">
            <button
              className={`flex-1 py-3 text-lg font-medium transition-all ${tab === "manual" ? "bg-white text-black shadow-sm" : "text-gray-500"}`}
              style={{ borderRadius: "16px 0 0 16px" }}
              onClick={() => setTab("manual")}
            >
              手动创建
            </button>
            <button
              className={`flex-1 py-3 text-lg font-medium transition-all ${tab === "ai" ? "bg-white text-black shadow-sm" : "text-gray-500"}`}
              style={{ borderRadius: "0 16px 16px 0" }}
              onClick={() => setTab("ai")}
            >
              智能解析
            </button>
          </div>

          {tab === "manual" && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div className="relative">
                  <Input
                    placeholder="公司"
                    value={form.company}
                    onChange={e => handleCompanyChange(e.target.value)}
                    autoComplete="off"
                  />
                  {companyLoading && <div className="text-xs text-gray-400 px-1 py-1">公司检索中...</div>}
                  {companyOptions.length > 0 && (
                    <div className="absolute w-full border rounded bg-white mt-1 max-h-40 overflow-y-auto z-20 shadow-lg">
                      {companyOptions.map(company => (
                        <div
                          key={company.id}
                          className="px-3 py-2 hover:bg-gray-100 cursor-pointer"
                          onClick={() => handleSelectCompany(company)}
                        >
                          {company.name}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
                <Input placeholder="职位名称" value={form.position} onChange={e => handleManualChange("position", e.target.value)} />
                <Input placeholder="工作地点" value={form.city} onChange={e => handleManualChange("city", e.target.value)} />
                <Input placeholder="最低薪资" value={form.min_salary} onChange={e => handleManualChange("min_salary", e.target.value)} />
                <Input placeholder="最高薪资" value={form.max_salary} onChange={e => handleManualChange("max_salary", e.target.value)} />
                <select className="border rounded px-2 py-1" value={form.education} onChange={e => handleManualChange("education", e.target.value)}>
                  <option value="associate">大专</option>
                  <option value="bachelor">本科</option>
                  <option value="master">硕士</option>
                  <option value="doctor">博士</option>
                  <option value="none">不限</option>
                </select>
                <Input placeholder="专业要求（可选）" value={form.education_special} onChange={e => handleManualChange("education_special", e.target.value)} />
                <Input placeholder="备注（可选）" value={form.notes} onChange={e => handleManualChange("notes", e.target.value)} />
                <select className="border rounded px-2 py-1" value={form.status} onChange={e => handleManualChange("status", e.target.value)}>
                  <option value="待投递">待投递</option>
                  <option value="初筛中">初筛中</option>
                  <option value="笔试中">笔试中</option>
                  <option value="面试中">面试中</option>
                  <option value="offer">offer</option>
                  <option value="初筛挂">初筛挂</option>
                  <option value="笔试挂">笔试挂</option>
                  <option value="面试挂">面试挂</option>
                </select>
              </div>
              <Textarea placeholder="工作职责" value={form.description} onChange={e => handleManualChange("description", e.target.value)} className="h-24" />
              <Textarea placeholder="任职要求" value={form.requirements} onChange={e => handleManualChange("requirements", e.target.value)} className="h-24" />
              {/* 标签多选输入 */}
              <div>
                <div className="mb-1 font-medium">标签</div>
                <div className="flex flex-wrap gap-2 mb-2">
                  {selectedTags.map(tag => (
                    <span key={tag.id} className="bg-blue-100 text-blue-700 px-2 py-1 rounded flex items-center">
                      {tag.name}
                      <button type="button" className="ml-1 text-xs" onClick={() => handleRemoveTag(tag.id)}><X className="w-3 h-3" /></button>
                    </span>
                  ))}
                </div>
                <Input
                  placeholder="输入标签并选择或新建"
                  value={tagInput}
                  onChange={e => setTagInput(e.target.value)}
                  onKeyDown={e => {
                    if (e.key === 'Enter' && tagInput.trim()) {
                      // 如果没有可选项则新建
                      if (!tagOptions.find(t => t.name === tagInput.trim())) {
                        handleCreateTag(tagInput.trim())
                      }
                    }
                  }}
                />
                {tagLoading && <div className="text-xs text-gray-400">标签检索中...</div>}
                {tagOptions.length > 0 && (
                  <div className="border rounded bg-white mt-1 max-h-32 overflow-y-auto z-10">
                    {tagOptions.map(tag => (
                      <div key={tag.id} className="px-2 py-1 hover:bg-gray-100 cursor-pointer" onClick={() => handleSelectTag(tag)}>
                        {tag.name}
                      </div>
                    ))}
                  </div>
                )}
              </div>
              <Button onClick={handleManualSubmit} className="w-full">添加岗位</Button>
            </div>
          )}

          {tab === "ai" && (
            <div className="space-y-6">
              <div className="text-base font-semibold mb-2">粘贴职位信息</div>
              <div
                className="border-2 border-dashed rounded-xl p-6 text-center bg-white"
                onDrop={handleFileDrop}
                onDragOver={e => e.preventDefault()}
              >
                <Textarea
                  placeholder="粘贴邮件内容、职位JD或任何包含职位信息的文本..."
                  value={aiText}
                  onChange={e => setAiText(e.target.value)}
                  className="h-32 bg-gray-50 text-base placeholder-gray-400"
                />
                <input
                  type="file"
                  ref={fileInputRef}
                  className="hidden"
                  onChange={e => {
                    if (e.target.files && e.target.files.length > 0) setAiFile(e.target.files[0])
                  }}
                  accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"
                />
                <div className="flex justify-between items-center mt-4">
                  <Button asChild variant="outline" className="rounded-lg px-4 py-2 text-base">
                    <label htmlFor="file-upload" className="cursor-pointer" onClick={() => fileInputRef.current?.click()}>
                      上传文件
                    </label>
                  </Button>
                  {aiFile && <div className="text-sm text-blue-600">已选择文件：{aiFile.name}</div>}
                </div>
              </div>
              <Button onClick={handleAiSubmit} disabled={isProcessing} className="w-full rounded-xl py-3 text-lg font-semibold mt-4">
                {isProcessing ? "智能解析中..." : "智能解析职位信息"}
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
