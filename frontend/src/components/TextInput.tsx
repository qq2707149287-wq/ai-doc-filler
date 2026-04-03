import { useCallback } from 'react'
import { useAppContext } from '../context/AppContext'
import * as api from '../api/documents'

export default function TextInput() {
  const { state, dispatch } = useAppContext()

  const handleSubmit = useCallback(async () => {
    if (!state.extractedText.trim()) {
      dispatch({ type: 'SET_ERROR', payload: '请输入文本内容' })
      return
    }
    dispatch({ type: 'SET_ERROR', payload: null })
    dispatch({ type: 'SET_PROCESSING', payload: true })
    try {
      const result = await api.submitText(state.extractedText, state.selectedTemplate?.id)
      dispatch({ type: 'SET_SESSION', payload: { id: result.session_id, template_id: state.selectedTemplate?.id ?? null, status: 'pending', input_text: state.extractedText, result_data: null, created_at: '', finished_at: null } })
    } catch (e: any) {
      dispatch({ type: 'SET_ERROR', payload: e.message || '提交失败' })
    } finally {
      dispatch({ type: 'SET_PROCESSING', payload: false })
    }
  }, [state.extractedText, state.selectedTemplate, dispatch])

  return (
    <div>
      <textarea
        className="w-full h-40 p-3 border rounded-lg resize-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
        placeholder="在此粘贴文本内容（支持 10000 字以上）..."
        value={state.extractedText}
        onChange={(e) => dispatch({ type: 'SET_TEXT', payload: e.target.value })}
      />
      <button
        onClick={handleSubmit}
        disabled={state.isProcessing || !state.extractedText.trim()}
        className="mt-2 w-full bg-indigo-600 text-white py-2 rounded-lg hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
      >
        {state.isProcessing ? '处理中...' : '开始分析'}
      </button>
    </div>
  )
}
