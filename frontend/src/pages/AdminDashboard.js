import React, { useState, useEffect } from 'react';
import '../styles/AdminDashboard.css';

const AdminDashboard = ({ user, onNavigate }) => {
  const [stats, setStats] = useState({
    totalUsers: 0,
    activeUsers: 0,
    suspendedUsers: 0,
    totalRequests: 0,
    pendingRequests: 0,
    usersByRole: {
      admin: 0,
      juez: 0,
      abogado: 0,
      asistente: 0
    }
  });
  const [loading, setLoading] = useState(true);
  const [recentUsers, setRecentUsers] = useState([]);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const token = localStorage.getItem('token');

      // Obtener usuarios
      const usersResponse = await fetch(`${process.env.REACT_APP_API_URL}/users/`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const users = await usersResponse.json();

      // Obtener solicitudes
      const requestsResponse = await fetch(`${process.env.REACT_APP_API_URL}/requests/all`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const requests = await requestsResponse.json();

      // Calcular estadísticas
      const activeUsers = users.filter(u => u.is_active).length;
      const suspendedUsers = users.filter(u => !u.is_active).length;
      const pendingRequests = requests.filter(r => r.status === 'pendiente').length;

      const usersByRole = {
        admin: users.filter(u => u.role === 'admin').length,
        juez: users.filter(u => u.role === 'juez').length,
        abogado: users.filter(u => u.role === 'abogado').length,
        asistente: users.filter(u => u.role === 'asistente').length,
      };

      // Usuarios más recientes
      const recent = users
        .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
        .slice(0, 5);

      setStats({
        totalUsers: users.length,
        activeUsers,
        suspendedUsers,
        totalRequests: requests.length,
        pendingRequests,
        usersByRole
      });

      setRecentUsers(recent);
    } catch (error) {
      console.error('Error al cargar datos del dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="admin-dashboard-container">
        <div className="loading">Cargando estadísticas...</div>
      </div>
    );
  }

  return (
    <div className="admin-dashboard-container">
      <div className="dashboard-header">
        <h2>Dashboard Administrativo</h2>
        <p className="welcome-text">Bienvenido, {user.full_name || user.username}</p>
      </div>

      {/* Tarjetas de estadísticas principales */}
      <div className="stats-grid">
        <div className="stat-card stat-primary" onClick={() => onNavigate('usuarios')}>
          <div className="stat-icon">
            <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
              <circle cx="9" cy="7" r="4"/>
              <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
              <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
            </svg>
          </div>
          <div className="stat-content">
            <h3>Total Usuarios</h3>
            <p className="stat-number">{stats.totalUsers}</p>
            <span className="stat-label">Registrados en el sistema</span>
          </div>
        </div>

        <div className="stat-card stat-success" onClick={() => onNavigate('usuarios')}>
          <div className="stat-icon">
            <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
              <polyline points="22 4 12 14.01 9 11.01"/>
            </svg>
          </div>
          <div className="stat-content">
            <h3>Usuarios Activos</h3>
            <p className="stat-number">{stats.activeUsers}</p>
            <span className="stat-label">Con acceso al sistema</span>
          </div>
        </div>

        <div className="stat-card stat-warning" onClick={() => onNavigate('usuarios')}>
          <div className="stat-icon">
            <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="12" cy="12" r="10"/>
              <line x1="15" y1="9" x2="9" y2="15"/>
              <line x1="9" y1="9" x2="15" y2="15"/>
            </svg>
          </div>
          <div className="stat-content">
            <h3>Usuarios Suspendidos</h3>
            <p className="stat-number">{stats.suspendedUsers}</p>
            <span className="stat-label">Sin acceso temporal</span>
          </div>
        </div>

        <div className="stat-card stat-info" onClick={() => onNavigate('ver-solicitudes')}>
          <div className="stat-icon">
            <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/>
              <path d="M5.45 5.11L2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>
            </svg>
          </div>
          <div className="stat-content">
            <h3>Solicitudes Pendientes</h3>
            <p className="stat-number">{stats.pendingRequests}</p>
            <span className="stat-label">De {stats.totalRequests} totales</span>
          </div>
        </div>
      </div>

      {/* Distribución por roles */}
      <div className="content-grid">
        <div className="dashboard-card">
          <h3>Distribución por Roles</h3>
          <div className="roles-distribution">
            <div className="role-item">
              <div className="role-info">
                <span className="role-name">Administradores</span>
                <span className="role-count">{stats.usersByRole.admin}</span>
              </div>
              <div className="role-bar">
                <div
                  className="role-bar-fill role-admin"
                  style={{ width: `${(stats.usersByRole.admin / stats.totalUsers) * 100}%` }}
                ></div>
              </div>
            </div>

            <div className="role-item">
              <div className="role-info">
                <span className="role-name">Jueces</span>
                <span className="role-count">{stats.usersByRole.juez}</span>
              </div>
              <div className="role-bar">
                <div
                  className="role-bar-fill role-juez"
                  style={{ width: `${(stats.usersByRole.juez / stats.totalUsers) * 100}%` }}
                ></div>
              </div>
            </div>

            <div className="role-item">
              <div className="role-info">
                <span className="role-name">Abogados</span>
                <span className="role-count">{stats.usersByRole.abogado}</span>
              </div>
              <div className="role-bar">
                <div
                  className="role-bar-fill role-abogado"
                  style={{ width: `${(stats.usersByRole.abogado / stats.totalUsers) * 100}%` }}
                ></div>
              </div>
            </div>

            <div className="role-item">
              <div className="role-info">
                <span className="role-name">Asistentes</span>
                <span className="role-count">{stats.usersByRole.asistente}</span>
              </div>
              <div className="role-bar">
                <div
                  className="role-bar-fill role-asistente"
                  style={{ width: `${(stats.usersByRole.asistente / stats.totalUsers) * 100}%` }}
                ></div>
              </div>
            </div>
          </div>
        </div>

        {/* Usuarios recientes */}
        <div className="dashboard-card">
          <h3>Usuarios Recientes</h3>
          <div className="recent-users-list">
            {recentUsers.length === 0 ? (
              <p className="no-data">No hay usuarios registrados</p>
            ) : (
              recentUsers.map(recentUser => (
                <div key={recentUser.id} className="recent-user-item" onClick={() => onNavigate('usuarios')}>
                  <div className="user-avatar-small">
                    {recentUser.profile_picture ? (
                      <img src={recentUser.profile_picture} alt={recentUser.username} />
                    ) : (
                      <div className="avatar-placeholder-small">
                        {(recentUser.full_name || recentUser.username).charAt(0).toUpperCase()}
                      </div>
                    )}
                  </div>
                  <div className="user-details">
                    <p className="user-name">{recentUser.full_name || recentUser.username}</p>
                    <p className="user-role-text">{recentUser.role}</p>
                  </div>
                  <span className={`status-badge-small ${recentUser.is_active ? 'active' : 'inactive'}`}>
                    {recentUser.is_active ? 'Activo' : 'Inactivo'}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Acciones rápidas */}
      <div className="quick-actions">
        <h3>Acciones Rápidas</h3>
        <div className="actions-grid">
          <button className="action-button action-primary" onClick={() => onNavigate('usuarios')}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
              <circle cx="8.5" cy="7" r="4"/>
              <line x1="20" y1="8" x2="20" y2="14"/>
              <line x1="23" y1="11" x2="17" y2="11"/>
            </svg>
            <span>Gestionar Usuarios</span>
          </button>

          <button className="action-button action-secondary" onClick={() => onNavigate('ver-solicitudes')}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/>
              <path d="M5.45 5.11L2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/>
            </svg>
            <span>Ver Solicitudes</span>
          </button>

          <button className="action-button action-tertiary" onClick={() => alert('Funcionalidad de reportes en desarrollo')}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
              <polyline points="14 2 14 8 20 8"/>
              <line x1="16" y1="13" x2="8" y2="13"/>
              <line x1="16" y1="17" x2="8" y2="17"/>
              <polyline points="10 9 9 9 8 9"/>
            </svg>
            <span>Generar Reporte</span>
          </button>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
