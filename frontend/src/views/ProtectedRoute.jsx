import { Navigate } from 'react-router-dom'
import { useAuth } from '../AuthContext'

export default function ProtectedRoute({ children, requireSupervisor = false }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  if (requireSupervisor && user.role !== 'supervisor') return <Navigate to="/search" replace />
  return children
}
