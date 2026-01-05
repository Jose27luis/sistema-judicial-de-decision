"""
Motor de Inferencia para Sistema Experto Legal
Basado en Razonamiento Basado en Casos (CBR - Case-Based Reasoning)
"""
from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session
from app.models.family_case import FamilyCase, FamilyCaseType, CustodyVerdict
from app.schemas.family_case import SimilarCaseResponse, VerdictSuggestion, FamilyCaseResponse
import statistics


class InferenceEngine:
    """
    Motor de inferencia que utiliza casos históricos para sugerir sentencias
    """

    def __init__(self, db: Session):
        self.db = db

    def calculate_similarity(self, case1_vars: Dict[str, Any], case2_vars: Dict[str, Any]) -> Tuple[float, List[str]]:
        """
        Calcula la similitud entre dos casos basándose en sus variables
        Retorna: (puntuación de similitud 0-1, lista de variables que coinciden)
        """
        if not case1_vars or not case2_vars:
            return 0.0, []

        matching_variables = []
        total_score = 0
        total_weight = 0

        # Pesos de importancia para diferentes variables
        variable_weights = {
            "num_menores": 2,
            "num_hijos": 2,
            "edades_menores": 3,
            "edades_hijos": 3,
            "situacion_economica_padre": 4,
            "situacion_economica_madre": 4,
            "antecedentes_violencia": 10,
            "violencia_domestica": 10,
            "estabilidad_emocional_padre": 5,
            "estabilidad_emocional_madre": 5,
            "disponibilidad_tiempo_padre": 4,
            "disponibilidad_tiempo_madre": 4,
            "preferencia_menor": 6,
            "vivienda_adecuada_padre": 3,
            "vivienda_adecuada_madre": 3,
            "apoyo_familiar_padre": 3,
            "apoyo_familiar_madre": 3,
            "ingresos_mensuales_padre": 4,
            "ingresos_mensuales_madre": 4,
            "gastos_mensuales_menores": 3,
            "necesidades_especiales": 5,
            "duracion_matrimonio": 2,
            "tipo_divorcio": 4,
            "bienes_compartidos": 2
        }

        # Comparar cada variable común
        common_keys = set(case1_vars.keys()) & set(case2_vars.keys())

        for key in common_keys:
            weight = variable_weights.get(key, 1)
            value1 = case1_vars[key]
            value2 = case2_vars[key]

            # Calcular similitud según el tipo de dato
            if isinstance(value1, bool) and isinstance(value2, bool):
                # Variables booleanas: coinciden o no
                if value1 == value2:
                    total_score += weight
                    matching_variables.append(key)
                total_weight += weight

            elif isinstance(value1, (int, float)) and isinstance(value2, (int, float)):
                # Variables numéricas: similitud basada en cercanía
                if value1 == 0 and value2 == 0:
                    similarity = 1.0
                else:
                    max_val = max(abs(value1), abs(value2))
                    if max_val == 0:
                        similarity = 1.0
                    else:
                        difference = abs(value1 - value2)
                        similarity = max(0, 1 - (difference / max_val))

                if similarity > 0.7:  # Considerar match si similarity > 70%
                    matching_variables.append(key)

                total_score += weight * similarity
                total_weight += weight

            elif isinstance(value1, str) and isinstance(value2, str):
                # Variables categóricas: coinciden o no
                if value1.lower() == value2.lower():
                    total_score += weight
                    matching_variables.append(key)
                total_weight += weight

            elif isinstance(value1, list) and isinstance(value2, list):
                # Listas (ej: edades): comparar longitud y valores
                if len(value1) == len(value2):
                    total_score += weight * 0.5
                    # Comparar valores promedio
                    if value1 and value2:
                        avg1 = sum(value1) / len(value1)
                        avg2 = sum(value2) / len(value2)
                        max_avg = max(avg1, avg2)
                        if max_avg > 0:
                            similarity = max(0, 1 - abs(avg1 - avg2) / max_avg)
                            total_score += weight * 0.5 * similarity
                            if similarity > 0.7:
                                matching_variables.append(key)
                total_weight += weight

        # Normalizar puntuación
        if total_weight > 0:
            final_score = total_score / total_weight
        else:
            final_score = 0.0

        return round(final_score, 3), matching_variables

    def find_similar_cases(
        self,
        case_type: FamilyCaseType,
        case_variables: Dict[str, Any],
        limit: int = 5
    ) -> List[SimilarCaseResponse]:
        """
        Encuentra casos históricos similares
        """
        # Obtener todos los casos históricos del mismo tipo
        historical_cases = self.db.query(FamilyCase).filter(
            FamilyCase.case_type == case_type,
            FamilyCase.is_historical == True,
            FamilyCase.verdict_reasoning.isnot(None)
        ).all()

        if not historical_cases:
            return []

        # Calcular similitud con cada caso histórico
        similarities = []
        for hist_case in historical_cases:
            similarity_score, matching_vars = self.calculate_similarity(
                case_variables,
                hist_case.case_variables or {}
            )

            if similarity_score > 0:  # Solo incluir casos con alguna similitud
                similarities.append({
                    "case": hist_case,
                    "similarity_score": similarity_score,
                    "matching_variables": matching_vars
                })

        # Ordenar por similitud descendente
        similarities.sort(key=lambda x: x["similarity_score"], reverse=True)

        # Retornar los top N casos
        result = []
        for sim in similarities[:limit]:
            result.append(SimilarCaseResponse(
                case=FamilyCaseResponse.from_orm(sim["case"]),
                similarity_score=sim["similarity_score"],
                matching_variables=sim["matching_variables"]
            ))

        return result

    def suggest_verdict(
        self,
        case_type: FamilyCaseType,
        case_variables: Dict[str, Any],
        num_similar_cases: int = 10
    ) -> VerdictSuggestion:
        """
        Sugiere una sentencia basándose en casos similares
        """
        # Encontrar casos similares
        similar_cases = self.find_similar_cases(case_type, case_variables, num_similar_cases)

        if not similar_cases:
            return VerdictSuggestion(
                suggested_custody=None,
                suggested_alimony=None,
                suggested_visitation=None,
                reasoning="No se encontraron casos históricos similares para hacer una sugerencia.",
                confidence=0.0,
                similar_cases=[],
                case_count=0
            )

        # Analizar sentencias de casos similares
        custody_votes = []
        alimony_values = []
        visitation_votes = []
        confidences = []

        for similar in similar_cases:
            case = similar.case
            weight = similar.similarity_score  # Ponderar por similitud

            # Recopilar votos de custodia
            if case.verdict_custody:
                custody_votes.append((case.verdict_custody, weight))

            # Recopilar valores de pensión
            if case.verdict_alimony:
                alimony_values.append((case.verdict_alimony, weight))

            # Recopilar régimen de visitas
            if case.verdict_visitation:
                visitation_votes.append((case.verdict_visitation, weight))

            # Recopilar confianzas
            if case.verdict_confidence:
                confidences.append(case.verdict_confidence * weight)

        # Determinar custodia sugerida (voto ponderado)
        suggested_custody = None
        if custody_votes:
            custody_scores = {}
            for custody, weight in custody_votes:
                if custody not in custody_scores:
                    custody_scores[custody] = 0
                custody_scores[custody] += weight

            suggested_custody = max(custody_scores.items(), key=lambda x: x[1])[0]

        # Calcular pensión sugerida (promedio ponderado)
        suggested_alimony = None
        if alimony_values:
            total_weight = sum(w for _, w in alimony_values)
            if total_weight > 0:
                weighted_sum = sum(val * w for val, w in alimony_values)
                suggested_alimony = round(weighted_sum / total_weight, 2)

        # Determinar régimen de visitas sugerido (voto ponderado)
        suggested_visitation = None
        if visitation_votes:
            visitation_scores = {}
            for visitation, weight in visitation_votes:
                if visitation not in visitation_scores:
                    visitation_scores[visitation] = 0
                visitation_scores[visitation] += weight

            suggested_visitation = max(visitation_scores.items(), key=lambda x: x[1])[0]

        # Calcular confianza de la sugerencia
        if confidences and similar_cases:
            # Confianza basada en:
            # 1. Similitud promedio de los casos
            # 2. Número de casos similares
            # 3. Confianza promedio de los casos históricos
            avg_similarity = statistics.mean([sc.similarity_score for sc in similar_cases])
            case_count_factor = min(1.0, len(similar_cases) / 10)  # Máximo en 10 casos
            avg_confidence = statistics.mean(confidences) / statistics.mean([sc.similarity_score for sc in similar_cases])

            confidence = (avg_similarity * 0.4 + case_count_factor * 0.3 + avg_confidence * 0.3)
        else:
            confidence = 0.0

        # Generar razonamiento
        reasoning = self._generate_reasoning(
            case_type,
            similar_cases,
            suggested_custody,
            suggested_alimony,
            suggested_visitation
        )

        return VerdictSuggestion(
            suggested_custody=suggested_custody,
            suggested_alimony=suggested_alimony,
            suggested_visitation=suggested_visitation,
            reasoning=reasoning,
            confidence=round(confidence, 2),
            similar_cases=similar_cases[:5],  # Mostrar top 5 en respuesta
            case_count=len(similar_cases)
        )

    def _generate_reasoning(
        self,
        case_type: FamilyCaseType,
        similar_cases: List[SimilarCaseResponse],
        custody: CustodyVerdict,
        alimony: float,
        visitation: str
    ) -> str:
        """
        Genera el razonamiento legal basado en casos similares
        """
        if not similar_cases:
            return "No se encontraron casos históricos similares."

        reasoning_parts = []

        # Introducción
        reasoning_parts.append(
            f"Basándose en el análisis de {len(similar_cases)} casos históricos similares "
            f"(similitud promedio: {statistics.mean([sc.similarity_score for sc in similar_cases]):.0%}), "
            f"se sugiere la siguiente resolución:"
        )

        # Custodia
        if custody:
            custody_cases = [sc for sc in similar_cases if sc.case.verdict_custody == custody]
            percentage = (len(custody_cases) / len(similar_cases)) * 100
            reasoning_parts.append(
                f"\n\nCustodia: Se sugiere otorgar la custodia a {custody.value}. "
                f"En el {percentage:.0f}% de los casos similares analizados, "
                f"se otorgó la custodia a {custody.value}."
            )

        # Pensión
        if alimony:
            reasoning_parts.append(
                f"\n\nPensión alimenticia: Se sugiere un monto de ${alimony:.2f} mensuales, "
                f"basándose en el promedio ponderado de casos similares."
            )

        # Visitas
        if visitation:
            reasoning_parts.append(
                f"\n\nRégimen de visitas: Se sugiere '{visitation}' "
                f"como régimen de visitas más apropiado según casos precedentes."
            )

        # Variables más relevantes
        if similar_cases:
            all_matching_vars = []
            for sc in similar_cases[:3]:
                all_matching_vars.extend(sc.matching_variables)

            if all_matching_vars:
                # Contar frecuencia de variables
                var_counts = {}
                for var in all_matching_vars:
                    var_counts[var] = var_counts.get(var, 0) + 1

                # Obtener las 3 más frecuentes
                top_vars = sorted(var_counts.items(), key=lambda x: x[1], reverse=True)[:3]
                var_names = [var[0] for var in top_vars]

                reasoning_parts.append(
                    f"\n\nVariables clave consideradas: {', '.join(var_names)}."
                )

        return "".join(reasoning_parts)


def get_inference_engine(db: Session) -> InferenceEngine:
    """
    Función helper para obtener una instancia del motor de inferencia
    """
    return InferenceEngine(db)
