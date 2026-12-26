import { useEffect, useState } from 'react'
import { investigationApi } from '../api/client'

export default function Timeline() {
  const [queries, setQueries] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    investigationApi.list().then(({ data }) => {
      setQueries(data)
      setLoading(false)
    })
  }, [])

  return (
    <div>
      <div className="page-title">Investigation timeline</div>
      <div className="page-subtitle">All searches performed, newest first.</div>

      {loading && <div className="muted">Loading…</div>}

      {!loading && queries.length === 0 && (
        <div className="empty-state">No investigations yet. Run a search to see it here.</div>
      )}

      {!loading && queries.length > 0 && (
        <div className="timeline-track">
          {queries.map((q) => (
            <div className="timeline-entry" key={q.query_id}>
              <div className="timeline-time">{new Date(q.created_at).toLocaleString()}</div>
              <div style={{ marginTop: 2 }}>
                <span className="mono">{q.identifier_value}</span>{' '}
                <span className="muted">({q.identifier_type})</span>
              </div>
              <div className="muted" style={{ fontSize: 12, marginTop: 2 }}>
                modules: {q.modules_selected.join(', ')} · <span className={`status-badge ${q.status === 'complete' ? 'success' : q.status === 'failed' ? 'error' : 'pending'}`}>{q.status}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
