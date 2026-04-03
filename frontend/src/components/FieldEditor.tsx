import { useAppContext } from '../context/AppContext'

export default function FieldEditor() {
  const { state, dispatch } = useAppContext()
  if (!state.aiResult || state.aiResult.length === 0) return null

  return (
    <div className="space-y-3">
      <h3 className="font-semibold text-gray-800">AI 填充结果</h3>
      {state.aiResult.map((field, index) => (
        <div key={field.field_name} className="flex items-start gap-3">
          <label className="text-sm font-medium text-gray-600 w-32 shrink-0 pt-1">
            {field.field_label}
          </label>
          <input
            type="text"
            className={`flex-1 p-2 border rounded-lg text-sm ${
              field.confidence > 0
                ? 'bg-blue-50 border-blue-200'
                : 'bg-yellow-50 border-yellow-300'
            }`}
            value={field.value}
            onChange={(e) => dispatch({ type: 'UPDATE_FIELD', payload: { index, value: e.target.value } })}
            placeholder={field.value ? '' : 'AI 未填充，请手动输入'}
          />
          {field.confidence > 0 && (
            <span className="text-xs text-gray-400 shrink-0">{Math.round(field.confidence * 100)}%</span>
          )}
        </div>
      ))}
    </div>
  )
}
