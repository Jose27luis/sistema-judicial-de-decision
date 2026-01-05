import React, { useState, useEffect } from 'react';
import '../styles/JudgeCases.css';

const JudgeCases = ({ user }) => {
  const [cases, setCases] = useState([]);
  const [selectedCase, setSelectedCase] = useState(null);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [suggestion, setSuggestion] = useState(null);
  const [showSuggestion, setShowSuggestion] = useState(false);

  useEffect(() => {
    fetchMyCases();
  }, []);

  const fetchMyCases = async () => {
    try {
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

  const handleSelectCase = (caseItem) => {
    setSelectedCase(caseItem);
    setSuggestion(null);
    setShowSuggestion(false);
  };

  const handleAnalyzeCase = async () => {
    if (!selectedCase) return;

    setAnalyzing(true);
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${process.env.REACT_APP_API_URL}/family-cases/analyze/suggest-verdict`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          case_type: selectedCase.case_type,
          case_variables: selectedCase.case_variables,
          limit: 10
        })
      });

      if (response.ok) {
        const data = await response.json();
        setSuggestion(data);
        setShowSuggestion(true);
      } else {
        alert('Error al analizar el caso');
      }
    } catch (error) {
      console.error('Error al analizar caso:', error);
      alert('Error al analizar el caso');
    } finally {
      setAnalyzing(false);
    }
  };

  const handleSubmitVerdict = async (e) => {
    e.preventDefault();

    if (!selectedCase) return;

    const formData = new FormData(e.target);
    const verdictData = {
      verdict_custody: formData.get('verdict_custody') || null,
      verdict_alimony: formData.get('verdict_alimony') ? parseFloat(formData.get('verdict_alimony')) : null,
      verdict_visitation: formData.get('verdict_visitation') || null,
      verdict_reasoning: formData.get('verdict_reasoning'),
      verdict_confidence: parseFloat(formData.get('verdict_confidence'))
    };

    try {
      const token = localStorage.getItem('token');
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
        setSelectedCase(null);
        setSuggestion(null);
        setShowSuggestion(false);
        fetchMyCases();
      } else {
        alert('Error al guardar la sentencia');
      }
    } catch (error) {
      console.error('Error al guardar sentencia:', error);
      alert('Error al guardar la sentencia');
    }
  };

  const getCaseTypeLabel = (type) => {
    const labels = {
      'custodia': 'Custodia de Menores',
      'pension_alimenticia': 'Pensión Alimenticia',
      'divorcio': 'Divorcio',
      'regimen_visitas': 'Régimen de Visitas'
    };
    return labels[type] || type;
  };

  const getStatusLabel = (status) => {
    const labels = {
      'pendiente': 'Pendiente',
      'en_analisis': 'En Análisis',
      'resuelto': 'Resuelto'
    };
    return labels[status] || status;
  };

  if (loading) {
    return (
      <div className="judge-cases-container">
        <div className="loading">Cargando casos...</div>
      </div>
    );
  }

  return (
    <div className="judge-cases-container">
      <div className="judge-header">
        <h2>Mis Casos Asignados</h2>
        <p className="subtitle">Revisa y emite sentencias en los casos asignados</p>
      </div>

      <div className="cases-layout">
        {/* Lista de casos */}
        <div className="cases-list">
          <h3>Casos ({cases.length})</h3>
          {cases.length === 0 ? (
            <p className="no-cases">No tienes casos asignados</p>
          ) : (
            <div className="cases-items">
              {cases.map(caseItem => (
                <div
                  key={caseItem.id}
                  className={`case-item ${selectedCase?.id === caseItem.id ? 'active' : ''}`}
                  onClick={() => handleSelectCase(caseItem)}
                >
                  <div className="case-item-header">
                    <span className="case-number">{caseItem.case_number}</span>
                    <span className={`case-status status-${caseItem.status}`}>
                      {getStatusLabel(caseItem.status)}
                    </span>
                  </div>
                  <div className="case-item-type">{getCaseTypeLabel(caseItem.case_type)}</div>
                  <div className="case-item-parties">
                    {caseItem.plaintiff_name} vs {caseItem.defendant_name}
                  </div>
                  <div className="case-item-date">
                    Presentado: {new Date(caseItem.filing_date).toLocaleDateString()}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Detalles del caso */}
        <div className="case-details">
          {!selectedCase ? (
            <div className="no-selection">
              <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
                <polyline points="14 2 14 8 20 8"/>
              </svg>
              <p>Selecciona un caso para ver los detalles</p>
            </div>
          ) : (
            <>
              <div className="case-detail-header">
                <h3>{selectedCase.case_number}</h3>
                <button
                  className="analyze-button"
                  onClick={handleAnalyzeCase}
                  disabled={analyzing}
                >
                  {analyzing ? 'Analizando...' : 'Analizar con IA'}
                </button>
              </div>

              <div className="case-info-section">
                <h4>Información del Caso</h4>
                <div className="info-grid">
                  <div className="info-item">
                    <label>Tipo:</label>
                    <span>{getCaseTypeLabel(selectedCase.case_type)}</span>
                  </div>
                  <div className="info-item">
                    <label>Estado:</label>
                    <span className={`status-badge status-${selectedCase.status}`}>
                      {getStatusLabel(selectedCase.status)}
                    </span>
                  </div>
                  <div className="info-item">
                    <label>Demandante:</label>
                    <span>{selectedCase.plaintiff_name}</span>
                  </div>
                  <div className="info-item">
                    <label>Demandado:</label>
                    <span>{selectedCase.defendant_name}</span>
                  </div>
                </div>

                <div className="description-section">
                  <label>Descripción:</label>
                  <p>{selectedCase.description}</p>
                </div>

                {selectedCase.evidences && selectedCase.evidences.length > 0 && (
                  <div className="evidences-section">
                    <label>Evidencias presentadas:</label>
                    <ul>
                      {selectedCase.evidences.map((evidence, index) => (
                        <li key={index}>{evidence}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {selectedCase.case_variables && (
                  <div className="variables-section">
                    <label>Variables del caso:</label>
                    <div className="variables-grid">
                      {Object.entries(selectedCase.case_variables).map(([key, value]) => (
                        <div key={key} className="variable-item">
                          <span className="variable-key">{key}:</span>
                          <span className="variable-value">{JSON.stringify(value)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Sugerencia de IA */}
              {showSuggestion && suggestion && (
                <div className="suggestion-section">
                  <h4>Sugerencia del Sistema Experto</h4>
                  <div className="suggestion-confidence">
                    Confianza: {(suggestion.confidence * 100).toFixed(0)}%
                    <div className="confidence-bar">
                      <div
                        className="confidence-fill"
                        style={{ width: `${suggestion.confidence * 100}%` }}
                      ></div>
                    </div>
                  </div>

                  <div className="suggestion-content">
                    {suggestion.suggested_custody && (
                      <div className="suggestion-item">
                        <label>Custodia sugerida:</label>
                        <span>{suggestion.suggested_custody}</span>
                      </div>
                    )}
                    {suggestion.suggested_alimony && (
                      <div className="suggestion-item">
                        <label>Pension sugerida:</label>
                        <span>${suggestion.suggested_alimony.toFixed(2)}</span>
                      </div>
                    )}
                    {suggestion.suggested_visitation && (
                      <div className="suggestion-item">
                        <label>Regimen de visitas sugerido:</label>
                        <span>{suggestion.suggested_visitation}</span>
                      </div>
                    )}

                    <div className="suggestion-reasoning">
                      <label>Razonamiento:</label>
                      <p>{suggestion.reasoning}</p>
                    </div>

                    <div className="similar-cases-count">
                      Basado en {suggestion.case_count} casos historicos similares
                    </div>
                  </div>
                </div>
              )}

              {/* Formulario de sentencia */}
              {selectedCase.status !== 'resuelto' && (
                <div className="verdict-section">
                  <h4>Emitir Sentencia</h4>
                  <form onSubmit={handleSubmitVerdict}>
                    {selectedCase.case_type === 'custodia' && (
                      <div className="form-group">
                        <label>Custodia:</label>
                        <select
                          name="verdict_custody"
                          defaultValue={suggestion?.suggested_custody || ''}
                        >
                          <option value="">Seleccionar...</option>
                          <option value="madre">Madre</option>
                          <option value="padre">Padre</option>
                          <option value="compartida">Compartida</option>
                          <option value="tercero">Tercero</option>
                        </select>
                      </div>
                    )}

                    {(selectedCase.case_type === 'custodia' || selectedCase.case_type === 'pension_alimenticia') && (
                      <div className="form-group">
                        <label>Pension Alimenticia ($):</label>
                        <input
                          type="number"
                          name="verdict_alimony"
                          step="0.01"
                          defaultValue={suggestion?.suggested_alimony || ''}
                        />
                      </div>
                    )}

                    {selectedCase.case_type === 'custodia' && (
                      <div className="form-group">
                        <label>Regimen de Visitas:</label>
                        <select
                          name="verdict_visitation"
                          defaultValue={suggestion?.suggested_visitation || ''}
                        >
                          <option value="">Seleccionar...</option>
                          <option value="fines_semana_alternos">Fines de semana alternos</option>
                          <option value="un_dia_semana_y_fin_semana_alterno">Un dia a la semana y fin de semana alterno</option>
                          <option value="dias_especificos_acordados">Dias especificos acordados</option>
                          <option value="visita_supervisada">Visita supervisada</option>
                          <option value="sin_restricciones">Sin restricciones</option>
                        </select>
                      </div>
                    )}

                    <div className="form-group">
                      <label>Razonamiento Legal:</label>
                      <textarea
                        name="verdict_reasoning"
                        rows="6"
                        required
                        defaultValue={suggestion?.reasoning || ''}
                      ></textarea>
                    </div>

                    <div className="form-group">
                      <label>Nivel de Confianza (0-1):</label>
                      <input
                        type="number"
                        name="verdict_confidence"
                        step="0.01"
                        min="0"
                        max="1"
                        required
                        defaultValue={suggestion?.confidence || '0.5'}
                      />
                    </div>

                    <button type="submit" className="submit-verdict-button">
                      Guardar Sentencia
                    </button>
                  </form>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default JudgeCases;
