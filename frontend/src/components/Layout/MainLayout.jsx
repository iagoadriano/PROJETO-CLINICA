import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import './MainLayout.css';

function MainLayout({ children }) {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const { user, tenant, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const toggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  return (
    <div className="main-layout">
      {/* Header */}
      <header className="header">
        <div className="header-left">
          <button className="menu-toggle" onClick={toggleSidebar}>
            {sidebarOpen ? '✕' : '☰'}
          </button>
          <h1 className="app-title">E-Digital</h1>
        </div>
        <div className="header-right">
          <div className="tenant-info">
            {tenant && <span className="tenant-name">{tenant.name || 'Clínica'}</span>}
          </div>
          <div className="user-menu">
            <span className="user-name">{user?.name || 'Usuário'}</span>
            <div className="user-dropdown">
              <button onClick={() => navigate('/profile')}>Perfil</button>
              <button onClick={handleLogout}>Sair</button>
            </div>
          </div>
        </div>
      </header>

      <div className="content-container">
        {/* Sidebar */}
        <aside className={`sidebar ${sidebarOpen ? 'open' : 'closed'}`}>
          <nav className="sidebar-nav">
            <ul>
              <li>
                <Link to="/" className="nav-link">
                  <span className="nav-icon">📊</span>
                  <span className="nav-text">Dashboard</span>
                </Link>
              </li>
              <li>
                <Link to="/scheduling" className="nav-link">
                  <span className="nav-icon">📅</span>
                  <span className="nav-text">Agendamento</span>
                </Link>
              </li>
              <li>
                <Link to="/patients" className="nav-link">
                  <span className="nav-icon">👤</span>
                  <span className="nav-text">Pacientes</span>
                </Link>
              </li>
              <li>
                <Link to="/ehr" className="nav-link">
                  <span className="nav-icon">📝</span>
                  <span className="nav-text">Prontuário</span>
                </Link>
              </li>
              <li>
                <Link to="/reports" className="nav-link">
                  <span className="nav-icon">📈</span>
                  <span className="nav-text">Relatórios</span>
                </Link>
              </li>
              <li>
                <Link to="/settings" className="nav-link">
                  <span className="nav-icon">⚙️</span>
                  <span className="nav-text">Configurações</span>
                </Link>
              </li>
            </ul>
          </nav>
        </aside>

        {/* Main Content */}
        <main className="main-content">
          {children}
        </main>
      </div>
    </div>
  );
}

export default MainLayout;
