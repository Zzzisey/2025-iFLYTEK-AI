"use client"

import React, { useState, useMemo } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { X, Search, ArrowLeft } from "lucide-react"

interface Notification {
  id: number
  title: string
  content: string
  read: boolean
  timestamp: string
}

const mockNotifications: Notification[] = [
  {
    id: 1,
    title: "欢迎使用校招教练！",
    content: "这是您的第一条通知。在这里，您将收到关于岗位申请状态、面试提醒和系统更新的重要信息。祝您求职顺利！",
    read: false,
    timestamp: "2023-10-27T10:00:00Z",
  },
  {
    id: 2,
    title: "您的简历已更新",
    content: "您上传的新简历 '软件工程师-最新版.pdf' 已成功处理。现在您可以在申请岗位时使用这份新简历了。",
    read: true,
    timestamp: "2023-10-26T15:30:00Z",
  },
  {
    id: 3,
    title: "面试提醒：字节跳动 - 后端开发",
    content: "提醒：您与字节跳动的后端开发岗位面试安排在明天下午 2:00。请提前准备，检查您的设备和网络连接。",
    read: false,
    timestamp: "2023-10-25T18:00:00Z",
  },
    {
    id: 4,
    title: "系统更新 v1.2.0",
    content: "我们刚刚发布了系统更新 v1.2.0，带来了全新的智能分析功能和性能优化。快来体验吧！",
    read: true,
    timestamp: "2023-10-24T09:00:00Z",
  },
]

interface NotificationCenterProps {
  onClose: () => void
}

export function NotificationCenter({ onClose }: NotificationCenterProps) {
  const [searchTerm, setSearchTerm] = useState("")
  const [selectedNotification, setSelectedNotification] = useState<Notification | null>(null)
  const [notifications, setNotifications] = useState<Notification[]>(mockNotifications)

  const filteredNotifications = useMemo(() => {
    return notifications.filter((notification) =>
      notification.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
      notification.content.toLowerCase().includes(searchTerm.toLowerCase())
    )
  }, [searchTerm, notifications])

  const handleSelectNotification = (notification: Notification) => {
    setSelectedNotification(notification)
    setNotifications(
      notifications.map((n) =>
        n.id === notification.id ? { ...n, read: true } : n
      )
    )
  }

  if (selectedNotification) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg shadow-xl w-full max-w-2xl max-h-[90vh] flex flex-col">
          <div className="p-4 border-b flex items-center justify-between">
            <Button variant="ghost" size="icon" onClick={() => setSelectedNotification(null)}>
              <ArrowLeft className="w-5 h-5" />
            </Button>
            <h2 className="text-lg font-semibold">通知详情</h2>
            <Button variant="ghost" size="icon" onClick={onClose}>
              <X className="w-5 h-5" />
            </Button>
          </div>
          <div className="p-6 overflow-y-auto">
            <h3 className="text-xl font-bold mb-4">{selectedNotification.title}</h3>
            <p className="text-gray-500 text-sm mb-4">
              {new Date(selectedNotification.timestamp).toLocaleString()}
            </p>
            <div className="prose max-w-none">
              <p>{selectedNotification.content}</p>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-2xl max-h-[90vh] flex flex-col">
        <div className="p-4 border-b flex items-center justify-between">
          <h2 className="text-lg font-semibold">通知中心</h2>
          <Button variant="ghost" size="icon" onClick={onClose}>
            <X className="w-5 h-5" />
          </Button>
        </div>
        <div className="p-4 border-b">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <Input
              placeholder="搜索通知..."
              className="pl-10"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
          </div>
        </div>
        <div className="flex-1 overflow-y-auto">
          {filteredNotifications.length > 0 ? (
            <ul>
              {filteredNotifications.map((notification) => (
                <li
                  key={notification.id}
                  className="border-b p-4 hover:bg-gray-50 cursor-pointer"
                  onClick={() => handleSelectNotification(notification)}
                >
                  <div className="flex justify-between items-start">
                    <h3 className={`font-semibold ${!notification.read ? 'text-gray-900' : 'text-gray-500'}`}>
                      {notification.title}
                    </h3>
                    {!notification.read && (
                      <span className="w-2 h-2 bg-blue-500 rounded-full mt-1.5"></span>
                    )}
                  </div>
                  <p className="text-sm text-gray-500 mt-1 truncate">
                    {notification.content}
                  </p>
                </li>
              ))}
            </ul>
          ) : (
            <div className="text-center p-8">
              <p className="text-gray-500">没有新的通知</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
