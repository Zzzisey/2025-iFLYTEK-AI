"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Folder, FolderPlus, Archive, MoreHorizontal, Search } from "lucide-react"
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu"
import type { JobFolder } from "@/types/job"

interface SidebarProps {
  folders: JobFolder[]
  selectedFolder: string | null
  onSelectFolder: (folderId: string | null) => void
  onFolderDragStart?: (folder: JobFolder) => void
  onCreateFolder?: (folder: JobFolder) => void
}

export function Sidebar({ folders, selectedFolder, onSelectFolder, onFolderDragStart, onCreateFolder }: SidebarProps) {
  const [searchTerm, setSearchTerm] = useState("")
  const [showInput, setShowInput] = useState(false)
  const [newFolderName, setNewFolderName] = useState("")

  const filteredFolders = folders.filter((folder) => folder.name.toLowerCase().includes(searchTerm.toLowerCase()))

  const handleDragStart = (e: React.DragEvent, folder: JobFolder) => {
    e.dataTransfer.effectAllowed = "move"
    e.dataTransfer.setData("text/plain", `folder-${folder.id}`)
    if (onFolderDragStart) {
      onFolderDragStart(folder)
    }
  }

  const handleCreateFolder = () => {
    if (!newFolderName.trim()) return
    const newFolder: JobFolder = {
      id: Date.now().toString(),
      name: newFolderName.trim(),
      jobCount: 0,
      averageSalary: "-",
      status: "active",
      createdAt: new Date(),
    }
    if (onCreateFolder) onCreateFolder(newFolder)
    setShowInput(false)
    setNewFolderName("")
  }

  return (
    <div className="w-full h-full bg-white border-r border-gray-200 flex flex-col">
      {/* 头部 */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between mb-4">
          {showInput ? (
            <div className="flex w-full space-x-2">
              <input
                className="flex-1 border rounded px-2 py-1 text-sm"
                placeholder="输入文件夹名称"
                value={newFolderName}
                onChange={e => setNewFolderName(e.target.value)}
                onKeyDown={e => { if (e.key === 'Enter') handleCreateFolder() }}
                autoFocus
              />
              <Button size="sm" onClick={handleCreateFolder}>确定</Button>
              <Button size="sm" variant="ghost" onClick={() => { setShowInput(false); setNewFolderName("") }}>取消</Button>
            </div>
          ) : (
            <Button size="sm" variant="outline" className="w-full" onClick={() => setShowInput(true)}>
              <FolderPlus className="w-4 h-4 mr-2" />
              新建文件夹
            </Button>
          )}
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
          {filteredFolders.map((folder) => (
            <div
              key={folder.id}
              className={`group flex items-center justify-between p-3 rounded-lg cursor-pointer transition-colors ${
                selectedFolder === folder.id ? "bg-blue-50 border border-blue-200" : "hover:bg-gray-50"
              }`}
              onClick={() => onSelectFolder(folder.id)}
              draggable
              onDragStart={(e) => handleDragStart(e, folder)}
            >
              <div className="flex items-center space-x-3 flex-1 min-w-0">
                <div className="flex-shrink-0">
                  {folder.status === "archived" ? (
                    <Archive className="w-5 h-5 text-gray-400" />
                  ) : (
                    <Folder className="w-5 h-5 text-blue-500" />
                  )}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">{folder.name}</p>
                  <div className="flex items-center space-x-2 mt-1">
                    <Badge variant="secondary" className="text-xs">
                      {folder.jobCount} 个岗位
                    </Badge>
                    <span className="text-xs text-gray-500">{folder.averageSalary}</span>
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
                  <DropdownMenuItem>重命名</DropdownMenuItem>
                  <DropdownMenuItem>归档</DropdownMenuItem>
                  <DropdownMenuItem className="text-red-600">删除</DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
