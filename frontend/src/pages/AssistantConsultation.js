import React, { useState } from 'react';
import api from '../services/api';
import '../styles/AssistantConsultation.css';

function AssistantConsultation() {
  const [caseType, setCaseType] = useState('custodia');
  const [variables, setVariables] = useState({
    num_menores: 1,
    edades_menores: [5],
    situacion_economica_padre: 'estable',
    situacion_economica_madre: 'estable',
    antecedentes_violencia: false,
    violencia_domestica: false,
    estabilidad_emocional_padre: 5,
    estabilidad_emocional_madre: 5,
    disponibilidad_tiempo_padre: 5,
    disponibilidad_tiempo_madre: 5,
    preferencia_menor: '',
    vivienda_adecuada_padre: true,
    vivienda_adecuada_madre: true
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const caseTypeLabels = {
    divorcio: 'Divorcio',
    custodia: 'Custodia',
    pension_alimenticia: 'Pensión Alimenticia',
    regimen_visitas: 'Régimen de Visitas',
    violencia_domestica: 'Violencia Doméstica'
  };

  const handleConsult = async () => {
    try {
      setLoading(true);
      const response = await api.post('/family-cases/suggest-verdict', {
        case_type: caseType,
        case_variables: variables
      });
      setResult(response.data);
    } catch (error) {
      console.error('Error al consultar:', error);
      alert('Error al consultar el sistema experto');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="assistant-consultation-container">
      <div className="page-header">
        <h2>Consulta al Sistema Experto</h2>
        <p>Obtén sugerencias basadas en casos similares</p>
      </div>

      <div className="consultation-layout">
        <div className="input-section">
          <h3>Datos del Caso</h3>

          <div className="form-group">
            <label>Tipo de Caso</label>
            <select value={caseType} onChange={(e) => setCaseType(e.target.value)}>
              {Object.entries(caseTypeLabels).map(([key, label]) => (
                <option key={key} value={key}>{label}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label>Número de Menores</label>
            <input
              type="number"
              value={variables.num_menores}
              onChange={(e) => setVariables({...variables, num_menores: parseInt(e.target.value)})}
              min="0"
            />
          </div>

          <div className="form-group">
            <label>Situación Económica Padre</label>
            <select
              value={variables.situacion_economica_padre}
              onChange={(e) => setVariables({...variables, situacion_economica_padre: e.target.value})}
            >
              <option value="precaria">Precaria</option>
              <option value="estable">Estable</option>
              <option value="alta">Alta</option>
            </select>
          </div>

          <div className="form-group">
            <label>Situación Económica Madre</label>
            <select
              value={variables.situacion_economica_madre}
              onChange={(e) => setVariables({...variables, situacion_economica_madre: e.target.value})}
            >
              <option value="precaria">Precaria</option>
              <option value="estable">Estable</option>
              <option value="alta">Alta</option>
            </select>
          </div>

          <div className="form-group checkbox">
            <label>
              <input
                type="checkbox"
                checked={variables.violencia_domestica}
                onChange={(e) => setVariables({...variables, violencia_domestica: e.target.checked})}
              />
              Violencia Doméstica
            </label>
          </div>

          <div className="form-group checkbox">
            <label>
              <input
                type="checkbox"
                checked={variables.vivienda_adecuada_padre}
                onChange={(e) => setVariables({...variables, vivienda_adecuada_padre: e.target.checked})}
              />
              Vivienda Adecuada (Padre)
            </label>
          </div>

          <div className="form-group checkbox">
            <label>
              <input
                type="checkbox"
                checked={variables.vivienda_adecuada_madre}
                onChange={(e) => setVariables({...variables, vivienda_adecuada_madre: e.target.checked})}
              />
              Vivienda Adecuada (Madre)
            </label>
          </div>

          <button className="consult-btn" onClick={handleConsult} disabled={loading}>
            {loading ? 'Consultando...' : 'Consultar Sistema Experto'}
          </button>
        </div>

        <div className="result-section">
          <h3>Resultado</h3>

          {!result && !loading && (
            <div className="empty-result">
              <p>Completa los datos y haz clic en "Consultar" para obtener una sugerencia</p>
            </div>
          )}

          {loading && (
            <div className="loading-result">
              <div className="spinner"></div>
              <p>Analizando casos similares...</p>
            </div>
          )}

          {result && !loading && (
            <div className="result-content">
              <div className="confidence-indicator">
                <span>Nivel de Confianza:</span>
                <div className="confidence-bar">
                  <div
                    className="confidence-fill"
                    style={{width: `${result.confidence * 100}%`}}
                  />
                </div>
                <span>{(result.confidence * 100).toFixed(0)}%</span>
              </div>

              {result.suggested_custody && (
                <div className="result-item">
                  <strong>Custodia Sugerida:</strong>
                  <span>{result.suggested_custody}</span>
                </div>
              )}

              {result.suggested_alimony && (
                <div className="result-item">
                  <strong>Pensión Sugerida:</strong>
                  <span>${result.suggested_alimony}</span>
                </div>
              )}

              {result.suggested_visitation && (
                <div className="result-item">
                  <strong>Régimen de Visitas:</strong>
                  <span>{result.suggested_visitation}</span>
                </div>
              )}

              {result.reasoning && (
                <div className="reasoning-box">
                  <h4>Razonamiento</h4>
                  <p>{result.reasoning}</p>
                </div>
              )}

              {result.similar_cases && result.similar_cases.length > 0 && (
                <div className="similar-cases">
                  <h4>Casos Similares ({result.case_count})</h4>
                  <p>Basado en {result.case_count} casos históricos con similitud promedio del {((result.similar_cases.reduce((a, c) => a + c.similarity_score, 0) / result.similar_cases.length) * 100).toFixed(0)}%</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default AssistantConsultation;
