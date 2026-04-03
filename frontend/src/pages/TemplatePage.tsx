import { useState, useEffect } from 'react'
import * as api from '../api/documents'
import type { Template, TemplateFieldInput } from '../types'

export default function TemplatePage() {
  const [templates, setTemplates] = useState<Template[]>([])
  const [showForm, setShowForm] = useState(false)
  const [formName, setFormName] = useState('')
  const [formDesc, setFormDesc] = useState('')
  const [fields, setFields] = useState<TemplateFieldInput[]>([])

  useEffect(() => { loadTemplates() }, [])

  const loadTemplates = () => {
    api.listTemplates().then(setTemplates).catch(() => setTemplates([]))
  }

  const handleAddField = () => {
    setFields([...fields, { field_name: '', field_label: '', field_type: 'text', is_required: false, sort_order: fields.length }])
  }

  const handleRemoveField = (idx: number) => {
    setFields(fields.filter((_, i) => i !== idx))
  }

  const handleFieldChange = (idx: number, key: string, value: string | boolean) => {
    const newFields = [...fields]
    newFields[idx] = { ...newFields[idx], [key]: value }
    setFields(newFields)
  }

  const handleCreate = async () => {
    if (!formName.trim()) return
    await api.createTemplate({ name: formName, description: formDesc, fields })
    setFormName('')
    setFormDesc('')
    setFields([])
    setShowForm(false)
    loadTemplates()
  }

  const handleDelete = async (id: number) => {
    if (!confirm('确定删除此模板？')) return
    await api.deleteTemplate(id)
    loadTemplates()
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <a href="/" className="text-sm text-gray-600 hover:text-indigo-600">← 返回</a>
          <h1 className="text-xl font-bold text-indigo-600">模板管理</h1>
        </div>
        <button onClick={() => setShowForm(!showForm)} className="bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700">
          + 新建模板
        </button>
      </header>
      <main className="max-w-5xl mx-auto p-6">
        {showForm && (
          <div className="bg-white rounded-lg shadow p-6 mb-6 space-y-4">
            <h2 className="text-lg font-semibold">新建模板</h2>
            <input className="w-full p-2 border rounded" placeholder="模板名称" value={formName} onChange={(e) => setFormName(e.target.value)} />
            <input className="w-full p-2 border rounded" placeholder="描述（可选）" value={formDesc} onChange={(e) => setFormDesc(e.target.value)} />
            <div className="space-y-2">
              <h3 className="font-medium">字段列表</h3>
              {fields.map((f, idx) => (
                <div key={idx} className="flex gap-2 items-center">
                  <input className="p-1 border rounded text-sm w-24" placeholder="字段名(英文)" value={f.field_name} onChange={(e) => handleFieldChange(idx, 'field_name', e.target.value)} />
                  <input className="p-1 border rounded text-sm w-24" placeholder="显示名(中文)" value={f.field_label} onChange={(e) => handleFieldChange(idx, 'field_label', e.target.value)} />
                  <select className="p-1 border rounded text-sm" value={f.field_type} onChange={(e) => handleFieldChange(idx, 'field_type', e.target.value)}>
                    <option value="text">文本</option>
                    <option value="number">数字</option>
                    <option value="date">日期</option>
                    <option value="choice">选项</option>
                  </select>
                  <label className="text-sm flex items-center gap-1">
                    <input type="checkbox" checked={f.is_required} onChange={(e) => handleFieldChange(idx, 'is_required', e.target.checked)} />
                    必填
                  </label>
                  <button onClick={() => handleRemoveField(idx)} className="text-red-500 text-sm">删除</button>
                </div>
              ))}
              <button onClick={handleAddField} className="text-sm text-indigo-600 hover:text-indigo-800">+ 添加字段</button>
            </div>
            <div className="flex gap-2">
              <button onClick={handleCreate} className="bg-indigo-600 text-white px-4 py-2 rounded hover:bg-indigo-700">保存</button>
              <button onClick={() => setShowForm(false)} className="text-gray-600 px-4 py-2">取消</button>
            </div>
          </div>
        )}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {templates.map((t) => (
            <div key={t.id} className="bg-white rounded-lg shadow p-4">
              <h3 className="font-semibold text-gray-800">{t.name}</h3>
              <p className="text-sm text-gray-500 mt-1">{t.description || '无描述'}</p>
              <p className="text-xs text-gray-400 mt-2">{t.field_count} 个字段</p>
              <div className="flex gap-2 mt-3">
                <button onClick={() => handleDelete(t.id)} className="text-sm text-red-500 hover:text-red-700">删除</button>
              </div>
            </div>
          ))}
          {templates.length === 0 && (
            <p className="text-gray-400 col-span-full text-center py-8">暂无模板，点击右上角创建</p>
          )}
        </div>
      </main>
    </div>
  )
}
