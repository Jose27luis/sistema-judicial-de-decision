import React from 'react';
import '../styles/Sidebar.css';

const Sidebar = ({ user, currentPage, onNavigate }) => {
  const menuItems = {
    all: [
      { id: 'dashboard', label: 'Dashboard', icon: 'home' },
      { id: 'profile', label: 'Mi Perfil', icon: 'user' },
      { id: 'solicitudes', label: 'Enviar Solicitud', icon: 'send' },
      { id: 'mis-solicitudes', label: 'Mis Solicitudes', icon: 'list' },
    ],
    admin: [
      { id: 'usuarios', label: 'Gestión de Usuarios', icon: 'users' },
      { id: 'casos', label: 'Gestión de Casos', icon: 'briefcase' },
      { id: 'ver-solicitudes', label: 'Ver Solicitudes', icon: 'inbox' },
    ],
    juez: [
      { id: 'casos', label: 'Mis Casos', icon: 'briefcase' },
      { id: 'sentencias', label: 'Sentencias', icon: 'file-text' },
      { id: 'evaluaciones', label: 'Eval. Psicológicas', icon: 'clipboard' },
    ],
    abogado: [
      { id: 'casos', label: 'Mis Casos', icon: 'briefcase' },
      { id: 'documentos', label: 'Documentos', icon: 'folder' },
    ],
    asistente: [
      { id: 'consultas', label: 'Consultas', icon: 'search' },
      { id: 'documentos', label: 'Documentos', icon: 'book' },
    ],
  };

  const getIcon = (iconName) => {
    const icons = {
      home: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>,
      user: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>,
      send: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>,
      users: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>,
      inbox: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="22 12 16 12 14 15 10 15 8 12 2 12"/><path d="M5.45 5.11L2 12v6a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-6l-3.45-6.89A2 2 0 0 0 16.76 4H7.24a2 2 0 0 0-1.79 1.11z"/></svg>,
      briefcase: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="2" y="7" width="20" height="14" rx="2" ry="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>,
      'file-text': <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>,
      folder: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>,
      search: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/></svg>,
      book: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>,
      list: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>,
      clipboard: <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/></svg>,
    };
    return icons[iconName] || icons.home;
  };

  // Combinar menú común con menú específico del rol
  const userMenuItems = [
    ...menuItems.all,
    ...(menuItems[user.role] || []),
  ];

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="user-avatar">
          {user.profile_picture ? (
            <img src={user.profile_picture} alt="Avatar" />
          ) : (
            <div className="avatar-placeholder">
              {(user.full_name || user.username).charAt(0).toUpperCase()}
            </div>
          )}
        </div>
        <div className="user-details">
          <h3>{user.full_name || user.username}</h3>
          <span className="role-badge">{user.role}</span>
        </div>
      </div>

      <nav className="sidebar-nav">
        <ul>
          {userMenuItems.map((item) => (
            <li
              key={item.id}
              className={currentPage === item.id ? 'active' : ''}
              onClick={() => onNavigate(item.id)}
            >
              <span className="menu-icon">{getIcon(item.icon)}</span>
              <span className="menu-label">{item.label}</span>
            </li>
          ))}
        </ul>
      </nav>

      <div className="sidebar-footer">
        <p className="version">v1.0.0</p>
      </div>
    </aside>
  );
};

export default Sidebar;
