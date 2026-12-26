import { useEffect, useState } from 'react'
import { investigationApi } from '../api/client'

function riskColor(score) {
  if (score >= 60) return 'var(--error)'
  if (score >= 30) return 'var(--warn)'
  return 'var(--success)'
}

export default function Risk() {
  const [queries, setQueries] = useState([])
  const [reports, setReports] = useState({})
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    async function load() {
      const { data } = await investigationApi.list()
      setQueries(data)
      const completed = data.filter((q) => q.status === 'complete')
      const entries = await Promise.all(
        completed.map(async (q) => {
          const { data: full } = await investigationApi.get(q.query_id)
          return [q.query_id, full]
        })
      )
      setReports(Object.fromEntries(entries))
      setLoading(false)
    }
    load()
  }, [])

  if (loading) return <div className="muted">Loading…</div>

  const withRisk = queries.filter((q) => reports[q.query_id]?.risk)

  return (
    <div>
      <div className="page-title">Risk profile</div>
      <div className="page-subtitle">Risk scores calculated from investigation findings.</div>

      {withRisk.length === 0 && (
        <div className="empty-state">No completed investigations with risk data yet.</div>
      )}

      <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
        {withRisk.map((q) => {
          const full = reports[q.query_id]
          const risk = full.risk
          return (
            <div className="card" key={q.query_id}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
                <span className="mono">{q.identifier_value}</span>
                <span style={{ fontWeight: 600, color: riskColor(risk.risk_score) }}>{risk.risk_score} / 100</span>
              </div>
              <div className="risk-gauge">
                <div className="risk-gauge-fill" style={{ width: `${risk.risk_score}%`, background: riskColor(risk.risk_score) }} />
              </div>
              {risk.key_findings?.findings?.length > 0 && (
                <ul style={{ marginTop: 10, paddingLeft: 18, fontSize: 12 }} className="muted">
                  {risk.key_findings.findings.map((f, i) => (
                    <li key={i}>{f.finding} <span className="mono">[{f.severity}]</span></li>
                  ))}
                </ul>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
