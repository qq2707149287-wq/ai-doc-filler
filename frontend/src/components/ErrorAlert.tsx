import { useAppContext } from '../context/AppContext'

export default function ErrorAlert() {
  const { state, dispatch } = useAppContext()
  if (!state.error) return null

  return (
    <div className="bg-red-50 border border-red-200 rounded-lg p-3 flex items-center justify-between">
      <p className="text-sm text-red-700">{state.error}</p>
      <button
        onClick={() => dispatch({ type: 'SET_ERROR', payload: null })}
        className="text-red-500 hover:text-red-700 ml-2"
      >
        ✕
      </button>
    </div>
  )
}
