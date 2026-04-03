import { useCallback } from 'react'
import { useAppContext } from '../context/AppContext'
import * as api from '../api/documents'

export default function ExportButton() {
  const { state, dispatch } = useAppContext()

  const handleExport = useCallback(async (format: 'pdf' | 'docx') => {
    if (!state.session) {
      dispatch({ type: 'SET_ERROR', payload: '没有可导出的文档' })
      return
    }
    dispatch({ type: 'SET_PROCESSING', payload: true })
    try {
      const blob = await api.exportDocument(state.session.id, format)
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `filled_document.${format}`
      a.click()
      URL.revokeObjectURL(url)
    } catch (e: any) {
      dispatch({ type: 'SET_ERROR', payload: e.message || '导出失败' })
    } finally {
      dispatch({ type: 'SET_PROCESSING', payload: false })
    }
  }, [state.session, dispatch])

  if (!state.aiResult) return null

  return (
    <div className="flex gap-2 mt-4">
      <button
        onClick={() => handleExport('pdf')}
        disabled={state.isProcessing}
        className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 disabled:bg-gray-400 transition-colors"
      >
        导出 PDF
      </button>
      <button
        onClick={() => handleExport('docx')}
        disabled={state.isProcessing}
        className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 transition-colors"
      >
        导出 Word
      </button>
    </div>
  )
}
