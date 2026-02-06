import { apiFetch } from './http'

export type FilterValue = 'all' | 'active' | 'completed'
export type DeleteMode = 'completed' | 'all'

export type Todo = {
  id: number
  title: string
  completed: boolean
  createdAt: string
  updatedAt: string
}

type TodoListResponse = { items: Todo[] }
type DeleteResult = { deleted: number }

const API_BASE = import.meta.env.VITE_API_BASE_URL
  ? String(import.meta.env.VITE_API_BASE_URL).replace(/\/+$/, '')
  : ''

function url(path: string) {
  // 支持两种运行方式：
  // 1) Vite dev server proxy（默认）：API_BASE 为空，直接请求 /api/...
  // 2) 显式配置 VITE_API_BASE_URL=http://localhost:8000
  return `${API_BASE}${path}`
}

export function listTodos(filter: FilterValue): Promise<TodoListResponse> {
  const qs = new URLSearchParams({ filter })
  return apiFetch(url(`/api/todos?${qs.toString()}`))
}

export function createTodo(title: string): Promise<Todo> {
  return apiFetch(url('/api/todos'), {
    method: 'POST',
    body: JSON.stringify({ title }),
  })
}

export function patchTodoCompleted(id: number, completed: boolean): Promise<Todo> {
  return apiFetch(url(`/api/todos/${id}`), {
    method: 'PATCH',
    body: JSON.stringify({ completed }),
  })
}

export function deleteTodo(id: number): Promise<void> {
  return apiFetch(url(`/api/todos/${id}`), { method: 'DELETE' })
}

export function deleteMany(mode: DeleteMode): Promise<DeleteResult> {
  const qs = new URLSearchParams({ mode })
  return apiFetch(url(`/api/todos?${qs.toString()}`), { method: 'DELETE' })
}

