import { useCallback } from 'react'
import { useAppContext } from '../context/AppContext'
import * as api from '../api/documents'

export default function HomePage() {
  const { state, dispatch } = useAppContext()

  const handleAnalyze = useCallback(async () => {
    if (!state.session || !state.selectedTemplate) {
      dispatch({ type: 'SET_ERROR', payload: '请先上传/输入文本并选择模板' })
      return
    }
    dispatch({ type: 'SET_PROCESSING', payload: true })
    dispatch({ type: 'SET_ERROR', payload: null })
    try {
      const result = await api.analyzeDocument(state.session.id, state.selectedTemplate.id, state.extractedText)
      dispatch({ type: 'SET_AI_RESULT', payload: result.fields })
      dispatch({ type: 'SET_SESSION', payload: { ...state.session, status: 'done', result_data: result.fields } })
    } catch (e: any) {
      dispatch({ type: 'SET_ERROR', payload: e.message || 'AI 分析失败' })
    } finally {
      dispatch({ type: 'SET_PROCESSING', payload: false })
    }
  }, [state.session, state.selectedTemplate, state.extractedText, dispatch])

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm px-6 py-4 flex items-center justify-between">
        <h1 className="text-xl font-bold text-indigo-600">AI Doc Filler</h1>
        <a href="/templates" className="text-sm text-gray-600 hover:text-indigo-600">模板管理</a>
      </header>
      <main className="max-w-7xl mx-auto p-6">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* 左侧：输入区 */}
          <div className="space-y-4">
            <h2 className="text-lg font-semibold text-gray-800">文档输入</h2>
            <FileUploader />
            <div className="text-center text-gray-400 text-sm">或</div>
            <TextInput />
            <TemplateSelector />
            {state.session && !state.aiResult && (
              <button
                onClick={handleAnalyze}
                disabled={state.isProcessing || !state.selectedTemplate}
                className="w-full bg-indigo-600 text-white py-3 rounded-lg hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors font-medium"
              >
                {state.isProcessing ? 'AI 分析中...' : '开始 AI 分析'}
              </button>
            )}
            {state.isProcessing && <ProgressBar progress={50} label="AI 正在分析文档..." />}
            <ErrorAlert />
          </div>

          {/* 右侧：预览区 */}
          <div className="space-y-4">
            <h2 className="text-lg font-semibold text-gray-800">预览与导出</h2>
            {state.aiResult ? (
              <div className="bg-white rounded-lg shadow p-6 space-y-4">
                <FieldEditor />
                <ExportButton />
              </div>
            ) : (
              <div className="bg-white rounded-lg shadow p-6 text-center text-gray-400">
                <p>AI 分析结果将在此显示</p>
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  )
}

import FileUploader from '../components/FileUploader'
import TextInput from '../components/TextInput'
import TemplateSelector from '../components/TemplateSelector'
import FieldEditor from '../components/FieldEditor'
import ExportButton from '../components/ExportButton'
import ProgressBar from '../components/ProgressBar'
import ErrorAlert from '../components/ErrorAlert'
