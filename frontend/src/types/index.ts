export interface TemplateField {
  id: number
  template_id: number
  field_name: string
  field_label: string
  field_type: string
  is_required: boolean
  default_value: string | null
  sort_order: number
}

export interface Template {
  id: number
  name: string
  description: string
  field_count: number
  created_at: string
  fields: TemplateField[]
}

export interface FieldData {
  field_name: string
  field_label: string
  value: string
  confidence: number
}

export interface Session {
  id: number
  template_id: number | null
  status: string
  input_text: string
  result_data: FieldData[] | null
  created_at: string
  finished_at: string | null
}

export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T
}

export interface TemplateFieldInput {
  field_name: string
  field_label: string
  field_type?: string
  is_required?: boolean
  default_value?: string | null
  sort_order?: number
}
