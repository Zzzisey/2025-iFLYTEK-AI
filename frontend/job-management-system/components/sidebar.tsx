"use client"

import { useState, useRef } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Folder, FolderPlus, Archive, MoreHorizontal, Search } from "lucide-react"
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu"
import type { JobFolder } from "@/types/job"
import { createFolder as createFolderAPI, updateFolder as updateFolderAPI, deleteFolder as deleteFolderAPI, getFolders as getFoldersAPI } from "@/lib/api"
import { useRouter, usePathname, useSearchParams } from "next/navigation"

interface SidebarProps {
  folders: JobFolder[]
  selectedFolder: number | null
  onSelectFolder: (folderId: number | null) => void
  onFolderDragStart?: (folder: JobFolder) => void
  onCreateFolder?: (folder: JobFolder) => void
}

export function Sidebar({ folders, selectedFolder, onSelectFolder, onFolderDragStart, onCreateFolder }: SidebarProps) {
  const [searchTerm, setSearchTerm] = useState("")
  const [showInput, setShowInput] = useState(false)
  const [editingFolderId, setEditingFolderId] = useState<number | null>(null)
  const [editingFolderName, setEditingFolderName] = useState("")
  const [tempFolders, setTempFolders] = useState<JobFolder[]>([])
  const inputRef = useRef<HTMLInputElement>(null)
  const router = useRouter()
  const pathname = usePathname()
  const searchParams = useSearchParams()

  const filteredFolders = folders.filter((folder) => folder.folder_name.toLowerCase().includes(searchTerm.toLowerCase()))

  const handleDragStart = (e: React.DragEvent, folder: JobFolder) => {
    e.dataTransfer.effectAllowed = "move"
    e.dataTransfer.setData("text/plain", `folder-${folder.id}`)
    if (onFolderDragStart) {
      onFolderDragStart(folder)
    }
  }

  const handleAddFolder = async () => {
    // 1. 直接创建文件夹
    const created = await createFolderAPI({
      folder_name: "新建文件夹",
    });
    if (onCreateFolder) onCreateFolder(created);
    // 2. 进入重命名状态
    setEditingFolderId(created.id);
    setEditingFolderName("");
    setTimeout(() => {
      inputRef.current?.focus();
    }, 0);
  };

  const handleConfirmCreate = async (tempId: number) => {
    const name = editingFolderName.trim() || "新建文件夹"
    const created = await createFolderAPI({
      folder_name: name,
    })
    if (onCreateFolder) onCreateFolder(created)
    setTempFolders(tempFolders.filter(f => f.id !== tempId))
    setEditingFolderId(null)
    setEditingFolderName("")
  }

  const handleCancelCreate = (tempId: number) => {
    setTempFolders(tempFolders.filter(f => f.id !== tempId))
    setEditingFolderId(null)
    setEditingFolderName("")
  }

  const handleRenameSubmit = async (folder: JobFolder) => {
    const trimmed = editingFolderName.trim()
    if (!trimmed || trimmed === folder.folder_name) {
      setEditingFolderId(null)
      setEditingFolderName("")
      return
    }
    try {
      await updateFolderAPI(folder.id.toString(), { folder_name: trimmed })
      if (onCreateFolder) {
        const folders = await getFoldersAPI()
        const updated = folders.find(f => f.id === folder.id)
        if (updated) onCreateFolder(updated)
      }
    } catch (e) {
      alert("重命名失败，请稍后重试")
    }
    setEditingFolderId(null)
    setEditingFolderName("")
  }

  const handleDelete = async (folder: JobFolder) => {
    if (confirm(`确定要删除文件夹"${folder.folder_name}"吗？`)) {
      try {
        await deleteFolderAPI(folder.id.toString())
        if (onCreateFolder) {
          const folders = await getFoldersAPI()
          if (folders.length > 0) onCreateFolder(folders[0])
        }
      } catch (e) {
        alert("删除失败，请稍后重试")
      }
    }
  }

  return (
    <div className="w-full h-full bg-white border-r border-gray-200 flex flex-col">
      {/* 头部 */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between mb-4">
          <Button size="sm" variant="outline" className="w-full" onClick={handleAddFolder}>
            <FolderPlus className="w-4 h-4 mr-2" />
            新建文件夹
          </Button>
        </div>

        {/* 搜索框 */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
          <Input
            placeholder="搜索文件夹..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="pl-10"
          />
        </div>
      </div>

      {/* 文件夹列表 */}
      <div className="flex-1 overflow-y-auto">
        <div className="p-2">
          {tempFolders.map((folder) => (
            <div key={folder.id} className="flex items-center px-4 py-2">
              <Input
                ref={inputRef}
                value={editingFolderName}
                onChange={e => setEditingFolderName(e.target.value)}
                onBlur={() => handleConfirmCreate(folder.id)}
                onKeyDown={e => {
                  if (e.key === 'Enter') handleConfirmCreate(folder.id)
                  if (e.key === 'Escape') handleCancelCreate(folder.id)
                }}
                className="mr-2 h-8"
                placeholder="新建文件夹"
              />
            </div>
          ))}
          {filteredFolders.map((folder) => (
            <div
              key={folder.id}
              className={`group flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors ${
                selectedFolder === folder.id ? "bg-blue-50 border border-blue-200" : "hover:bg-gray-50"
              }`}
              onClick={() => {
                onSelectFolder(folder.id)
                const params = new URLSearchParams(searchParams.toString())
                params.set("folder", String(folder.id))
                router.push(`${pathname}?${params.toString()}`, { scroll: false })
              }}
              draggable
              onDragStart={(e) => handleDragStart(e, folder)}
            >
              <div className="flex items-center space-x-3 flex-1 min-w-0">
                <div className="flex-shrink-0">
                  <Folder className="w-5 h-5 text-blue-500" />
                </div>
                <div className="flex-1 min-w-0">
                  {editingFolderId === folder.id ? (
                    <Input
                      ref={inputRef}
                      value={editingFolderName}
                      onChange={e => setEditingFolderName(e.target.value)}
                      onBlur={() => handleRenameSubmit(folder)}
                      onKeyDown={e => {
                        if (e.key === 'Enter') handleRenameSubmit(folder)
                      }}
                      className="mr-2 h-8"
                    />
                  ) : (
                    <p className="text-sm font-medium text-gray-900 truncate" onDoubleClick={() => { setEditingFolderId(folder.id); setEditingFolderName(folder.folder_name) }}>{folder.folder_name}</p>
                  )}
                  <div className="flex items-center space-x-2 mt-1">
                    <Badge variant="secondary" className="text-xs">
                      {folder.job_num} 个岗位
                    </Badge>
                  </div>
                </div>
              </div>

              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button variant="ghost" size="sm" className="opacity-0 group-hover:opacity-100 transition-opacity">
                    <MoreHorizontal className="w-4 h-4" />
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end">
                  <DropdownMenuItem
                    onClick={() => {
                      setEditingFolderId(folder.id)
                      setEditingFolderName(folder.folder_name)
                    }}
                  >重命名</DropdownMenuItem>
                  <DropdownMenuItem
                    className="text-red-600"
                    onClick={() => handleDelete(folder)}
                  >删除</DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
