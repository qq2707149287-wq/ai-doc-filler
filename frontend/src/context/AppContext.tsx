import React, { createContext, useContext, useReducer } from 'react'
import type { Template, FieldData, Session } from '../types'

interface AppState {
  currentFile: File | null
  extractedText: string
  aiResult: FieldData[] | null
  selectedTemplate: Template | null
  templates: Template[]
  session: Session | null
  isProcessing: boolean
  error: string | null
}

type Action =
  | { type: 'SET_FILE'; payload: File | null }
  | { type: 'SET_TEXT'; payload: string }
  | { type: 'SET_AI_RESULT'; payload: FieldData[] | null }
  | { type: 'SET_TEMPLATE'; payload: Template | null }
  | { type: 'SET_TEMPLATES'; payload: Template[] }
  | { type: 'SET_SESSION'; payload: Session | null }
  | { type: 'SET_PROCESSING'; payload: boolean }
  | { type: 'SET_ERROR'; payload: string | null }
  | { type: 'UPDATE_FIELD'; payload: { index: number; value: string } }
  | { type: 'RESET' }

const initialState: AppState = {
  currentFile: null,
  extractedText: '',
  aiResult: null,
  selectedTemplate: null,
  templates: [],
  session: null,
  isProcessing: false,
  error: null,
}

function reducer(state: AppState, action: Action): AppState {
  switch (action.type) {
    case 'SET_FILE': return { ...state, currentFile: action.payload }
    case 'SET_TEXT': return { ...state, extractedText: action.payload }
    case 'SET_AI_RESULT': return { ...state, aiResult: action.payload }
    case 'SET_TEMPLATE': return { ...state, selectedTemplate: action.payload }
    case 'SET_TEMPLATES': return { ...state, templates: action.payload }
    case 'SET_SESSION': return { ...state, session: action.payload }
    case 'SET_PROCESSING': return { ...state, isProcessing: action.payload }
    case 'SET_ERROR': return { ...state, error: action.payload }
    case 'UPDATE_FIELD':
      if (!state.aiResult) return state
      const newFields = [...state.aiResult]
      newFields[action.payload.index] = { ...newFields[action.payload.index], value: action.payload.value }
      return { ...state, aiResult: newFields }
    case 'RESET': return { ...initialState, templates: state.templates }
    default: return state
  }
}

const AppContext = createContext<{ state: AppState; dispatch: React.Dispatch<Action> } | null>(null)

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [state, dispatch] = useReducer(reducer, initialState)
  return <AppContext.Provider value={{ state, dispatch }}>{children}</AppContext.Provider>
}

export function useAppContext() {
  const ctx = useContext(AppContext)
  if (!ctx) throw new Error('useAppContext must be used within AppProvider')
  return ctx
}
