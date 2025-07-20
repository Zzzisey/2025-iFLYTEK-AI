"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Briefcase, DollarSign, TrendingUp, Target } from "lucide-react"
import type { JobFolder, JobFile } from "@/types/job"

interface FolderStatsProps {
  folder: JobFolder
  jobs: JobFile[]
}

export function FolderStats({ folder, jobs }: FolderStatsProps) {
  // 计算统计数据
  const statusCounts = jobs.reduce(
    (acc, job) => {
      acc[job.status] = (acc[job.status] || 0) + 1
      return acc
    },
    {} as Record<string, number>,
  )

  const totalJobs = jobs.length;
  const totalApplied = totalJobs - (statusCounts['待投递'] || 0);

  const jobsAfterScreening = 
    (statusCounts['笔试中'] || 0) +
    (statusCounts['一面中'] || 0) +
    (statusCounts['二面中'] || 0) +
    (statusCounts['n面中'] || 0) +
    (statusCounts['offer'] || 0) +
    (statusCounts['一面挂'] || 0)+
    (statusCounts['二面挂'] || 0) +
    (statusCounts['n面挂'] || 0) +
    (statusCounts['笔试挂'] || 0) ;

  const interviewJobs = 
    (statusCounts['一面中'] || 0) +
    (statusCounts['二面中'] || 0) +
    (statusCounts['n面中'] || 0) +
    (statusCounts['offer'] || 0) +
    (statusCounts['一面挂'] || 0)+
    (statusCounts['二面挂'] || 0) +
    (statusCounts['n面挂'] || 0) ;

  // 简历通过率
  const resumePassRate = totalApplied > 0 ? (jobsAfterScreening / totalApplied) * 100 : 0;
  // 面试通过率（面试通过的概率）
  const interviewToOfferRate = interviewJobs > 0 ? ((statusCounts['二面中'] + statusCounts['offer'] + statusCounts['n面中'] || 0) / interviewJobs) * 100 : 0;

  return (
    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">总岗位数</CardTitle>
          <Briefcase className="h-4 w-4 text-muted-foreground" />
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{totalJobs}</div>
          <p className="text-xs text-muted-foreground">已投递 {totalApplied} 个</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">平均薪资</CardTitle>
          <DollarSign className="h-4 w-4 text-muted-foreground" />
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">
            {folder.averageSalaryMin && folder.averageSalaryMax
              ? `${folder.averageSalaryMin}k - ${folder.averageSalaryMax}k`
              : '--'}
          </div>
          <p className="text-xs text-muted-foreground">基于已收集数据</p>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">简历通过率</CardTitle>
          <TrendingUp className="h-4 w-4 text-muted-foreground" />
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{resumePassRate.toFixed(1)}%</div>
          <Progress value={resumePassRate} className="mt-2" />
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
          <CardTitle className="text-sm font-medium">面试通过率</CardTitle>
          <Target className="h-4 w-4 text-muted-foreground" />
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">{interviewToOfferRate.toFixed(1)}%</div>
          <Progress value={interviewToOfferRate} className="mt-2" />
        </CardContent>
      </Card>
    </div>
  )
}
