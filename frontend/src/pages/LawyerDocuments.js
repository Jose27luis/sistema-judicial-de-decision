import React, { useState, useEffect } from 'react';
import api from '../services/api';
import '../styles/LawyerDocuments.css';

function LawyerDocuments({ user }) {
  const [cases, setCases] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [selectedCase, setSelectedCase] = useState(null);
  const [showUploadModal, setShowUploadModal] = useState(false);
  const [uploadData, setUploadData] = useState({
    title: '',
    description: '',
    document_type: 'prueba',
    file: null
  });

  const documentTypeLabels = {
    demanda: 'Demanda',
    contestacion: 'Contestación',
    prueba: 'Prueba',
    informe_psicologico: 'Informe Psicológico',
    certificado: 'Certificado',
    sentencia: 'Sentencia',
    otro: 'Otro'
  };

  useEffect(() => {
    fetchCases();
  }, []);

  useEffect(() => {
    if (selectedCase) {
      fetchDocuments(selectedCase.id);
    }
  }, [selectedCase]);

  const fetchCases = async () => {
    try {
      const response = await api.get('/family-cases/');
      setCases(response.data);
      if (response.data.length > 0) {
        setSelectedCase(response.data[0]);
      }
    } catch (error) {
      console.error('Error al cargar casos:', error);
    }
  };

  const fetchDocuments = async (caseId) => {
    try {
      const response = await api.get(`/documents/case/${caseId}`);
      setDocuments(response.data);
    } catch (error) {
      console.error('Error al cargar documentos:', error);
      setDocuments([]);
    }
  };

  const handleFileChange = (e) => {
    setUploadData({ ...uploadData, file: e.target.files[0] });
  };

  const handleUpload = async () => {
    if (!uploadData.title || !uploadData.file) {
      alert('Por favor complete todos los campos requeridos');
      return;
    }

    const formData = new FormData();
    formData.append('file', uploadData.file);
    formData.append('title', uploadData.title);
    formData.append('description', uploadData.description);
    formData.append('document_type', uploadData.document_type);
    formData.append('case_id', selectedCase.id);

    try {
      await api.post('/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      alert('Documento subido exitosamente');
      setShowUploadModal(false);
      setUploadData({ title: '', description: '', document_type: 'prueba', file: null });
      fetchDocuments(selectedCase.id);
    } catch (error) {
      console.error('Error al subir documento:', error);
      alert('Error al subir el documento');
    }
  };

  const handleDownload = (doc) => {
    window.open(`${api.defaults.baseURL}/documents/${doc.id}/download`, '_blank');
  };

  const formatFileSize = (bytes) => {
    if (!bytes) return 'N/A';
    const kb = bytes / 1024;
    if (kb < 1024) return `${kb.toFixed(2)} KB`;
    return `${(kb / 1024).toFixed(2)} MB`;
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('es-ES', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="lawyer-documents-container">
      <div className="page-header">
        <h2>Gestión de Documentos</h2>
        <p>Administra los documentos de tus casos legales</p>
      </div>

      <div className="case-selector">
        <label>Caso:</label>
        <select
          value={selectedCase?.id || ''}
          onChange={(e) => {
            const caseItem = cases.find(c => c.id === parseInt(e.target.value));
            setSelectedCase(caseItem);
          }}
        >
          {cases.map(caseItem => (
            <option key={caseItem.id} value={caseItem.id}>
              {caseItem.case_number} - {caseItem.plaintiff_name} vs {caseItem.defendant_name}
            </option>
          ))}
        </select>
        <button className="upload-btn" onClick={() => setShowUploadModal(true)}>
          Subir Documento
        </button>
      </div>

      <div className="documents-grid">
        {documents.length === 0 ? (
          <div className="empty-state">
            <p>No hay documentos para este caso</p>
          </div>
        ) : (
          documents.map(doc => (
            <div key={doc.id} className="document-card">
              <div className="doc-icon">
                <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                  <polyline points="14 2 14 8 20 8"/>
                </svg>
              </div>
              <div className="doc-info">
                <h4>{doc.title}</h4>
                <p className="doc-type">{documentTypeLabels[doc.document_type]}</p>
                {doc.description && <p className="doc-description">{doc.description}</p>}
                <div className="doc-meta">
                  <span>{formatFileSize(doc.file_size)}</span>
                  <span>{formatDate(doc.upload_date)}</span>
                </div>
              </div>
              <button className="download-btn" onClick={() => handleDownload(doc)}>
                Descargar
              </button>
            </div>
          ))
        )}
      </div>

      {showUploadModal && (
        <div className="modal-overlay" onClick={() => setShowUploadModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Subir Documento</h3>
              <button className="close-btn" onClick={() => setShowUploadModal(false)}>×</button>
            </div>

            <div className="modal-body">
              <div className="form-group">
                <label>Título *</label>
                <input
                  type="text"
                  value={uploadData.title}
                  onChange={(e) => setUploadData({...uploadData, title: e.target.value})}
                  placeholder="Título del documento"
                />
              </div>

              <div className="form-group">
                <label>Tipo de Documento</label>
                <select
                  value={uploadData.document_type}
                  onChange={(e) => setUploadData({...uploadData, document_type: e.target.value})}
                >
                  {Object.entries(documentTypeLabels).map(([key, label]) => (
                    <option key={key} value={key}>{label}</option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Descripción</label>
                <textarea
                  value={uploadData.description}
                  onChange={(e) => setUploadData({...uploadData, description: e.target.value})}
                  rows="3"
                  placeholder="Descripción opcional..."
                />
              </div>

              <div className="form-group">
                <label>Archivo *</label>
                <input
                  type="file"
                  onChange={handleFileChange}
                  accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"
                />
                <small>Formatos: PDF, Word, Imágenes (Max 10MB)</small>
              </div>
            </div>

            <div className="modal-footer">
              <button className="cancel-btn" onClick={() => setShowUploadModal(false)}>
                Cancelar
              </button>
              <button className="save-btn" onClick={handleUpload}>
                Subir Documento
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default LawyerDocuments;
