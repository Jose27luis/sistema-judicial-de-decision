import React, { useState, useEffect } from 'react';
import api from '../services/api';
import '../styles/AdminRequests.css';

function AdminRequests() {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');
  const [selectedRequest, setSelectedRequest] = useState(null);
  const [response, setResponse] = useState('');
  const [newStatus, setNewStatus] = useState('');
  const [showModal, setShowModal] = useState(false);

  const statusLabels = {
    pendiente: 'Pendiente',
    en_revision: 'En Revisión',
    aprobada: 'Aprobada',
    rechazada: 'Rechazada'
  };

  const typeLabels = {
    soporte_tecnico: 'Soporte Técnico',
    cambio_rol: 'Cambio de Rol',
    acceso_sistema: 'Acceso al Sistema',
    reporte_error: 'Reporte de Error',
    sugerencia: 'Sugerencia',
    otro: 'Otro'
  };

  useEffect(() => {
    fetchRequests();
  }, [filter]);

  const fetchRequests = async () => {
    try {
      setLoading(true);
      const endpoint = filter === 'all'
        ? '/requests/all'
        : `/requests/all?status_filter=${filter}`;

      const response = await api.get(endpoint);
      setRequests(response.data);
    } catch (error) {
      console.error('Error al cargar solicitudes:', error);
      alert('Error al cargar las solicitudes');
    } finally {
      setLoading(false);
    }
  };

  const handleViewRequest = (request) => {
    setSelectedRequest(request);
    setResponse(request.admin_response || '');
    setNewStatus(request.status);
    setShowModal(true);
  };

  const handleUpdateRequest = async () => {
    if (!selectedRequest) return;

    try {
      const updateData = {
        status: newStatus,
        admin_response: response
      };

      await api.put(`/requests/${selectedRequest.id}`, updateData);

      alert('Solicitud actualizada correctamente');
      setShowModal(false);
      setSelectedRequest(null);
      setResponse('');
      fetchRequests();
    } catch (error) {
      console.error('Error al actualizar solicitud:', error);
      alert('Error al actualizar la solicitud');
    }
  };

  const getStatusBadgeClass = (status) => {
    const classes = {
      pendiente: 'status-badge pending',
      en_revision: 'status-badge in-review',
      aprobada: 'status-badge approved',
      rechazada: 'status-badge rejected'
    };
    return classes[status] || 'status-badge';
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString('es-ES', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Cargando solicitudes...</p>
      </div>
    );
  }

  return (
    <div className="admin-requests-container">
      <div className="page-header">
        <h2>Gestión de Solicitudes</h2>
        <p>Administra las solicitudes recibidas de los usuarios</p>
      </div>

      <div className="filters-section">
        <button
          className={filter === 'all' ? 'filter-btn active' : 'filter-btn'}
          onClick={() => setFilter('all')}
        >
          Todas ({requests.length})
        </button>
        <button
          className={filter === 'pendiente' ? 'filter-btn active' : 'filter-btn'}
          onClick={() => setFilter('pendiente')}
        >
          Pendientes
        </button>
        <button
          className={filter === 'en_revision' ? 'filter-btn active' : 'filter-btn'}
          onClick={() => setFilter('en_revision')}
        >
          En Revisión
        </button>
        <button
          className={filter === 'aprobada' ? 'filter-btn active' : 'filter-btn'}
          onClick={() => setFilter('aprobada')}
        >
          Aprobadas
        </button>
        <button
          className={filter === 'rechazada' ? 'filter-btn active' : 'filter-btn'}
          onClick={() => setFilter('rechazada')}
        >
          Rechazadas
        </button>
      </div>

      <div className="requests-table-container">
        {requests.length === 0 ? (
          <div className="empty-state">
            <p>No hay solicitudes {filter !== 'all' ? `con estado "${statusLabels[filter]}"` : ''}</p>
          </div>
        ) : (
          <table className="requests-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Usuario</th>
                <th>Tipo</th>
                <th>Asunto</th>
                <th>Estado</th>
                <th>Fecha</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {requests.map((request) => (
                <tr key={request.id}>
                  <td>{request.id}</td>
                  <td>
                    <div className="user-info">
                      <strong>{request.user_name}</strong>
                      <small>{request.user_email}</small>
                      <span className="role-badge">{request.user_role}</span>
                    </div>
                  </td>
                  <td>{typeLabels[request.request_type]}</td>
                  <td className="subject-cell">{request.subject}</td>
                  <td>
                    <span className={getStatusBadgeClass(request.status)}>
                      {statusLabels[request.status]}
                    </span>
                  </td>
                  <td>{formatDate(request.created_at)}</td>
                  <td>
                    <button
                      className="view-btn"
                      onClick={() => handleViewRequest(request)}
                    >
                      Ver Detalles
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {showModal && selectedRequest && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Detalles de la Solicitud #{selectedRequest.id}</h3>
              <button className="close-btn" onClick={() => setShowModal(false)}>×</button>
            </div>

            <div className="modal-body">
              <div className="request-details">
                <div className="detail-row">
                  <strong>Usuario:</strong>
                  <span>{selectedRequest.user_name} ({selectedRequest.user_email})</span>
                </div>
                <div className="detail-row">
                  <strong>Rol:</strong>
                  <span>{selectedRequest.user_role}</span>
                </div>
                <div className="detail-row">
                  <strong>Tipo:</strong>
                  <span>{typeLabels[selectedRequest.request_type]}</span>
                </div>
                <div className="detail-row">
                  <strong>Asunto:</strong>
                  <span>{selectedRequest.subject}</span>
                </div>
                <div className="detail-row">
                  <strong>Fecha de creación:</strong>
                  <span>{formatDate(selectedRequest.created_at)}</span>
                </div>
                <div className="detail-section">
                  <strong>Descripción:</strong>
                  <p className="description-text">{selectedRequest.description}</p>
                </div>
              </div>

              <div className="response-section">
                <label htmlFor="status">Estado:</label>
                <select
                  id="status"
                  value={newStatus}
                  onChange={(e) => setNewStatus(e.target.value)}
                  className="status-select"
                >
                  <option value="pendiente">Pendiente</option>
                  <option value="en_revision">En Revisión</option>
                  <option value="aprobada">Aprobada</option>
                  <option value="rechazada">Rechazada</option>
                </select>

                <label htmlFor="response">Respuesta del Administrador:</label>
                <textarea
                  id="response"
                  value={response}
                  onChange={(e) => setResponse(e.target.value)}
                  placeholder="Escribe tu respuesta aquí..."
                  rows="5"
                  className="response-textarea"
                />
              </div>
            </div>

            <div className="modal-footer">
              <button className="cancel-btn" onClick={() => setShowModal(false)}>
                Cancelar
              </button>
              <button className="save-btn" onClick={handleUpdateRequest}>
                Guardar Cambios
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default AdminRequests;
