import { useEffect, useState } from 'react'
import { auditApi } from '../api/client'

export default function AuditLog() {
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    auditApi.list()
      .then(({ data }) => setLogs(data))
      .catch((err) => setError(err.response?.data?.detail || 'Failed to load audit log'))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div>
      <div className="page-title">Audit log</div>
      <div className="page-subtitle">Permanent record of every search performed. Supervisor access only.</div>

      {loading && <div className="muted">Loading…</div>}
      {error && <div className="error-msg">{error}</div>}

      {!loading && !error && (
        <div className="card">
          <table>
            <thead>
              <tr><th>Timestamp</th><th>Investigator</th><th>Action</th><th>Query ID</th></tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={log.log_id}>
                  <td className="mono muted">{new Date(log.timestamp).toLocaleString()}</td>
                  <td className="mono">{log.username}</td>
                  <td>{log.action}</td>
                  <td className="mono muted" style={{ fontSize: 11 }}>{log.query_id || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {logs.length === 0 && <div className="empty-state">No audit entries yet.</div>}
        </div>
      )}
    </div>
  )
}
