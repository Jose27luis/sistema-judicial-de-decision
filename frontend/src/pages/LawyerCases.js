import React, { useState, useEffect } from 'react';
import '../styles/LawyerCases.css';

const LawyerCases = ({ user }) => {
  const [view, setView] = useState('list'); // 'list' o 'create'
  const [cases, setCases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [caseType, setCaseType] = useState('custodia');

  useEffect(() => {
    fetchMyCases();
  }, []);

  const fetchMyCases = async () => {
    try {
      const token = localStorage.getItem('token');
      // Obtener solo casos no históricos (casos activos)
      const response = await fetch(`${process.env.REACT_APP_API_URL}/family-cases/?limit=1000`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const allData = await response.json();
      // Filtrar solo casos no históricos en el frontend
      const activeCases = allData.filter(c => !c.is_historical);
      setCases(activeCases);
    } catch (error) {
      console.error('Error al cargar casos:', error);
    } finally {
      setLoading(false);
    }
  };

  const generateCaseNumber = () => {
    const prefix = {
      'custodia': 'CUS',
      'pension_alimenticia': 'PEN',
      'divorcio': 'DIV',
      'regimen_visitas': 'REG'
    };
    const timestamp = Date.now();
    return `${prefix[caseType]}-2025-${timestamp}`;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    const form = new FormData(e.target);
    const caseVariables = {};
    let evidences = [];

    // Recopilar variables según el tipo de caso
    if (caseType === 'custodia') {
      caseVariables.num_menores = parseInt(form.get('num_menores'));
      caseVariables.edades_menores = form.get('edades_menores').split(',').map(e => parseInt(e.trim()));
      caseVariables.situacion_economica_padre = form.get('situacion_economica_padre');
      caseVariables.situacion_economica_madre = form.get('situacion_economica_madre');
      caseVariables.antecedentes_violencia = form.get('antecedentes_violencia') === 'true';
      caseVariables.estabilidad_emocional_padre = form.get('estabilidad_emocional_padre');
      caseVariables.estabilidad_emocional_madre = form.get('estabilidad_emocional_madre');
      caseVariables.disponibilidad_tiempo_padre = form.get('disponibilidad_tiempo_padre');
      caseVariables.disponibilidad_tiempo_madre = form.get('disponibilidad_tiempo_madre');
      caseVariables.preferencia_menor = form.get('preferencia_menor') || null;
      caseVariables.duracion_matrimonio = parseInt(form.get('duracion_matrimonio'));
      caseVariables.vivienda_adecuada_padre = form.get('vivienda_adecuada_padre') === 'true';
      caseVariables.vivienda_adecuada_madre = form.get('vivienda_adecuada_madre') === 'true';
      caseVariables.apoyo_familiar_padre = form.get('apoyo_familiar_padre');
      caseVariables.apoyo_familiar_madre = form.get('apoyo_familiar_madre');
    } else if (caseType === 'pension_alimenticia') {
      caseVariables.num_hijos = parseInt(form.get('num_hijos'));
      caseVariables.edades_hijos = form.get('edades_hijos').split(',').map(e => parseInt(e.trim()));
      caseVariables.ingresos_mensuales_padre = parseFloat(form.get('ingresos_mensuales_padre'));
      caseVariables.ingresos_mensuales_madre = parseFloat(form.get('ingresos_mensuales_madre'));
      caseVariables.gastos_mensuales_menores = parseFloat(form.get('gastos_mensuales_menores'));
      caseVariables.custodia_actual = form.get('custodia_actual');
      caseVariables.necesidades_especiales = form.get('necesidades_especiales') === 'true';
      caseVariables.padre_cumple_pension_actual = form.get('padre_cumple_pension_actual') === 'true';
    } else if (caseType === 'divorcio') {
      caseVariables.duracion_matrimonio = parseInt(form.get('duracion_matrimonio'));
      caseVariables.tiene_hijos = form.get('tiene_hijos') === 'true';
      if (caseVariables.tiene_hijos) {
        caseVariables.num_hijos = parseInt(form.get('num_hijos_div'));
        caseVariables.edades_hijos = form.get('edades_hijos_div').split(',').map(e => parseInt(e.trim()));
      }
      caseVariables.tipo_divorcio = form.get('tipo_divorcio');
      caseVariables.bienes_compartidos = form.get('bienes_compartidos') === 'true';
      caseVariables.violencia_domestica = form.get('violencia_domestica') === 'true';
      caseVariables.adulterio = form.get('adulterio') === 'true';
      caseVariables.abandono_hogar = form.get('abandono_hogar') === 'true';
    }

    // Evidencias
    const evidenciasText = form.get('evidencias');
    if (evidenciasText) {
      evidences.push(...evidenciasText.split('\n').filter(e => e.trim()));
    }

    const caseData = {
      case_number: generateCaseNumber(),
      case_type: caseType,
      plaintiff_name: form.get('plaintiff_name'),
      defendant_name: form.get('defendant_name'),
      description: form.get('description'),
      filing_date: new Date().toISOString(),
      case_variables: caseVariables,
      evidences: evidences
    };

    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`${process.env.REACT_APP_API_URL}/family-cases/`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(caseData)
      });

      if (response.ok) {
        alert('Caso creado exitosamente');
        setView('list');
        fetchMyCases();
        e.target.reset();
      } else {
        const error = await response.json();
        alert(`Error: ${error.detail}`);
      }
    } catch (error) {
      console.error('Error al crear caso:', error);
      alert('Error al crear el caso');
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
      'pendiente': 'Pendiente de Asignación',
      'en_analisis': 'En Análisis por Juez',
      'resuelto': 'Resuelto'
    };
    return labels[status] || status;
  };

  if (loading && view === 'list') {
    return (
      <div className="lawyer-cases-container">
        <div className="loading">Cargando casos...</div>
      </div>
    );
  }

  return (
    <div className="lawyer-cases-container">
      <div className="lawyer-header">
        <h2>Gestión de Casos</h2>
        <p className="subtitle">Crea y gestiona casos de familia para tus clientes</p>
      </div>

      {/* Navegación */}
      <div className="view-toggle">
        <button
          className={`toggle-btn ${view === 'list' ? 'active' : ''}`}
          onClick={() => setView('list')}
        >
          Mis Casos ({cases.length})
        </button>
        <button
          className={`toggle-btn ${view === 'create' ? 'active' : ''}`}
          onClick={() => setView('create')}
        >
          Crear Nuevo Caso
        </button>
      </div>

      {/* Vista de Lista */}
      {view === 'list' && (
        <div className="cases-list-view">
          {cases.length === 0 ? (
            <div className="no-cases">
              <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <rect x="2" y="7" width="20" height="14" rx="2" ry="2"/>
                <path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>
              </svg>
              <p>No tienes casos creados</p>
              <button className="create-first-btn" onClick={() => setView('create')}>
                Crear mi primer caso
              </button>
            </div>
          ) : (
            <div className="cases-grid">
              {cases.map(caseItem => (
                <div key={caseItem.id} className="case-card">
                  <div className="case-card-header">
                    <span className="case-number">{caseItem.case_number}</span>
                    <span className={`status-badge status-${caseItem.status}`}>
                      {getStatusLabel(caseItem.status)}
                    </span>
                  </div>
                  <div className="case-card-body">
                    <div className="case-type">{getCaseTypeLabel(caseItem.case_type)}</div>
                    <div className="case-parties">
                      <div className="party">
                        <label>Demandante:</label>
                        <span>{caseItem.plaintiff_name}</span>
                      </div>
                      <div className="party">
                        <label>Demandado:</label>
                        <span>{caseItem.defendant_name}</span>
                      </div>
                    </div>
                    <div className="case-description">{caseItem.description}</div>
                    <div className="case-date">
                      Presentado: {new Date(caseItem.filing_date).toLocaleDateString()}
                    </div>
                    {caseItem.resolution_date && (
                      <div className="case-date">
                        Resuelto: {new Date(caseItem.resolution_date).toLocaleDateString()}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Vista de Creación */}
      {view === 'create' && (
        <div className="create-case-view">
          <div className="form-card">
            <h3>Nuevo Caso de Familia</h3>

            <form onSubmit={handleSubmit}>
              {/* Tipo de Caso */}
              <div className="form-section">
                <h4>Tipo de Caso</h4>
                <div className="form-group">
                  <select
                    value={caseType}
                    onChange={(e) => setCaseType(e.target.value)}
                    className="case-type-select"
                  >
                    <option value="custodia">Custodia de Menores</option>
                    <option value="pension_alimenticia">Pensión Alimenticia</option>
                    <option value="divorcio">Divorcio</option>
                  </select>
                </div>
              </div>

              {/* Información General */}
              <div className="form-section">
                <h4>Información General</h4>
                <div className="form-row">
                  <div className="form-group">
                    <label>Nombre del Demandante *</label>
                    <input type="text" name="plaintiff_name" required />
                  </div>
                  <div className="form-group">
                    <label>Nombre del Demandado *</label>
                    <input type="text" name="defendant_name" required />
                  </div>
                </div>
                <div className="form-group">
                  <label>Descripción del Caso *</label>
                  <textarea name="description" rows="3" required></textarea>
                </div>
              </div>

              {/* Variables según tipo de caso - CUSTODIA */}
              {caseType === 'custodia' && (
                <div className="form-section">
                  <h4>Detalles del Caso de Custodia</h4>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Número de Menores *</label>
                      <input type="number" name="num_menores" min="1" required />
                    </div>
                    <div className="form-group">
                      <label>Edades (separadas por coma) *</label>
                      <input type="text" name="edades_menores" placeholder="Ej: 5, 8, 12" required />
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Situación Económica Padre *</label>
                      <select name="situacion_economica_padre" required>
                        <option value="precaria">Precaria</option>
                        <option value="baja">Baja</option>
                        <option value="estable">Estable</option>
                        <option value="buena">Buena</option>
                        <option value="alta">Alta</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label>Situación Económica Madre *</label>
                      <select name="situacion_economica_madre" required>
                        <option value="precaria">Precaria</option>
                        <option value="baja">Baja</option>
                        <option value="estable">Estable</option>
                        <option value="buena">Buena</option>
                        <option value="alta">Alta</option>
                      </select>
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Estabilidad Emocional Padre *</label>
                      <select name="estabilidad_emocional_padre" required>
                        <option value="baja">Baja</option>
                        <option value="media">Media</option>
                        <option value="alta">Alta</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label>Estabilidad Emocional Madre *</label>
                      <select name="estabilidad_emocional_madre" required>
                        <option value="baja">Baja</option>
                        <option value="media">Media</option>
                        <option value="alta">Alta</option>
                      </select>
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Disponibilidad de Tiempo Padre *</label>
                      <select name="disponibilidad_tiempo_padre" required>
                        <option value="baja">Baja</option>
                        <option value="media">Media</option>
                        <option value="alta">Alta</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label>Disponibilidad de Tiempo Madre *</label>
                      <select name="disponibilidad_tiempo_madre" required>
                        <option value="baja">Baja</option>
                        <option value="media">Media</option>
                        <option value="alta">Alta</option>
                      </select>
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Vivienda Adecuada Padre *</label>
                      <select name="vivienda_adecuada_padre" required>
                        <option value="true">Sí</option>
                        <option value="false">No</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label>Vivienda Adecuada Madre *</label>
                      <select name="vivienda_adecuada_madre" required>
                        <option value="true">Sí</option>
                        <option value="false">No</option>
                      </select>
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Apoyo Familiar Padre *</label>
                      <select name="apoyo_familiar_padre" required>
                        <option value="bajo">Bajo</option>
                        <option value="medio">Medio</option>
                        <option value="alto">Alto</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label>Apoyo Familiar Madre *</label>
                      <select name="apoyo_familiar_madre" required>
                        <option value="bajo">Bajo</option>
                        <option value="medio">Medio</option>
                        <option value="alto">Alto</option>
                      </select>
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Antecedentes de Violencia *</label>
                      <select name="antecedentes_violencia" required>
                        <option value="false">No</option>
                        <option value="true">Sí</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label>Duración del Matrimonio (años) *</label>
                      <input type="number" name="duracion_matrimonio" min="1" required />
                    </div>
                  </div>

                  <div className="form-group">
                    <label>Preferencia del Menor (si aplica)</label>
                    <select name="preferencia_menor">
                      <option value="">Sin preferencia declarada</option>
                      <option value="padre">Padre</option>
                      <option value="madre">Madre</option>
                      <option value="sin_preferencia">Sin preferencia</option>
                    </select>
                  </div>
                </div>
              )}

              {/* Variables según tipo de caso - PENSION */}
              {caseType === 'pension_alimenticia' && (
                <div className="form-section">
                  <h4>Detalles del Caso de Pensión Alimenticia</h4>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Número de Hijos *</label>
                      <input type="number" name="num_hijos" min="1" required />
                    </div>
                    <div className="form-group">
                      <label>Edades (separadas por coma) *</label>
                      <input type="text" name="edades_hijos" placeholder="Ej: 5, 8, 12" required />
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Ingresos Mensuales Padre ($) *</label>
                      <input type="number" name="ingresos_mensuales_padre" step="0.01" required />
                    </div>
                    <div className="form-group">
                      <label>Ingresos Mensuales Madre ($) *</label>
                      <input type="number" name="ingresos_mensuales_madre" step="0.01" required />
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Gastos Mensuales de los Menores ($) *</label>
                      <input type="number" name="gastos_mensuales_menores" step="0.01" required />
                    </div>
                    <div className="form-group">
                      <label>Custodia Actual *</label>
                      <select name="custodia_actual" required>
                        <option value="madre">Madre</option>
                        <option value="padre">Padre</option>
                        <option value="compartida">Compartida</option>
                      </select>
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Necesidades Especiales *</label>
                      <select name="necesidades_especiales" required>
                        <option value="false">No</option>
                        <option value="true">Sí</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label>¿Padre cumple pensión actual? *</label>
                      <select name="padre_cumple_pension_actual" required>
                        <option value="true">Sí</option>
                        <option value="false">No</option>
                      </select>
                    </div>
                  </div>
                </div>
              )}

              {/* Variables según tipo de caso - DIVORCIO */}
              {caseType === 'divorcio' && (
                <div className="form-section">
                  <h4>Detalles del Caso de Divorcio</h4>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Duración del Matrimonio (años) *</label>
                      <input type="number" name="duracion_matrimonio" min="1" required />
                    </div>
                    <div className="form-group">
                      <label>Tipo de Divorcio *</label>
                      <select name="tipo_divorcio" required>
                        <option value="mutuo_acuerdo">Mutuo Acuerdo</option>
                        <option value="contencioso">Contencioso</option>
                      </select>
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>¿Tienen Hijos? *</label>
                      <select name="tiene_hijos" required>
                        <option value="false">No</option>
                        <option value="true">Sí</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label>Bienes Compartidos *</label>
                      <select name="bienes_compartidos" required>
                        <option value="false">No</option>
                        <option value="true">Sí</option>
                      </select>
                    </div>
                  </div>

                  <div className="form-group">
                    <label>Si tienen hijos - Número de Hijos</label>
                    <input type="number" name="num_hijos_div" min="1" />
                  </div>

                  <div className="form-group">
                    <label>Si tienen hijos - Edades (separadas por coma)</label>
                    <input type="text" name="edades_hijos_div" placeholder="Ej: 5, 8, 12" />
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Violencia Doméstica *</label>
                      <select name="violencia_domestica" required>
                        <option value="false">No</option>
                        <option value="true">Sí</option>
                      </select>
                    </div>
                    <div className="form-group">
                      <label>Adulterio *</label>
                      <select name="adulterio" required>
                        <option value="false">No</option>
                        <option value="true">Sí</option>
                      </select>
                    </div>
                  </div>

                  <div className="form-group">
                    <label>Abandono del Hogar *</label>
                    <select name="abandono_hogar" required>
                      <option value="false">No</option>
                      <option value="true">Sí</option>
                    </select>
                  </div>
                </div>
              )}

              {/* Evidencias */}
              <div className="form-section">
                <h4>Evidencias</h4>
                <div className="form-group">
                  <label>Lista de Evidencias (una por línea)</label>
                  <textarea
                    name="evidencias"
                    rows="5"
                    placeholder="Ej:&#10;Informe psicológico&#10;Certificados de ingresos&#10;Informe social"
                  ></textarea>
                </div>
              </div>

              {/* Botones */}
              <div className="form-actions">
                <button type="button" className="btn-cancel" onClick={() => setView('list')}>
                  Cancelar
                </button>
                <button type="submit" className="btn-submit">
                  Crear Caso
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default LawyerCases;
