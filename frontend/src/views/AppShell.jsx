import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../AuthContext'

const NAV_ITEMS = [
  { path: '/search', label: 'Search', icon: '⌕' },
  { path: '/timeline', label: 'Timeline', icon: '◷' },
  { path: '/risk', label: 'Risk', icon: '⚠' },
]

export default function AppShell() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  async function handleLogout() {
    await logout()
    navigate('/login')
  }

  return (
    <div className="app-shell">
      <div className="topbar">
        <div className="brand">
          <span className="brand-mark" />
          FOOTPRINT
        </div>
        <div className="topbar-user">
          <span className="mono">{user?.username}</span>
          <span className="status-badge success">{user?.role}</span>
          <button className="logout-btn" onClick={handleLogout}>Log out</button>
        </div>
      </div>

      <div className="sidebar">
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}
          >
            <span className="nav-icon">{item.icon}</span>
            <span className="nav-label">{item.label}</span>
          </NavLink>
        ))}
        {user?.role === 'supervisor' && (
          <NavLink
            to="/audit"
            className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}
          >
            <span className="nav-icon">▤</span>
            <span className="nav-label">Audit Log</span>
          </NavLink>
        )}
      </div>

      <div className="main-content">
        <Outlet />
      </div>
    </div>
  )
}
