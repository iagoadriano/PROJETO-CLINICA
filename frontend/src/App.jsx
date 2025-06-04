import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext.jsx';
import LoginPage from './pages/LoginPage';
import DashboardPage from './pages/DashboardPage';
import SchedulingPage from './pages/SchedulingPage';
import PatientsPage from './pages/PatientsPage';
import PatientEHRPage from './pages/PatientEHRPage';

// Component to protect routes that require authentication
function ProtectedRoute({ children }) {
  const { isAuthenticated, loading } = useAuth();

  if (loading) {
    // Optional: Show a loading spinner while checking auth status
    return <div>Verificando autenticação...</div>;
  }

  return isAuthenticated ? children : <Navigate to="/login" replace />;
}

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route 
            path="/" 
            element={
              <ProtectedRoute>
                <DashboardPage /> 
              </ProtectedRoute>
            }
          />
          <Route 
            path="/scheduling" 
            element={
              <ProtectedRoute>
                <SchedulingPage />
              </ProtectedRoute>
            }
          />
          <Route 
            path="/patients" 
            element={
              <ProtectedRoute>
                <PatientsPage />
              </ProtectedRoute>
            }
          />
          <Route 
            path="/patients/:id/ehr" 
            element={
              <ProtectedRoute>
                <PatientEHRPage />
              </ProtectedRoute>
            }
          />
          
          {/* Optional: Add a 404 Not Found route */}
          <Route path="*" element={<div>Página não encontrada (404)</div>} /> 
        </Routes>
      </Router>
    </AuthProvider>
  );
}

export default App;
