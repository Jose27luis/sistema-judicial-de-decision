import React, { useState, useEffect } from 'react';
import '../styles/JudgeSentences.css';

function JudgeSentences({ user }) {
  const [cases, setCases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedCase, setSelectedCase] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [sentenceData, setSentenceData] = useState({
    verdict_custody: '',
    verdict_alimony: '',
    verdict_visitation: '',
    verdict_reasoning: '',
  });
  const [suggestion, setSuggestion] = useState(null);
  const [loadingSuggestion, setLoadingSuggestion] = useState(false);

  const caseTypeLabels = {
    divorcio: 'Divorcio',
    custodia: 'Custodia',
    pension_alimenticia: 'Pensión Alimenticia',
    regimen_visitas: 'Régimen de Visitas',
    violencia_domestica: 'Violencia Doméstica',
    adopcion: 'Adopción',
    reconocimiento_paternidad: 'Reconocimiento de Paternidad'
  };

  const statusLabels = {
    pendiente: 'Pendiente',
    en_analisis: 'En Análisis',
    resuelto: 'Resuelto',
    archivado: 'Archivado'
  };

  useEffect(() => {
    fetchMyCases();
  }, []);

  const fetchMyCases = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const response = await fetch(`${process.env.REACT_APP_API_URL}/family-cases/judge/my-cases`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      setCases(data);
    } catch (error) {
      console.error('Error al cargar casos:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDictarSentencia = async (caseItem) => {
    setSelectedCase(caseItem);
    setSentenceData({
      verdict_custody: caseItem.verdict_custody || '',
      verdict_alimony: caseItem.verdict_alimony || '',
      verdict_visitation: caseItem.verdict_visitation || '',
      verdict_reasoning: caseItem.verdict_reasoning || '',
    });
    setShowModal(true);

    // Obtener sugerencia del sistema experto
    getSuggestion(caseItem);
  };

  const getSuggestion = async (caseItem) => {
    try {
      setLoadingSuggestion(true);
      const token = localStorage.getItem('token');
      const response = await fetch(`${process.env.REACT_APP_API_URL}/family-cases/analyze/suggest-verdict`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          case_type: caseItem.case_type,
          case_variables: caseItem.case_variables,
          limit: 10
        })
      });

      if (response.ok) {
        const data = await response.json();
        setSuggestion(data);
      }
    } catch (error) {
      console.error('Error al obtener sugerencia:', error);
    } finally {
      setLoadingSuggestion(false);
    }
  };

  const handleApplySuggestion = () => {
    if (suggestion) {
      setSentenceData({
        verdict_custody: suggestion.suggested_custody || '',
        verdict_alimony: suggestion.suggested_alimony || '',
        verdict_visitation: suggestion.suggested_visitation || '',
        verdict_reasoning: suggestion.reasoning || '',
      });
    }
  };

  const handleSaveSentence = async () => {
    try {
      const token = localStorage.getItem('token');

      const verdictData = {
        verdict_custody: sentenceData.verdict_custody || null,
        verdict_alimony: sentenceData.verdict_alimony ? parseFloat(sentenceData.verdict_alimony) : null,
        verdict_visitation: sentenceData.verdict_visitation || null,
        verdict_reasoning: sentenceData.verdict_reasoning,
        verdict_confidence: suggestion?.confidence || 0.5
      };

      const response = await fetch(`${process.env.REACT_APP_API_URL}/family-cases/${selectedCase.id}/verdict`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(verdictData)
      });

      if (response.ok) {
        alert('Sentencia guardada exitosamente');
        setShowModal(false);
        setSuggestion(null);
        setSelectedCase(null);
        setSentenceData({
          verdict_custody: '',
          verdict_alimony: '',
          verdict_visitation: '',
          verdict_reasoning: '',
        });
        fetchMyCases();
      } else {
        alert('Error al guardar la sentencia');
      }
    } catch (error) {
      console.error('Error al guardar sentencia:', error);
      alert('Error al guardar la sentencia');
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('es-ES', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Cargando casos...</p>
      </div>
    );
  }

  return (
    <div className="judge-sentences-container">
      <div className="page-header">
        <h2>Dictado de Sentencias</h2>
        <p>Gestiona y dicta sentencias para los casos asignados</p>
      </div>

      <div className="cases-grid">
        {cases.length === 0 ? (
          <div className="empty-state">
            <p>No tienes casos asignados</p>
          </div>
        ) : (
          cases.map((caseItem) => (
            <div key={caseItem.id} className="case-card">
              <div className="case-header">
                <span className="case-number">{caseItem.case_number}</span>
                <span className={`status-badge ${caseItem.status}`}>
                  {statusLabels[caseItem.status]}
                </span>
              </div>

              <h3 className="case-type">{caseTypeLabels[caseItem.case_type]}</h3>

              <div className="case-parties">
                <div className="party">
                  <span className="party-label">Demandante:</span>
                  <span className="party-name">{caseItem.plaintiff_name}</span>
                </div>
                <div className="party">
                  <span className="party-label">Demandado:</span>
                  <span className="party-name">{caseItem.defendant_name}</span>
                </div>
              </div>

              <p className="case-description">{caseItem.description}</p>

              <div className="case-footer">
                <span className="case-date">
                  Presentado: {formatDate(caseItem.filing_date)}
                </span>
                {caseItem.status !== 'resuelto' ? (
                  <button
                    className="sentence-btn"
                    onClick={() => handleDictarSentencia(caseItem)}
                  >
                    Dictar Sentencia
                  </button>
                ) : (
                  <button
                    className="view-sentence-btn"
                    onClick={() => handleDictarSentencia(caseItem)}
                  >
                    Ver Sentencia
                  </button>
                )}
              </div>
            </div>
          ))
        )}
      </div>

      {showModal && selectedCase && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content large" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Sentencia - Caso {selectedCase.case_number}</h3>
              <button className="close-btn" onClick={() => setShowModal(false)}>×</button>
            </div>

            <div className="modal-body">
              <div className="case-info">
                <h4>Información del Caso</h4>
                <div className="info-grid">
                  <div>
                    <strong>Tipo:</strong> {caseTypeLabels[selectedCase.case_type]}
                  </div>
                  <div>
                    <strong>Demandante:</strong> {selectedCase.plaintiff_name}
                  </div>
                  <div>
                    <strong>Demandado:</strong> {selectedCase.defendant_name}
                  </div>
                  <div>
                    <strong>Fecha:</strong> {formatDate(selectedCase.filing_date)}
                  </div>
                </div>
              </div>

              {suggestion && (
                <div className="suggestion-box">
                  <div className="suggestion-header">
                    <h4>Sugerencia del Sistema Experto</h4>
                    <span className="confidence-badge">
                      Confianza: {(suggestion.confidence * 100).toFixed(0)}%
                    </span>
                  </div>

                  {suggestion.suggested_custody && (
                    <p><strong>Custodia sugerida:</strong> {suggestion.suggested_custody}</p>
                  )}
                  {suggestion.suggested_alimony && (
                    <p><strong>Pensión sugerida:</strong> ${suggestion.suggested_alimony}</p>
                  )}
                  {suggestion.suggested_visitation && (
                    <p><strong>Régimen de visitas:</strong> {suggestion.suggested_visitation}</p>
                  )}

                  <button className="apply-suggestion-btn" onClick={handleApplySuggestion}>
                    Aplicar Sugerencia
                  </button>
                </div>
              )}

              {loadingSuggestion && (
                <div className="loading-suggestion">
                  <div className="spinner small"></div>
                  <p>Obteniendo sugerencia del sistema experto...</p>
                </div>
              )}

              <div className="sentence-form">
                <h4>Sentencia</h4>

                {selectedCase.case_type === 'custodia' && (
                  <div className="form-group">
                    <label>Custodia</label>
                    <select
                      value={sentenceData.verdict_custody}
                      onChange={(e) => setSentenceData({...sentenceData, verdict_custody: e.target.value})}
                    >
                      <option value="">Seleccionar...</option>
                      <option value="madre">Madre</option>
                      <option value="padre">Padre</option>
                      <option value="compartida">Compartida</option>
                      <option value="tercero">Tercero</option>
                    </select>
                  </div>
                )}

                {(selectedCase.case_type === 'pension_alimenticia' || selectedCase.case_type === 'custodia') && (
                  <div className="form-group">
                    <label>Pensión Alimenticia (monto mensual)</label>
                    <input
                      type="number"
                      value={sentenceData.verdict_alimony}
                      onChange={(e) => setSentenceData({...sentenceData, verdict_alimony: e.target.value})}
                      placeholder="Ejemplo: 500"
                    />
                  </div>
                )}

                {(selectedCase.case_type === 'regimen_visitas' || selectedCase.case_type === 'custodia') && (
                  <div className="form-group">
                    <label>Régimen de Visitas</label>
                    <input
                      type="text"
                      value={sentenceData.verdict_visitation}
                      onChange={(e) => setSentenceData({...sentenceData, verdict_visitation: e.target.value})}
                      placeholder="Ejemplo: Fines de semana alternos"
                    />
                  </div>
                )}

                <div className="form-group">
                  <label>Razonamiento Legal</label>
                  <textarea
                    value={sentenceData.verdict_reasoning}
                    onChange={(e) => setSentenceData({...sentenceData, verdict_reasoning: e.target.value})}
                    rows="8"
                    placeholder="Fundamentos de la decisión..."
                  />
                </div>
              </div>
            </div>

            <div className="modal-footer">
              <button className="cancel-btn" onClick={() => setShowModal(false)}>
                Cancelar
              </button>
              <button className="save-btn" onClick={handleSaveSentence}>
                Guardar Sentencia
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default JudgeSentences;
