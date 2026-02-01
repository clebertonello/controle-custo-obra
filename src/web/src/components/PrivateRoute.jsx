import { Navigate } from 'react-router-dom'
import { authService } from '../services/authService'

export function PrivateRoute({ children }) {
  return authService.isAuthenticated() ? children : <Navigate to="/login" />
}