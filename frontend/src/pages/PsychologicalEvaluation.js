import React, { useState, useEffect } from 'react';
import api from '../services/api';
import '../styles/PsychologicalEvaluation.css';

function PsychologicalEvaluation({ user }) {
  const [cases, setCases] = useState([]);
  const [selectedCase, setSelectedCase] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [evaluationData, setEvaluationData] = useState({
    evaluator_name: '',
    evaluation_date: new Date().toISOString().split('T')[0],
    father_emotional_stability: 5,
    father_parenting_skills: 5,
    father_bond_with_children: 5,
    father_notes: '',
    mother_emotional_stability: 5,
    mother_parenting_skills: 5,
    mother_bond_with_children: 5,
    mother_notes: '',
    children_wellbeing: 5,
    children_preference: '',
    children_notes: '',
    recommendation: '',
    custody_recommendation: ''
  });

  useEffect(() => {
    fetchCases();
  }, []);

  const fetchCases = async () => {
    try {
      const response = await api.get(`/family-cases/judge/${user.id}`);
      setCases(response.data.filter(c => c.status !== 'resuelto'));
    } catch (error) {
      console.error('Error al cargar casos:', error);
    }
  };

  const handleEvaluate = (caseItem) => {
    setSelectedCase(caseItem);
    setShowModal(true);
  };

  const handleSaveEvaluation = async () => {
    if (!evaluationData.evaluator_name || !evaluationData.recommendation) {
      alert('Por favor complete los campos requeridos');
      return;
    }

    try {
      await api.post('/psychological-evaluations/', {
        ...evaluationData,
        case_id: selectedCase.id
      });

      alert('Evaluación psicológica guardada exitosamente');
      setShowModal(false);
      fetchCases();
    } catch (error) {
      console.error('Error al guardar evaluación:', error);
      alert('Error al guardar la evaluación');
    }
  };

  const renderSlider = (label, value, onChange) => (
    <div className="slider-group">
      <div className="slider-header">
        <label>{label}</label>
        <span className="slider-value">{value}/10</span>
      </div>
      <input
        type="range"
        min="0"
        max="10"
        step="0.5"
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="slider"
      />
      <div className="slider-labels">
        <span>Bajo</span>
        <span>Medio</span>
        <span>Alto</span>
      </div>
    </div>
  );

  return (
    <div className="psychological-eval-container">
      <div className="page-header">
        <h2>Evaluaciones Psicológicas</h2>
        <p>Registra evaluaciones psicológicas para casos de familia</p>
      </div>

      <div className="cases-list">
        {cases.length === 0 ? (
          <div className="empty-state">
            <p>No hay casos pendientes de evaluación</p>
          </div>
        ) : (
          <table className="cases-table">
            <thead>
              <tr>
                <th>Caso</th>
                <th>Tipo</th>
                <th>Partes</th>
                <th>Fecha</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {cases.map((caseItem) => (
                <tr key={caseItem.id}>
                  <td>{caseItem.case_number}</td>
                  <td>{caseItem.case_type}</td>
                  <td>
                    {caseItem.plaintiff_name} vs {caseItem.defendant_name}
                  </td>
                  <td>{new Date(caseItem.filing_date).toLocaleDateString()}</td>
                  <td>
                    <button
                      className="evaluate-btn"
                      onClick={() => handleEvaluate(caseItem)}
                    >
                      Nueva Evaluación
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {showModal && selectedCase && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-content xlarge" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Evaluación Psicológica - Caso {selectedCase.case_number}</h3>
              <button className="close-btn" onClick={() => setShowModal(false)}>×</button>
            </div>

            <div className="modal-body">
              <div className="form-section">
                <h4>Información General</h4>
                <div className="form-row">
                  <div className="form-group">
                    <label>Nombre del Evaluador *</label>
                    <input
                      type="text"
                      value={evaluationData.evaluator_name}
                      onChange={(e) => setEvaluationData({...evaluationData, evaluator_name: e.target.value})}
                      placeholder="Psicólogo(a) evaluador(a)"
                    />
                  </div>
                  <div className="form-group">
                    <label>Fecha de Evaluación</label>
                    <input
                      type="date"
                      value={evaluationData.evaluation_date}
                      onChange={(e) => setEvaluationData({...evaluationData, evaluation_date: e.target.value})}
                    />
                  </div>
                </div>
              </div>

              <div className="form-section">
                <h4>Evaluación del Padre</h4>
                {renderSlider(
                  'Estabilidad Emocional',
                  evaluationData.father_emotional_stability,
                  (v) => setEvaluationData({...evaluationData, father_emotional_stability: v})
                )}
                {renderSlider(
                  'Habilidades Parentales',
                  evaluationData.father_parenting_skills,
                  (v) => setEvaluationData({...evaluationData, father_parenting_skills: v})
                )}
                {renderSlider(
                  'Vínculo con los Hijos',
                  evaluationData.father_bond_with_children,
                  (v) => setEvaluationData({...evaluationData, father_bond_with_children: v})
                )}
                <div className="form-group">
                  <label>Observaciones del Padre</label>
                  <textarea
                    value={evaluationData.father_notes}
                    onChange={(e) => setEvaluationData({...evaluationData, father_notes: e.target.value})}
                    rows="3"
                    placeholder="Observaciones adicionales..."
                  />
                </div>
              </div>

              <div className="form-section">
                <h4>Evaluación de la Madre</h4>
                {renderSlider(
                  'Estabilidad Emocional',
                  evaluationData.mother_emotional_stability,
                  (v) => setEvaluationData({...evaluationData, mother_emotional_stability: v})
                )}
                {renderSlider(
                  'Habilidades Parentales',
                  evaluationData.mother_parenting_skills,
                  (v) => setEvaluationData({...evaluationData, mother_parenting_skills: v})
                )}
                {renderSlider(
                  'Vínculo con los Hijos',
                  evaluationData.mother_bond_with_children,
                  (v) => setEvaluationData({...evaluationData, mother_bond_with_children: v})
                )}
                <div className="form-group">
                  <label>Observaciones de la Madre</label>
                  <textarea
                    value={evaluationData.mother_notes}
                    onChange={(e) => setEvaluationData({...evaluationData, mother_notes: e.target.value})}
                    rows="3"
                    placeholder="Observaciones adicionales..."
                  />
                </div>
              </div>

              <div className="form-section">
                <h4>Evaluación de los Menores</h4>
                {renderSlider(
                  'Bienestar General',
                  evaluationData.children_wellbeing,
                  (v) => setEvaluationData({...evaluationData, children_wellbeing: v})
                )}
                <div className="form-group">
                  <label>Preferencia de los Menores</label>
                  <select
                    value={evaluationData.children_preference}
                    onChange={(e) => setEvaluationData({...evaluationData, children_preference: e.target.value})}
                  >
                    <option value="">Seleccionar...</option>
                    <option value="padre">Padre</option>
                    <option value="madre">Madre</option>
                    <option value="sin_preferencia">Sin Preferencia</option>
                    <option value="no_evaluado">No Evaluado</option>
                  </select>
                </div>
                <div className="form-group">
                  <label>Observaciones de los Menores</label>
                  <textarea
                    value={evaluationData.children_notes}
                    onChange={(e) => setEvaluationData({...evaluationData, children_notes: e.target.value})}
                    rows="3"
                    placeholder="Observaciones sobre el estado y preferencias de los menores..."
                  />
                </div>
              </div>

              <div className="form-section">
                <h4>Recomendaciones</h4>
                <div className="form-group">
                  <label>Recomendación Profesional *</label>
                  <textarea
                    value={evaluationData.recommendation}
                    onChange={(e) => setEvaluationData({...evaluationData, recommendation: e.target.value})}
                    rows="5"
                    placeholder="Recomendaciones del psicólogo basadas en la evaluación..."
                  />
                </div>
                <div className="form-group">
                  <label>Recomendación de Custodia</label>
                  <select
                    value={evaluationData.custody_recommendation}
                    onChange={(e) => setEvaluationData({...evaluationData, custody_recommendation: e.target.value})}
                  >
                    <option value="">Seleccionar...</option>
                    <option value="madre">Madre</option>
                    <option value="padre">Padre</option>
                    <option value="compartida">Compartida</option>
                    <option value="tercero">Tercero</option>
                  </select>
                </div>
              </div>
            </div>

            <div className="modal-footer">
              <button className="cancel-btn" onClick={() => setShowModal(false)}>
                Cancelar
              </button>
              <button className="save-btn" onClick={handleSaveEvaluation}>
                Guardar Evaluación
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default PsychologicalEvaluation;
