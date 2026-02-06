import { useEffect, useMemo, useState, type FormEvent } from 'react'
import {
  type FilterValue,
  type Todo,
  createTodo,
  deleteMany,
  deleteTodo,
  listTodos,
  patchTodoCompleted,
} from './api/todos'
import { ApiError } from './api/http'
import './App.css'

function isNonEmpty(input: string) {
  return input.trim().length > 0
}

export default function App() {
  const [newTitle, setNewTitle] = useState('')
  const [filter, setFilter] = useState<FilterValue>('all')
  const [items, setItems] = useState<Todo[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const stats = useMemo(() => {
    const total = items.length
    const completed = items.filter((t) => t.completed).length
    const active = total - completed
    return { total, active, completed }
  }, [items])

  async function refresh(nextFilter: FilterValue = filter) {
    setLoading(true)
    setError(null)
    try {
      const res = await listTodos(nextFilter)
      setItems(res.items)
    } catch (e) {
      setError(e instanceof Error ? e.message : '加载失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void refresh(filter)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filter])

  async function onAdd(e: FormEvent) {
    e.preventDefault()
    const title = newTitle.trim()
    if (!title) return

    setLoading(true)
    setError(null)
    try {
      await createTodo(title)
      setNewTitle('')
      await refresh(filter)
    } catch (e) {
      if (e instanceof ApiError && e.status === 400) {
        setError('任务内容不能为空，且长度不能超过 200。')
      } else {
        setError(e instanceof Error ? e.message : '添加失败')
      }
    } finally {
      setLoading(false)
    }
  }

  async function onToggleCompleted(todo: Todo) {
    setLoading(true)
    setError(null)
    try {
      await patchTodoCompleted(todo.id, !todo.completed)
      await refresh(filter)
    } catch (e) {
      setError(e instanceof Error ? e.message : '更新失败')
    } finally {
      setLoading(false)
    }
  }

  async function onDelete(todo: Todo) {
    setLoading(true)
    setError(null)
    try {
      await deleteTodo(todo.id)
      await refresh(filter)
    } catch (e) {
      setError(e instanceof Error ? e.message : '删除失败')
    } finally {
      setLoading(false)
    }
  }

  async function onClearCompleted() {
    setLoading(true)
    setError(null)
    try {
      await deleteMany('completed')
      await refresh(filter)
    } catch (e) {
      setError(e instanceof Error ? e.message : '清除失败')
    } finally {
      setLoading(false)
    }
  }

  async function onClearAll() {
    setLoading(true)
    setError(null)
    try {
      await deleteMany('all')
      await refresh(filter)
    } catch (e) {
      setError(e instanceof Error ? e.message : '清除失败')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <header className="header">
        <h1 className="title">待办事项</h1>
        <p className="subtitle">
          共 <strong>{stats.total}</strong> 项，未完成{' '}
          <strong>{stats.active}</strong>，已完成{' '}
          <strong>{stats.completed}</strong>
        </p>
      </header>

      <main className="card">
        <form className="addForm" onSubmit={onAdd}>
          <input
            className="input"
            value={newTitle}
            onChange={(e) => setNewTitle(e.target.value)}
            placeholder="输入新的任务…"
            maxLength={200}
            aria-label="新任务内容"
          />
          <button className="btn btnPrimary" disabled={loading || !isNonEmpty(newTitle)}>
            添加
          </button>
        </form>

        {error ? <div className="error">{error}</div> : null}

        <ol className="list" aria-busy={loading}>
          {items.map((t) => (
            <li key={t.id} className={`item ${t.completed ? 'completed' : ''}`}>
              <div className="itemMain">
                <span className="itemTitle" title={t.title}>
                  {t.title}
                </span>
              </div>
              <div className="itemActions">
                <button
                  className="btn btnGhost"
                  onClick={() => void onToggleCompleted(t)}
                  disabled={loading}
                >
                  完成
                </button>
                <button
                  className="btn btnDanger"
                  onClick={() => void onDelete(t)}
                  disabled={loading}
                >
                  删除
                </button>
              </div>
            </li>
          ))}
          {!loading && items.length === 0 ? (
            <li className="empty">暂无任务，先添加一条吧。</li>
          ) : null}
        </ol>
      </main>

      <footer className="footer">
        <div className="filters" role="tablist" aria-label="筛选条件">
          <button
            className={`chip ${filter === 'all' ? 'active' : ''}`}
            onClick={() => setFilter('all')}
            disabled={loading}
          >
            全部
          </button>
          <button
            className={`chip ${filter === 'active' ? 'active' : ''}`}
            onClick={() => setFilter('active')}
            disabled={loading}
          >
            未完成
          </button>
          <button
            className={`chip ${filter === 'completed' ? 'active' : ''}`}
            onClick={() => setFilter('completed')}
            disabled={loading}
          >
            已完成
          </button>
        </div>

        <div className="bulkActions">
          <button
            className="btn btnGhost"
            onClick={() => void onClearCompleted()}
            disabled={loading || stats.completed === 0}
          >
            清除已完成
          </button>
          <button
            className="btn btnGhost"
            onClick={() => void onClearAll()}
            disabled={loading || stats.total === 0}
          >
            清除全部
          </button>
        </div>
      </footer>
    </div>
  )
}
