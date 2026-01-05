-- Migración: Agregar tablas para documentos y evaluaciones psicológicas
-- Fecha: 2025-10-12
-- Descripción: Crea las tablas documents y psychological_evaluations

-- Tabla de evaluaciones psicológicas
CREATE TABLE IF NOT EXISTS psychological_evaluations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    case_id INT NOT NULL,
    evaluator_name VARCHAR(255) NOT NULL COMMENT 'Nombre del psicólogo evaluador',
    evaluation_date DATETIME NOT NULL COMMENT 'Fecha de la evaluación',

    -- Evaluación del padre
    father_emotional_stability FLOAT NULL COMMENT 'Estabilidad emocional del padre (0-10)',
    father_parenting_skills FLOAT NULL COMMENT 'Habilidades parentales del padre (0-10)',
    father_bond_with_children FLOAT NULL COMMENT 'Vínculo del padre con los hijos (0-10)',
    father_notes TEXT NULL COMMENT 'Notas adicionales sobre el padre',

    -- Evaluación de la madre
    mother_emotional_stability FLOAT NULL COMMENT 'Estabilidad emocional de la madre (0-10)',
    mother_parenting_skills FLOAT NULL COMMENT 'Habilidades parentales de la madre (0-10)',
    mother_bond_with_children FLOAT NULL COMMENT 'Vínculo de la madre con los hijos (0-10)',
    mother_notes TEXT NULL COMMENT 'Notas adicionales sobre la madre',

    -- Evaluación de los menores
    children_wellbeing FLOAT NULL COMMENT 'Bienestar general de los menores (0-10)',
    children_preference VARCHAR(100) NULL COMMENT 'Preferencia de los menores: padre/madre/sin preferencia',
    children_notes TEXT NULL COMMENT 'Notas adicionales sobre los menores',

    -- Recomendaciones
    recommendation TEXT NOT NULL COMMENT 'Recomendación profesional del psicólogo',
    custody_recommendation VARCHAR(100) NULL COMMENT 'Custodia recomendada: madre/padre/compartida/tercero',

    -- Metadatos
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    -- Claves foráneas
    FOREIGN KEY (case_id) REFERENCES family_cases(id) ON DELETE CASCADE,

    -- Índices
    INDEX idx_case_id (case_id),
    INDEX idx_evaluation_date (evaluation_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Evaluaciones psicológicas de casos familiares';


-- Tabla de documentos
CREATE TABLE IF NOT EXISTS documents (
    id INT AUTO_INCREMENT PRIMARY KEY,
    case_id INT NOT NULL,
    uploaded_by INT NOT NULL,

    document_type ENUM(
        'demanda',
        'contestacion',
        'prueba',
        'informe_psicologico',
        'certificado',
        'sentencia',
        'otro'
    ) NOT NULL COMMENT 'Tipo de documento',

    title VARCHAR(255) NOT NULL COMMENT 'Título del documento',
    description TEXT NULL COMMENT 'Descripción del documento',
    file_path VARCHAR(500) NOT NULL COMMENT 'Ruta del archivo en el servidor',
    file_name VARCHAR(255) NOT NULL COMMENT 'Nombre original del archivo',
    file_size INT NULL COMMENT 'Tamaño del archivo en bytes',
    mime_type VARCHAR(100) NULL COMMENT 'Tipo MIME del archivo',

    -- Metadatos
    upload_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    -- Claves foráneas
    FOREIGN KEY (case_id) REFERENCES family_cases(id) ON DELETE CASCADE,
    FOREIGN KEY (uploaded_by) REFERENCES users(id) ON DELETE CASCADE,

    -- Índices
    INDEX idx_case_id (case_id),
    INDEX idx_uploaded_by (uploaded_by),
    INDEX idx_document_type (document_type),
    INDEX idx_upload_date (upload_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='Documentos asociados a casos familiares';


-- Crear directorio para almacenamiento de archivos (comentario informativo)
-- Los archivos se guardarán en: backend/uploads/documents/case_{case_id}/

-- Verificar que las tablas se crearon correctamente
SELECT 'Tabla psychological_evaluations creada exitosamente' AS status
WHERE EXISTS (
    SELECT 1 FROM information_schema.tables
    WHERE table_schema = DATABASE()
    AND table_name = 'psychological_evaluations'
);

SELECT 'Tabla documents creada exitosamente' AS status
WHERE EXISTS (
    SELECT 1 FROM information_schema.tables
    WHERE table_schema = DATABASE()
    AND table_name = 'documents'
);
