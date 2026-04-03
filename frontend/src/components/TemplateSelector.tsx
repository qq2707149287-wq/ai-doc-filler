import { useEffect, useState } from 'react'
import { useAppContext } from '../context/AppContext'
import * as api from '../api/documents'

export default function TemplateSelector() {
  const { state, dispatch } = useAppContext()
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.listTemplates()
      .then((templates) => {
        dispatch({ type: 'SET_TEMPLATES', payload: templates })
      })
      .catch(() => dispatch({ type: 'SET_TEMPLATES', payload: [] }))
      .finally(() => setLoading(false))
  }, [dispatch])

  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">选择模板（可选）</label>
      <select
        className="w-full p-2 border rounded-lg"
        value={state.selectedTemplate?.id ?? ''}
        onChange={(e) => {
          const t = state.templates.find((t) => t.id === Number(e.target.value)) ?? null
          dispatch({ type: 'SET_TEMPLATE', payload: t })
        }}
      >
        <option value="">-- 不使用模板 --</option>
        {state.templates.map((t) => (
          <option key={t.id} value={t.id}>{t.name} ({t.field_count} 个字段)</option>
        ))}
      </select>
      {loading && <p className="text-xs text-gray-400 mt-1">加载中...</p>}
    </div>
  )
}
