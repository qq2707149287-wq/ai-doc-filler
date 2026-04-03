import api from './client'
import type { Template, Session, FieldData, ApiResponse, TemplateFieldInput, TemplateField } from '../types'

export async function uploadDocument(file: File): Promise<{ session_id: number; extracted_text: string }> {
  const formData = new FormData()
  formData.append('file', file)
  const res = await api.post<ApiResponse<{ session_id: number; extracted_text: string }>>('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return res.data.data
}

export async function submitText(text: string, template_id?: number): Promise<{ session_id: number; extracted_text: string }> {
  const res = await api.post<ApiResponse<{ session_id: number; extracted_text: string }>>('/documents/text', { text, template_id })
  return res.data.data
}

export async function analyzeDocument(session_id: number, template_id: number, text: string): Promise<{ session_id: number; fields: FieldData[] }> {
  const res = await api.post<ApiResponse<{ session_id: number; fields: FieldData[] }>>('/documents/analyze', { session_id, template_id, text })
  return res.data.data
}

export async function getSession(session_id: number): Promise<Session> {
  const res = await api.get<ApiResponse<Session>>(`/documents/${session_id}`)
  return res.data.data
}

export async function exportDocument(session_id: number, format: 'pdf' | 'docx'): Promise<Blob> {
  const res = await api.post(`/export/${session_id}`, { format }, { responseType: 'blob' })
  return res.data
}

export async function listTemplates(): Promise<Template[]> {
  const res = await api.get<ApiResponse<Template[]>>('/templates')
  return res.data.data
}

export async function createTemplate(data: { name: string; description?: string; fields: TemplateFieldInput[] }): Promise<Template> {
  const res = await api.post<ApiResponse<Template>>('/templates', data)
  return res.data.data
}

export async function getTemplate(id: number): Promise<Template> {
  const res = await api.get<ApiResponse<Template>>(`/templates/${id}`)
  return res.data.data
}

export async function updateTemplate(id: number, data: { name?: string; description?: string }): Promise<Template> {
  const res = await api.put<ApiResponse<Template>>(`/templates/${id}`, data)
  return res.data.data
}

export async function deleteTemplate(id: number): Promise<void> {
  await api.delete(`/templates/${id}`)
}

export async function addField(template_id: number, field: TemplateFieldInput): Promise<TemplateField> {
  const res = await api.post<ApiResponse<TemplateField>>(`/templates/${template_id}/fields`, field)
  return res.data.data
}

export async function updateField(template_id: number, field_id: number, field: TemplateFieldInput): Promise<TemplateField> {
  const res = await api.put<ApiResponse<TemplateField>>(`/templates/${template_id}/fields/${field_id}`, field)
  return res.data.data
}

export async function deleteField(template_id: number, field_id: number): Promise<void> {
  await api.delete(`/templates/${template_id}/fields/${field_id}`)
}
