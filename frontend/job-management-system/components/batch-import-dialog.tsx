"use client"

import type React from "react"
import { useState, useCallback, useRef, useEffect } from "react"
import { useToast } from "../hooks/use-toast"
import { extractFromFile, batchCreateJobs } from "../lib/api"
import { Button } from "./ui/button"
import { Card, CardContent } from "./ui/card"
import { X, Upload, FileText, ImageIcon, FileSpreadsheet, File, Check, AlertCircle, Sparkles, Trash2 } from "lucide-react"

interface BatchImportDialogProps {
  folderId: string
  onClose: () => void
  onImportSuccess?: () => void
}

interface UploadFile {
  id: string
  file: File
  status: "pending" | "processing" | "completed" | "error" | "canceled"
  extractedData?: any
  errorMessage?: string
}

const MAX_CONCURRENT_UPLOADS = 3;

export function BatchImportDialog({ folderId, onClose, onImportSuccess }: BatchImportDialogProps) {
  const [uploadFiles, setUploadFiles] = useState<UploadFile[]>([])
  const [isDragOver, setIsDragOver] = useState(false)
  const [isProcessing, setIsProcessing] = useState(false)
  const [isImporting, setIsImporting] = useState(false)
  const { toast } = useToast()
  const abortControllerRef = useRef<AbortController | null>(null)

  // 组件卸载时取消请求
  useEffect(() => {
    return () => {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort()
      }
    }
  }, [])

  const getFileIcon = (file: File) => {
    if (file.type.startsWith("image/")) return ImageIcon
    if (file.type.includes("sheet") || file.name.endsWith(".xlsx") || file.name.endsWith(".csv")) return FileSpreadsheet
    if (file.type.includes("document") || file.name.endsWith(".docx") || file.name.endsWith(".pdf")) return FileText
    return File
  }

  const getFileTypeColor = (file: File) => {
    if (file.type.startsWith("image/")) return "text-purple-600 bg-purple-50"
    if (file.type.includes("sheet") || file.name.endsWith(".xlsx") || file.name.endsWith(".csv"))
      return "text-green-600 bg-green-50"
    if (file.type.includes("document") || file.name.endsWith(".docx") || file.name.endsWith(".pdf"))
      return "text-blue-600 bg-blue-50"
    return "text-gray-600 bg-gray-50"
  }

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
    const files = Array.from(e.dataTransfer.files)
    addFiles(files)
  }, [])

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const files = Array.from(e.target.files)
      addFiles(files)
      e.target.value = "" // 重置输入，以便可以再次选择相同的文件
    }
  }

  const addFiles = (files: File[]) => {
    const newUploadFiles: UploadFile[] = files.map((file) => ({
      id: `${file.name}-${file.size}-${file.lastModified}-${Math.random()}`,
      file,
      status: "pending",
    }))
    setUploadFiles((prev) => [...prev, ...newUploadFiles])
  }

  const removeFile = (fileId: string) => {
    setUploadFiles((prev) => prev.filter((f) => f.id !== fileId))
  }

  const clearAllFiles = () => {
    setUploadFiles([])
  }

  const startProcessing = async () => {
    setIsProcessing(true)
    abortControllerRef.current = new AbortController()
    const signal = abortControllerRef.current.signal

    const pendingFiles = uploadFiles.filter((f) => f.status === "pending")
    
    // 设置初始状态为“处理中”
    setUploadFiles(prev => prev.map(f => pendingFiles.some(pf => pf.id === f.id) ? { ...f, status: "processing" } : f));

    const processFile = async (uploadFile: UploadFile) => {
      if (signal.aborted) {
        setUploadFiles(prev => prev.map(f => f.id === uploadFile.id ? { ...f, status: "canceled" } : f));
        return;
      }

      try {
        const extractedData = await extractFromFile(uploadFile.file, signal)
        if (signal.aborted) throw new DOMException('请求已取消', 'AbortError');
        
        setUploadFiles(prev => prev.map(f => f.id === uploadFile.id ? { ...f, status: "completed", extractedData } : f));
      } catch (error: any) {
        if (error.name === 'AbortError') {
          console.log(`文件 ${uploadFile.file.name} 的处理已被取消。`)
          setUploadFiles(prev => prev.map(f => f.id === uploadFile.id ? { ...f, status: "canceled", errorMessage: "处理被取消" } : f));
        } else {
          console.error("文件处理错误:", error)
          setUploadFiles(prev => prev.map(f => f.id === uploadFile.id ? { ...f, status: "error", errorMessage: error.message || "文件处理失败" } : f));
        }
      }
    }

    const queue = [...pendingFiles]
    const activePromises = new Set<Promise<void>>()

    const run = () => {
      while (activePromises.size < MAX_CONCURRENT_UPLOADS && queue.length > 0) {
        const fileToProcess = queue.shift()
        if (fileToProcess) {
          const promise = processFile(fileToProcess).finally(() => {
            activePromises.delete(promise)
            run()
          })
          activePromises.add(promise)
        }
      }

      if (activePromises.size === 0 && queue.length === 0) {
        setIsProcessing(false)
        abortControllerRef.current = null
      }
    }

    run()
  }

  const cancelProcessing = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort()
    }
    setIsProcessing(false)
  }

  const handleBatchImport = async () => {
    const completedFiles = uploadFiles.filter((f) => f.status === "completed" && f.extractedData)
    if (completedFiles.length === 0) {
      toast({
        title: "没有可导入的岗位",
        description: "请先处理文件并确保至少有一个成功提取的岗位。",
        variant: "destructive",
      })
      return
    }

    const jobsToCreate = completedFiles.flatMap((f) => f.extractedData)

    setIsImporting(true)
    try {
      await batchCreateJobs(jobsToCreate, folderId)
      toast({
        title: "导入成功",
        description: `成功导入 ${jobsToCreate.length} 个岗位。`,
      })
      if (onImportSuccess) {
        onImportSuccess()
      }
      onClose()
    } catch (error: any) {
      console.error("Batch import error:", error)
      toast({
        title: "导入失败",
        description: error.message || "批量导入时发生未知错误。",
        variant: "destructive",
      })
    } finally {
      setIsImporting(false)
    }
  }

  const completedCount = uploadFiles.filter((f) => f.status === "completed").length
  const errorCount = uploadFiles.filter((f) => f.status === "error").length
  const pendingCount = uploadFiles.filter(f => f.status === 'pending').length;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-4xl max-h-[90vh] flex flex-col">
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold text-gray-900">批量导入岗位</h2>
              <p className="text-gray-600">支持图片、表格、文档等多种格式，AI将自动提取岗位信息</p>
            </div>
            <Button variant="ghost" onClick={onClose} disabled={isImporting}>
              <X className="w-5 h-5" />
            </Button>
          </div>
        </div>

        <div className="p-6 space-y-6 overflow-y-auto flex-1">
          <div
            className={`border-2 border-dashed rounded-lg p-4 text-center transition-colors ${
              isDragOver ? "border-blue-400 bg-blue-50" : "border-gray-300"
            }`}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
          >
            <Upload className={`w-8 h-8 mx-auto mb-2 ${isDragOver ? "text-blue-500" : "text-gray-400"}`} />
            <h3 className="text-base font-medium text-gray-900 mb-1">
              {isDragOver ? "松开以上传文件" : "拖拽文件到这里或点击选择"}
            </h3>
            <p className="text-sm text-gray-600 mb-2">支持 JPG、PNG、PDF、Word、Excel、CSV 等格式</p>
            <input
              type="file"
              multiple
              accept=".jpg,.jpeg,.png,.pdf,.doc,.docx,.xls,.xlsx,.csv"
              onChange={handleFileSelect}
              className="hidden"
              id="file-upload"
              disabled={isProcessing || isImporting}
            />
            <Button asChild size="sm">
              <label htmlFor="file-upload" className={`cursor-pointer ${isProcessing || isImporting ? 'opacity-50 cursor-not-allowed' : ''}`}>
                选择文件
              </label>
            </Button>
          </div>

          {uploadFiles.length > 0 && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-semibold text-gray-900">文件列表 ({uploadFiles.length})</h3>
                <div className="flex items-center space-x-2">
                  <Button variant="outline" size="sm" onClick={clearAllFiles} disabled={isProcessing || isImporting}>
                    <Trash2 className="w-4 h-4 mr-2" />
                    全部清除
                  </Button>
                  {pendingCount > 0 && !isProcessing && (
                    <Button onClick={startProcessing}>
                      <Sparkles className="w-4 h-4 mr-2" />
                      开始处理 ({pendingCount})
                    </Button>
                  )}
                  {isProcessing && (
                    <Button variant="destructive" onClick={cancelProcessing}>
                      <X className="w-4 h-4 mr-2" />
                      取消处理
                    </Button>
                  )}
                </div>
              </div>

              <div className="space-y-3">
                {uploadFiles.map((uploadFile) => {
                  const FileIcon = getFileIcon(uploadFile.file)
                  const colorClass = getFileTypeColor(uploadFile.file)

                  return (
                    <Card key={uploadFile.id}>
                      <CardContent className="p-4">
                        <div className="flex items-center space-x-4">
                          <div className={`p-2 rounded-lg ${colorClass}`}>
                            <FileIcon className="w-6 h-6" />
                          </div>

                          <div className="flex-1 min-w-0">
                            <p className="font-medium text-gray-900 truncate">{uploadFile.file.name}</p>
                            <p className="text-sm text-gray-600">
                              {(uploadFile.file.size / 1024 / 1024).toFixed(2)} MB
                            </p>

                            {uploadFile.status === "processing" && (
                              <div className="mt-2">
                                <p className="text-xs text-gray-500 mt-1">AI正在提取信息...</p>
                              </div>
                            )}

                            {uploadFile.status === "completed" && uploadFile.extractedData && (
                              <div className="mt-2 p-2 bg-green-50 rounded text-sm">
                                <p className="text-green-800">
                                  ✓ 已提取：{uploadFile.extractedData.enterprise} - {uploadFile.extractedData.position_name}
                                </p>
                              </div>
                            )}

                            {uploadFile.status === "error" && (
                              <div className="mt-2 p-2 bg-red-50 rounded text-sm">
                                <p className="text-red-800">✗ {uploadFile.errorMessage}</p>
                              </div>
                            )}
                             {uploadFile.status === "canceled" && (
                              <div className="mt-2 p-2 bg-yellow-50 rounded text-sm">
                                <p className="text-yellow-800">⊘ {uploadFile.errorMessage}</p>
                              </div>
                            )}
                          </div>

                          <div className="flex items-center space-x-2">
                            {uploadFile.status === "completed" && (
                              <div className="w-6 h-6 bg-green-100 rounded-full flex items-center justify-center">
                                <Check className="w-4 h-4 text-green-600" />
                              </div>
                            )}
                            {uploadFile.status === "error" && (
                               <>
                                <div className="w-6 h-6 bg-red-100 rounded-full flex items-center justify-center">
                                  <AlertCircle className="w-4 h-4 text-red-600" />
                                </div>
                                <Button variant="ghost" size="sm" onClick={() => removeFile(uploadFile.id)} disabled={isImporting}>
                                  <X className="w-4 h-4" />
                                </Button>
                               </>
                            )}
                            {(uploadFile.status === "pending" || uploadFile.status === "canceled") && (
                              <Button variant="ghost" size="sm" onClick={() => removeFile(uploadFile.id)} disabled={isProcessing || isImporting}>
                                <X className="w-4 h-4" />
                              </Button>
                            )}
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  )
                })}
              </div>

              {(completedCount > 0 || errorCount > 0) && !isProcessing && (
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h4 className="font-medium text-blue-900 mb-2">处理结果</h4>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div className="flex items-center space-x-2">
                      <Check className="w-4 h-4 text-green-600" />
                      <span className="text-green-700">成功处理：{completedCount} 个文件</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <AlertCircle className="w-4 h-4 text-red-600" />
                      <span className="text-red-700">处理失败：{errorCount} 个文件</span>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        <div className="p-6 border-t border-gray-200">
          <div className="flex justify-end space-x-3">
            <Button variant="outline" onClick={onClose} disabled={isImporting}>
              取消
            </Button>
            <Button onClick={handleBatchImport} disabled={isProcessing || isImporting || completedCount === 0}>
              {isImporting && <Sparkles className="w-4 h-4 mr-2 animate-spin" />}
              {isImporting ? "正在导入..." : `导入 ${completedCount > 0 ? `${completedCount} ` : ''}个岗位`}
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}
