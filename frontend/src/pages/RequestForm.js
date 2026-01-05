import React, { useState } from 'react';
import '../styles/RequestForm.css';

const RequestForm = ({ user }) => {
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [formData, setFormData] = useState({
    request_type: 'soporte_tecnico',
    subject: '',
    description: '',
  });

  const requestTypes = [
    { value: 'soporte_tecnico', label: 'Soporte Técnico' },
    { value: 'cambio_rol', label: 'Cambio de Rol' },
    { value: 'acceso_sistema', label: 'Acceso al Sistema' },
    { value: 'reporte_error', label: 'Reporte de Error' },
    { value: 'sugerencia', label: 'Sugerencia' },
    { value: 'otro', label: 'Otro' },
  ];

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setMessage({ type: '', text: '' });

    try {
      const token = localStorage.getItem('token');

      const response = await fetch(`${process.env.REACT_APP_API_URL}/requests/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(formData)
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Error al enviar la solicitud');
      }

      setMessage({
        type: 'success',
        text: 'Solicitud enviada exitosamente. El administrador la revisará pronto.'
      });

      // Limpiar formulario
      setFormData({
        request_type: 'soporte_tecnico',
        subject: '',
        description: '',
      });
    } catch (error) {
      setMessage({ type: 'error', text: error.message });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="request-form-container">
      <div className="request-form-header">
        <h2>Enviar Solicitud al Administrador</h2>
        <p className="subtitle">
          Completa este formulario para enviar una solicitud al equipo administrativo.
          Te responderemos lo antes posible.
        </p>
      </div>

      {message.text && (
        <div className={`message ${message.type}`}>
          {message.text}
        </div>
      )}

      <div className="request-form-card">
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="request_type">
              Tipo de Solicitud
              <span className="required">*</span>
            </label>
            <select
              id="request_type"
              name="request_type"
              value={formData.request_type}
              onChange={handleInputChange}
              required
            >
              {requestTypes.map(type => (
                <option key={type.value} value={type.value}>
                  {type.label}
                </option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="subject">
              Asunto
              <span className="required">*</span>
            </label>
            <input
              id="subject"
              name="subject"
              type="text"
              value={formData.subject}
              onChange={handleInputChange}
              placeholder="Escribe un asunto breve y descriptivo"
              maxLength="255"
              required
            />
            <small className="char-count">
              {formData.subject.length}/255 caracteres
            </small>
          </div>

          <div className="form-group">
            <label htmlFor="description">
              Descripción
              <span className="required">*</span>
            </label>
            <textarea
              id="description"
              name="description"
              value={formData.description}
              onChange={handleInputChange}
              placeholder="Describe tu solicitud con el mayor detalle posible..."
              rows="8"
              required
            />
            <small>
              Proporciona toda la información necesaria para que podamos atender tu solicitud de manera efectiva.
            </small>
          </div>

          <div className="form-actions">
            <button
              type="button"
              className="btn-clear"
              onClick={() => {
                setFormData({
                  request_type: 'soporte_tecnico',
                  subject: '',
                  description: '',
                });
                setMessage({ type: '', text: '' });
              }}
            >
              Limpiar
            </button>
            <button type="submit" className="btn-submit" disabled={loading}>
              {loading ? 'Enviando...' : 'Enviar Solicitud'}
            </button>
          </div>
        </form>
      </div>

      <div className="info-section">
        <h3>Información Importante</h3>
        <ul>
          <li>Las solicitudes son revisadas por el equipo administrativo en orden de llegada.</li>
          <li>Recibirás una respuesta en un plazo máximo de 48 horas hábiles.</li>
          <li>Puedes ver el estado de tus solicitudes en la sección "Mis Solicitudes".</li>
          <li>Para urgencias, contacta directamente al soporte técnico.</li>
        </ul>
      </div>
    </div>
  );
};

export default RequestForm;
