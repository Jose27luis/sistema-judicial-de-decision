import React, { useState, useEffect } from 'react';
import Login from './pages/Login';
import Sidebar from './components/Sidebar';
import NotificationBell from './components/NotificationBell';
import Profile from './pages/Profile';
import RequestForm from './pages/RequestForm';
import AdminUsers from './pages/AdminUsers';
import AdminDashboard from './pages/AdminDashboard';
import AdminCases from './pages/AdminCases';
import AdminRequests from './pages/AdminRequests';
import JudgeCases from './pages/JudgeCases';
import JudgeSentences from './pages/JudgeSentences';
import PsychologicalEvaluation from './pages/PsychologicalEvaluation';
import LawyerCases from './pages/LawyerCases';
import LawyerDocuments from './pages/LawyerDocuments';
import MyRequests from './pages/MyRequests';
import AssistantConsultation from './pages/AssistantConsultation';
import './styles/App.css';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentPage, setCurrentPage] = useState('dashboard');

  useEffect(() => {
    // Verificar si hay un usuario guardado en localStorage
    const savedUser = localStorage.getItem('user');
    if (savedUser) {
      setUser(JSON.parse(savedUser));
    }
    setLoading(false);
  }, []);

  const handleLoginSuccess = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setUser(null);
  };

  const handleUpdateUser = (updatedUser) => {
    setUser(updatedUser);
  };

  const handleNavigate = (page) => {
    setCurrentPage(page);
  };

  const renderPage = () => {
    switch (currentPage) {
      case 'dashboard':
        // Dashboard específico para administrador
        if (user.role === 'admin') {
          return <AdminDashboard user={user} onNavigate={handleNavigate} />;
        }
        // Dashboard genérico para otros usuarios
        return (
          <div className="dashboard-container">
            <h2>Bienvenido al Sistema Experto Legal</h2>
            <div className="welcome-card">
              <p><strong>Usuario:</strong> {user.username}</p>
              <p><strong>Rol:</strong> {user.role}</p>
              <p><strong>Email:</strong> {user.email}</p>
              <p><strong>Nombre:</strong> {user.full_name || 'No especificado'}</p>
            </div>
          </div>
        );
      case 'profile':
        return <Profile user={user} onUpdateUser={handleUpdateUser} />;
      case 'solicitudes':
        return <RequestForm user={user} />;
      case 'mis-solicitudes':
        return <MyRequests />;
      case 'usuarios':
        return <AdminUsers />;
      case 'ver-solicitudes':
        return <AdminRequests />;
      case 'casos':
        // Interfaz específica para jueces
        if (user.role === 'juez') {
          return <JudgeCases user={user} />;
        }
        // Interfaz para admin
        if (user.role === 'admin') {
          return <AdminCases />;
        }
        // Interfaz para abogados
        if (user.role === 'abogado') {
          return <LawyerCases user={user} />;
        }
        return (
          <div className="dashboard-container">
            <h2>Mis Casos</h2>
            <p>Módulo en desarrollo...</p>
          </div>
        );
      case 'sentencias':
        return <JudgeSentences user={user} />;
      case 'evaluaciones':
        return <PsychologicalEvaluation user={user} />;
      case 'documentos':
        if (user.role === 'abogado') {
          return <LawyerDocuments user={user} />;
        }
        return (
          <div className="dashboard-container">
            <h2>Documentos</h2>
            <p>Acceso de solo lectura en desarrollo...</p>
          </div>
        );
      case 'consultas':
        return <AssistantConsultation />;
      default:
        return (
          <div className="dashboard-container">
            <h2>Página no encontrada</h2>
          </div>
        );
    }
  };

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="spinner"></div>
        <p>Cargando...</p>
      </div>
    );
  }

  if (!user) {
    return <Login onLoginSuccess={handleLoginSuccess} />;
  }

  return (
    <div className="app">
      <Sidebar user={user} currentPage={currentPage} onNavigate={handleNavigate} />

      <div className="app-content">
        <header className="app-header">
          <div className="header-content">
            <div className="header-left">
              <svg width="32" height="32" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M32 8L8 20V32C8 45.255 17.163 57.213 32 60C46.837 57.213 56 45.255 56 32V20L32 8Z" stroke="url(#gradient-header)" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
                <path d="M32 24V40M24 32H40" stroke="url(#gradient-header)" strokeWidth="3" strokeLinecap="round"/>
                <defs>
                  <linearGradient id="gradient-header" x1="8" y1="8" x2="56" y2="60" gradientUnits="userSpaceOnUse">
                    <stop stopColor="#a78bfa"/>
                    <stop offset="1" stopColor="#60a5fa"/>
                  </linearGradient>
                </defs>
              </svg>
              <h1>Sistema Experto Legal</h1>
            </div>
            <div className="header-right">
              <NotificationBell user={user} />
              <button onClick={handleLogout} className="logout-button">
                Cerrar Sesión
              </button>
            </div>
          </div>
        </header>

        <main className="app-main">
          {renderPage()}
        </main>
      </div>
    </div>
  );
}

export default App;
