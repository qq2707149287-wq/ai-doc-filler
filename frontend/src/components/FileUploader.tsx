import React, { useCallback, useState } from 'react'
import { useAppContext } from '../context/AppContext'
import * as api from '../api/documents'

const ALLOWED_TYPES = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain']
const MAX_SIZE = 10 * 1024 * 1024

export default function FileUploader() {
  const { state, dispatch } = useAppContext()
  const [dragOver, setDragOver] = useState(false)

  const handleFile = useCallback(async (file: File) => {
    if (!ALLOWED_TYPES.includes(file.type) && !file.name.match(/\.(pdf|docx|txt)$/i)) {
      dispatch({ type: 'SET_ERROR', payload: '仅支持 PDF、Word(.docx)、TXT 格式' })
      return
    }
    if (file.size > MAX_SIZE) {
      dispatch({ type: 'SET_ERROR', payload: '文件大小不能超过 10MB' })
      return
    }
    dispatch({ type: 'SET_ERROR', payload: null })
    dispatch({ type: 'SET_FILE', payload: file })
    dispatch({ type: 'SET_PROCESSING', payload: true })
    try {
      const result = await api.uploadDocument(file)
      dispatch({ type: 'SET_TEXT', payload: result.extracted_text })
      dispatch({ type: 'SET_SESSION', payload: { id: result.session_id, template_id: null, status: 'pending', input_text: result.extracted_text, result_data: null, created_at: '', finished_at: null } })
    } catch (e: any) {
      dispatch({ type: 'SET_ERROR', payload: e.message || '上传失败' })
    } finally {
      dispatch({ type: 'SET_PROCESSING', payload: false })
    }
  }, [dispatch])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDragOver(false)
    if (e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0])
  }, [handleFile])

  return (
    <div
      className={`border-2 border-dashed rounded-lg p-6 text-center transition-colors ${dragOver ? 'border-indigo-500 bg-indigo-50' : 'border-gray-300'}`}
      onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
      onDragLeave={() => setDragOver(false)}
      onDrop={handleDrop}
    >
      <input
        type="file"
        accept=".pdf,.docx,.txt"
        onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
        className="hidden"
        id="file-upload"
      />
      <label htmlFor="file-upload" className="cursor-pointer text-indigo-600 hover:text-indigo-800 font-medium">
        {state.currentFile ? `已选择: ${state.currentFile.name}` : '点击选择文件 或 拖拽到此处'}
      </label>
      <p className="text-xs text-gray-500 mt-2">支持 PDF、Word(.docx)、TXT，最大 10MB</p>
    </div>
  )
}
