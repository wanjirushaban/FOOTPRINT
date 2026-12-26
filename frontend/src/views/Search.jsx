import { useState } from 'react'
import { investigationApi, reportApi } from '../api/client'

const IDENTIFIER_TYPES = [
  { value: 'email', label: 'Email address' },
  { value: 'username', label: 'Username' },
  { value: 'domain', label: 'Domain name' },
  { value: 'ip', label: 'IP address' },
]

const MODULES = [
  { value: 'breach_lookup', label: 'Breach lookup (HaveIBeenPwned)', types: ['email'] },
  { value: 'social_media', label: 'Social media presence', types: ['username'] },
  { value: 'whois', label: 'WHOIS / domain lookup', types: ['domain'] },
  { value: 'ip_geolocation', label: 'IP geolocation', types: ['ip'] },
  { value: 'github', label: 'GitHub developer activity', types: ['username', 'email'] },
]

export default function Search() {
  const [identifierValue, setIdentifierValue] = useState('')
  const [identifierType, setIdentifierType] = useState('email')
  const [selectedModules, setSelectedModules] = useState(['breach_lookup', 'github'])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [report, setReport] = useState(null)

  const applicableModules = MODULES.filter((m) => m.types.includes(identifierType))

  function toggleModule(mod) {
    setSelectedModules((prev) =>
      prev.includes(mod) ? prev.filter((m) => m !== mod) : [...prev, mod]
    )
  }

  async function handleSearch(e) {
    e.preventDefault()
    setError('')
    setReport(null)
    const applicableSelected = selectedModules.filter((m) =>
      applicableModules.some((am) => am.value === m)
    )
    if (applicableSelected.length === 0) {
      setError('Select at least one applicable module for this identifier type.')
      return
    }
    setLoading(true)
    try {
      const { data } = await investigationApi.run(identifierValue, identifierType, applicableSelected)
      setReport(data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Search failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  async function handleExport() {
    if (!report) return
    const res = await reportApi.export(report.query.query_id)
    const url = window.URL.createObjectURL(new Blob([res.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `footprint_report_${report.query.query_id}.pdf`)
    document.body.appendChild(link)
    link.click()
    link.remove()
  }

  return (
    <div>
      <div className="page-title">New investigation</div>
      <div className="page-subtitle">Enter one identifier and select which public sources to search.</div>

      <div className="card" style={{ marginBottom: 24 }}>
        <form onSubmit={handleSearch}>
          <div className="grid-2" style={{ marginBottom: 16 }}>
            <div>
              <label className="field-label">Identifier type</label>
              <select
                className="text-input"
                value={identifierType}
                onChange={(e) => setIdentifierType(e.target.value)}
              >
                {IDENTIFIER_TYPES.map((t) => (
                  <option key={t.value} value={t.value}>{t.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="field-label">Identifier value</label>
              <input
                className="text-input mono"
                value={identifierValue}
                onChange={(e) => setIdentifierValue(e.target.value)}
                placeholder={identifierType === 'email' ? 'name@example.com' : identifierType === 'ip' ? '8.8.8.8' : identifierType === 'domain' ? 'example.com' : 'username'}
                required
              />
            </div>
          </div>

          <label className="field-label">Modules to search</label>
          <div className="checkbox-group" style={{ marginBottom: 20 }}>
            {applicableModules.map((m) => (
              <label className="checkbox-row" key={m.value}>
                <input
                  type="checkbox"
                  checked={selectedModules.includes(m.value)}
                  onChange={() => toggleModule(m.value)}
                />
                {m.label}
              </label>
            ))}
            {applicableModules.length === 0 && (
              <span className="muted">No modules apply to this identifier type.</span>
            )}
          </div>

          <button className="btn-primary" disabled={loading}>
            {loading ? 'Searching public sources…' : 'Run investigation'}
          </button>
          {error && <div className="error-msg">{error}</div>}
        </form>
      </div>

      {report && (
        <>
          <div className="card" style={{ marginBottom: 20 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
              <div>
                <div style={{ fontWeight: 600 }}>Results for <span className="mono">{report.query.identifier_value}</span></div>
                <div className="muted mono" style={{ fontSize: 12 }}>query_id: {report.query.query_id}</div>
              </div>
              <button className="btn-secondary" onClick={handleExport}>Export PDF</button>
            </div>

            <table>
              <thead>
                <tr><th>Module</th><th>Status</th><th>Summary</th></tr>
              </thead>
              <tbody>
                {report.results.map((r) => (
                  <tr key={r.result_id}>
                    <td className="mono">{r.module_name}</td>
                    <td><span className={`status-badge ${r.status}`}>{r.status}</span></td>
                    <td className="mono muted" style={{ fontSize: 12 }}>
                      {r.normalised_data ? JSON.stringify(r.normalised_data).slice(0, 90) : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {report.correlations.length > 0 && (
            <div className="card" style={{ marginBottom: 20 }}>
              <div style={{ fontWeight: 600, marginBottom: 12 }}>Matched patterns across sources</div>
              {report.correlations.map((c) => (
                <div className="pattern-badge" key={c.correlation_id}>
                  {c.pattern_type}: {c.matched_value} ({c.sources_matched.join(', ')})
                </div>
              ))}
            </div>
          )}

          {report.risk && (
            <div className="card">
              <div style={{ fontWeight: 600, marginBottom: 8 }}>Risk score: {report.risk.risk_score} / 100</div>
              <div className="risk-gauge">
                <div
                  className="risk-gauge-fill"
                  style={{
                    width: `${report.risk.risk_score}%`,
                    background: report.risk.risk_score >= 60 ? 'var(--error)' : report.risk.risk_score >= 30 ? 'var(--warn)' : 'var(--success)',
                  }}
                />
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
