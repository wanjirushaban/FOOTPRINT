import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './AuthContext'
import Login from './views/Login'
import AppShell from './views/AppShell'
import Search from './views/Search'
import Timeline from './views/Timeline'
import Risk from './views/Risk'
import AuditLog from './views/AuditLog'
import ProtectedRoute from './views/ProtectedRoute'

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route
            path="/"
            element={
              <ProtectedRoute>
                <AppShell />
              </ProtectedRoute>
            }
          >
            <Route index element={<Navigate to="/search" replace />} />
            <Route path="search" element={<Search />} />
            <Route path="timeline" element={<Timeline />} />
            <Route path="risk" element={<Risk />} />
            <Route
              path="audit"
              element={
                <ProtectedRoute requireSupervisor>
                  <AuditLog />
                </ProtectedRoute>
              }
            />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
