"use client"

interface SelectionBoxProps {
  isSelecting: boolean
  startPos: { x: number; y: number } | null
  endPos: { x: number; y: number } | null
}

export function SelectionBox({ isSelecting, startPos, endPos }: SelectionBoxProps) {
  if (!isSelecting || !startPos || !endPos) return null

  const left = Math.min(startPos.x, endPos.x)
  const top = Math.min(startPos.y, endPos.y)
  const width = Math.abs(endPos.x - startPos.x)
  const height = Math.abs(endPos.y - startPos.y)

  return (
    <div
      className="fixed border-2 border-blue-500 bg-blue-100 bg-opacity-30 pointer-events-none z-50"
      style={{
        left: `${left}px`,
        top: `${top}px`,
        width: `${width}px`,
        height: `${height}px`,
      }}
    />
  )
}
