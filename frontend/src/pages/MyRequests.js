import React, { useState, useEffect } from 'react';
import api from '../services/api';
import '../styles/MyRequests.css';

function MyRequests() {
  const [requests, setRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedRequest, setSelectedRequest] = useState(null);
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
    fetchMyRequests();
  }, []);

  const fetchMyRequests = async () => {
    try {
      setLoading(true);
      const response = await api.get('/requests/my-requests');
      setRequests(response.data);
    } catch (error) {
      console.error('Error al cargar mis solicitudes:', error);
      alert('Error al cargar tus solicitudes');
    } finally {
      setLoading(false);
    }
  };

  const handleViewRequest = (request) => {
    setSelectedRequest(request);
    setShowModal(true);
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

  const hasResponse = (request) => {
    return request.admin_response && request.admin_response.trim() !== '';
  };

  const getRequestStats = () => {
    const stats = {
      total: requests.length,
      pendiente: requests.filter(r => r.status === 'pendiente').length,
      en_revision: requests.filter(r => r.status === 'en_revision').length,
      aprobada: requests.filter(r => r.status === 'aprobada').length,
      rechazada: requests.filter(r => r.status === 'rechazada').length,
    };
    return stats;
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Cargando tus solicitudes...</p>
      </div>
    );
  }

  const stats = getRequestStats();

  return (
    <div className="my-requests-container">
      <div className="page-header">
        <h2>Mis Solicitudes</h2>
        <p>Revisa el estado de tus solicitudes enviadas al administrador</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-value">{stats.total}</div>
          <div className="stat-label">Total</div>
        </div>
        <div className="stat-card pending">
          <div className="stat-value">{stats.pendiente}</div>
          <div className="stat-label">Pendientes</div>
        </div>
        <div className="stat-card in-review">
          <div className="stat-value">{stats.en_revision}</div>
          <div className="stat-label">En Revisión</div>
        </div>
        <div className="stat-card approved">
          <div className="stat-value">{stats.aprobada}</div>
          <div className="stat-label">Aprobadas</div>
        </div>
        <div className="stat-card rejected">
          <div className="stat-value">{stats.rechazada}</div>
          <div className="stat-label">Rechazadas</div>
        </div>
      </div>

      <div className="requests-list">
        {requests.length === 0 ? (
          <div className="empty-state">
            <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            <h3>No tienes solicitudes</h3>
            <p>Cuando envíes una solicitud, aparecerá aquí</p>
          </div>
        ) : (
          <div className="requests-cards">
            {requests.map((request) => (
              <div key={request.id} className="request-card">
                <div className="request-card-header">
                  <div className="request-type-badge">
                    {typeLabels[request.request_type]}
                  </div>
                  <span className={getStatusBadgeClass(request.status)}>
                    {statusLabels[request.status]}
                  </span>
                </div>

                <h3 className="request-subject">{request.subject}</h3>

                <p className="request-description">
                  {request.description.length > 150
                    ? request.description.substring(0, 150) + '...'
                    : request.description}
                </p>

                <div className="request-footer">
                  <div className="request-date">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <circle cx="12" cy="12" r="10" />
                      <path d="M12 6v6l4 2" />
                    </svg>
                    <span>{formatDate(request.created_at)}</span>
                  </div>

                  <div className="request-actions">
                    {hasResponse(request) && (
                      <span className="has-response-indicator">
                        Respondida
                      </span>
                    )}
                    <button
                      className="view-details-btn"
                      onClick={() => handleViewRequest(request)}
                    >
                      Ver Detalles
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {showModal && selectedRequest && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Solicitud #{selectedRequest.id}</h3>
              <button className="close-btn" onClick={() => setShowModal(false)}>×</button>
            </div>

            <div className="modal-body">
              <div className="request-details">
                <div className="detail-row">
                  <strong>Tipo:</strong>
                  <span>{typeLabels[selectedRequest.request_type]}</span>
                </div>
                <div className="detail-row">
                  <strong>Estado:</strong>
                  <span className={getStatusBadgeClass(selectedRequest.status)}>
                    {statusLabels[selectedRequest.status]}
                  </span>
                </div>
                <div className="detail-row">
                  <strong>Fecha de envío:</strong>
                  <span>{formatDate(selectedRequest.created_at)}</span>
                </div>
                {selectedRequest.responded_at && (
                  <div className="detail-row">
                    <strong>Fecha de respuesta:</strong>
                    <span>{formatDate(selectedRequest.responded_at)}</span>
                  </div>
                )}
              </div>

              <div className="detail-section">
                <strong>Asunto:</strong>
                <p className="subject-text">{selectedRequest.subject}</p>
              </div>

              <div className="detail-section">
                <strong>Tu mensaje:</strong>
                <p className="description-text">{selectedRequest.description}</p>
              </div>

              {hasResponse(selectedRequest) && (
                <div className="response-box">
                  <div className="response-header">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M21 11.5a8.38 8.38 0 01-.9 3.8 8.5 8.5 0 01-7.6 4.7 8.38 8.38 0 01-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 01-.9-3.8 8.5 8.5 0 014.7-7.6 8.38 8.38 0 013.8-.9h.5a8.48 8.48 0 018 8v.5z" />
                    </svg>
                    <strong>Respuesta del Administrador:</strong>
                  </div>
                  <p className="response-text">{selectedRequest.admin_response}</p>
                </div>
              )}

              {!hasResponse(selectedRequest) && (
                <div className="no-response-box">
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <circle cx="12" cy="12" r="10" />
                    <path d="M12 6v6l4 2" />
                  </svg>
                  <p>Aún no hay respuesta del administrador</p>
                </div>
              )}
            </div>

            <div className="modal-footer">
              <button className="close-modal-btn" onClick={() => setShowModal(false)}>
                Cerrar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default MyRequests;
