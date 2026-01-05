import React, { useState, useEffect } from 'react';
import '../styles/AdminCases.css';

const AdminCases = () => {
  const [cases, setCases] = useState([]);
  const [judges, setJudges] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filterStatus, setFilterStatus] = useState('all');
  const [selectedCase, setSelectedCase] = useState(null);
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [assigningJudgeId, setAssigningJudgeId] = useState('');

  useEffect(() => {
    fetchData();
  }, [filterStatus]);

  const fetchData = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');

      // Obtener TODOS los casos (aumentar límite para obtener históricos + activos)
      const casesUrl = `${process.env.REACT_APP_API_URL}/family-cases/?limit=1000`;

      const casesResponse = await fetch(casesUrl, {
        headers: { 'Authorization': `Bearer ${token}` }
      });

      if (!casesResponse.ok) {
        throw new Error('Error al cargar casos');
      }

      const allCasesData = await casesResponse.json();
      console.log('Casos cargados:', allCasesData.length);

      // Filtrar solo casos activos (no históricos)
      let activeCases = Array.isArray(allCasesData) ? allCasesData.filter(c => !c.is_historical) : [];
      console.log('Casos activos:', activeCases.length);

      // Aplicar filtro de estado en el frontend
      if (filterStatus !== 'all') {
        activeCases = activeCases.filter(c => c.status === filterStatus);
      }

      setCases(activeCases);

      // Obtener jueces
      const usersResponse = await fetch(`${process.env.REACT_APP_API_URL}/users/`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const usersData = await usersResponse.json();
      const judgesData = usersData.filter(u => u.role === 'juez' && u.is_active);
      setJudges(judgesData);

    } catch (error) {
      console.error('Error al cargar datos:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleAssignCase = (caseItem) => {
    setSelectedCase(caseItem);
    setAssigningJudgeId(caseItem.judge_id || '');
    setShowAssignModal(true);
  };

  const handleSubmitAssignment = async (e) => {
    e.preventDefault();

    if (!assigningJudgeId) {
      alert('Por favor selecciona un juez');
      return;
    }

    try {
      const token = localStorage.getItem('token');
      const response = await fetch(
        `${process.env.REACT_APP_API_URL}/family-cases/${selectedCase.id}/assign-judge`,
        {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({ judge_id: parseInt(assigningJudgeId) })
        }
      );

      if (response.ok) {
        alert('Caso asignado exitosamente');
        setShowAssignModal(false);
        setSelectedCase(null);
        setAssigningJudgeId('');
        fetchData();
      } else {
        const error = await response.json();
        alert(`Error: ${error.detail}`);
      }
    } catch (error) {
      console.error('Error al asignar caso:', error);
      alert('Error al asignar el caso');
    }
  };

  const getCaseTypeLabel = (type) => {
    const labels = {
      'custodia': 'Custodia',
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

  const getJudgeName = (judgeId) => {
    const judge = judges.find(j => j.id === judgeId);
    return judge ? (judge.full_name || judge.username) : 'Sin asignar';
  };

  const getCaseCounts = () => {
    const casesArray = Array.isArray(cases) ? cases : [];
    const counts = {
      total: casesArray.length,
      pendiente: casesArray.filter(c => c.status === 'pendiente').length,
      en_analisis: casesArray.filter(c => c.status === 'en_analisis').length,
      resuelto: casesArray.filter(c => c.status === 'resuelto').length
    };
    console.log('Conteo de casos:', counts);
    return counts;
  };

  if (loading) {
    return (
      <div className="admin-cases-container">
        <div className="loading">Cargando casos...</div>
      </div>
    );
  }

  const counts = getCaseCounts();

  return (
    <div className="admin-cases-container">
      <div className="cases-header">
        <div>
          <h2>Gestión de Casos</h2>
          <p className="subtitle">Asigna casos a los jueces y supervisa el progreso</p>
        </div>
        <button className="refresh-btn" onClick={fetchData}>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <polyline points="23 4 23 10 17 10"/>
            <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/>
          </svg>
          Actualizar
        </button>
      </div>

      {/* Estadísticas rápidas */}
      <div className="cases-stats">
        <div className="stat-card">
          <span className="stat-number">{counts.total}</span>
          <span className="stat-label">Total de Casos</span>
        </div>
        <div className="stat-card stat-pending">
          <span className="stat-number">{counts.pendiente}</span>
          <span className="stat-label">Pendientes</span>
        </div>
        <div className="stat-card stat-analysis">
          <span className="stat-number">{counts.en_analisis}</span>
          <span className="stat-label">En Análisis</span>
        </div>
        <div className="stat-card stat-resolved">
          <span className="stat-number">{counts.resuelto}</span>
          <span className="stat-label">Resueltos</span>
        </div>
      </div>

      {/* Filtros */}
      <div className="cases-filters">
        <label>Filtrar por estado:</label>
        <select value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)}>
          <option value="all">Todos</option>
          <option value="pendiente">Pendientes</option>
          <option value="en_analisis">En Análisis</option>
          <option value="resuelto">Resueltos</option>
        </select>
      </div>

      {/* Tabla de casos */}
      <div className="cases-table-container">
        <table className="cases-table">
          <thead>
            <tr>
              <th>Número de Caso</th>
              <th>Tipo</th>
              <th>Demandante</th>
              <th>Demandado</th>
              <th>Estado</th>
              <th>Juez Asignado</th>
              <th>Fecha Presentación</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            {cases.length === 0 ? (
              <tr>
                <td colSpan="8" className="no-data">No hay casos registrados</td>
              </tr>
            ) : (
              cases.map(caseItem => (
                <tr key={caseItem.id}>
                  <td className="case-number-cell">{caseItem.case_number}</td>
                  <td>{getCaseTypeLabel(caseItem.case_type)}</td>
                  <td>{caseItem.plaintiff_name}</td>
                  <td>{caseItem.defendant_name}</td>
                  <td>
                    <span className={`status-badge status-${caseItem.status}`}>
                      {getStatusLabel(caseItem.status)}
                    </span>
                  </td>
                  <td>
                    {caseItem.judge_id ? (
                      <span className="judge-assigned">{getJudgeName(caseItem.judge_id)}</span>
                    ) : (
                      <span className="judge-unassigned">Sin asignar</span>
                    )}
                  </td>
                  <td>{new Date(caseItem.filing_date).toLocaleDateString()}</td>
                  <td>
                    <button
                      className="assign-btn"
                      onClick={() => handleAssignCase(caseItem)}
                      disabled={caseItem.status === 'resuelto'}
                    >
                      {caseItem.judge_id ? 'Reasignar' : 'Asignar'}
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Modal de asignación */}
      {showAssignModal && (
        <div className="modal-overlay" onClick={() => setShowAssignModal(false)}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Asignar Caso a Juez</h3>
              <button className="modal-close" onClick={() => setShowAssignModal(false)}>
                ×
              </button>
            </div>

            <div className="modal-body">
              <div className="case-info-modal">
                <p><strong>Caso:</strong> {selectedCase?.case_number}</p>
                <p><strong>Tipo:</strong> {getCaseTypeLabel(selectedCase?.case_type)}</p>
                <p><strong>Descripción:</strong> {selectedCase?.description}</p>
              </div>

              <form onSubmit={handleSubmitAssignment}>
                <div className="form-group">
                  <label>Seleccionar Juez:</label>
                  <select
                    value={assigningJudgeId}
                    onChange={(e) => setAssigningJudgeId(e.target.value)}
                    required
                  >
                    <option value="">-- Seleccionar Juez --</option>
                    {judges.map(judge => (
                      <option key={judge.id} value={judge.id}>
                        {judge.full_name || judge.username} - {judge.email}
                      </option>
                    ))}
                  </select>
                </div>

                {judges.length === 0 && (
                  <p className="warning-message">
                    No hay jueces activos disponibles. Por favor, crea un usuario con rol 'juez' primero.
                  </p>
                )}

                <div className="modal-actions">
                  <button
                    type="button"
                    className="btn-cancel"
                    onClick={() => setShowAssignModal(false)}
                  >
                    Cancelar
                  </button>
                  <button
                    type="submit"
                    className="btn-submit"
                    disabled={judges.length === 0}
                  >
                    Asignar Caso
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminCases;
