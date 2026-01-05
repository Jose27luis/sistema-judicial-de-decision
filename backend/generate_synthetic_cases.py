#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para generar 200 casos sintéticos de familia
"""
import random
from datetime import datetime, timedelta
import json

# Configuración
NUM_CASES = 200

# Listas de datos para generar casos realistas
NOMBRES_HOMBRES = [
    "Juan", "Carlos", "Miguel", "José", "Luis", "Pedro", "Antonio", "Francisco",
    "Manuel", "Rafael", "Roberto", "Fernando", "Eduardo", "Ricardo", "Alberto"
]

NOMBRES_MUJERES = [
    "María", "Ana", "Carmen", "Rosa", "Isabel", "Laura", "Patricia", "Gabriela",
    "Sofía", "Elena", "Lucía", "Andrea", "Valeria", "Diana", "Natalia"
]

APELLIDOS = [
    "García", "Rodríguez", "Martínez", "López", "González", "Pérez", "Sánchez",
    "Ramírez", "Torres", "Flores", "Rivera", "Gómez", "Díaz", "Cruz", "Morales"
]

SITUACION_ECONOMICA = ["precaria", "baja", "estable", "buena", "alta"]
ESTABILIDAD_EMOCIONAL = ["baja", "media", "alta"]
DISPONIBILIDAD_TIEMPO = ["baja", "media", "alta"]
REGIMEN_VISITAS = [
    "fines_semana_alternos",
    "un_dia_semana_y_fin_semana_alterno",
    "dias_especificos_acordados",
    "visita_supervisada",
    "sin_restricciones"
]

def generar_nombre_completo(genero):
    """Genera nombre completo aleatorio"""
    if genero == "M":
        nombre = random.choice(NOMBRES_HOMBRES)
    else:
        nombre = random.choice(NOMBRES_MUJERES)
    apellido1 = random.choice(APELLIDOS)
    apellido2 = random.choice(APELLIDOS)
    return f"{nombre} {apellido1} {apellido2}"

def generar_fecha_aleatoria(años_atras_min=1, años_atras_max=5):
    """Genera fecha aleatoria en el pasado"""
    dias_atras = random.randint(años_atras_min * 365, años_atras_max * 365)
    return datetime.now() - timedelta(days=dias_atras)

def generar_caso_custodia():
    """Genera un caso de custodia de menores"""
    num_menores = random.randint(1, 3)
    edades_menores = [random.randint(1, 17) for _ in range(num_menores)]

    padre = generar_nombre_completo("M")
    madre = generar_nombre_completo("F")

    sit_eco_padre = random.choice(SITUACION_ECONOMICA)
    sit_eco_madre = random.choice(SITUACION_ECONOMICA)

    antecedentes_violencia = random.choices([True, False], weights=[0.2, 0.8])[0]

    estab_padre = random.choice(ESTABILIDAD_EMOCIONAL)
    estab_madre = random.choice(ESTABILIDAD_EMOCIONAL)

    disp_padre = random.choice(DISPONIBILIDAD_TIEMPO)
    disp_madre = random.choice(DISPONIBILIDAD_TIEMPO)

    # Preferencia del menor (si es mayor de 12 años)
    preferencia_menor = None
    if max(edades_menores) >= 12:
        preferencia_menor = random.choice(["padre", "madre", "sin_preferencia"])

    duracion_matrimonio = random.randint(3, 20)

    variables = {
        "num_menores": num_menores,
        "edades_menores": edades_menores,
        "situacion_economica_padre": sit_eco_padre,
        "situacion_economica_madre": sit_eco_madre,
        "antecedentes_violencia": antecedentes_violencia,
        "estabilidad_emocional_padre": estab_padre,
        "estabilidad_emocional_madre": estab_madre,
        "disponibilidad_tiempo_padre": disp_padre,
        "disponibilidad_tiempo_madre": disp_madre,
        "preferencia_menor": preferencia_menor,
        "duracion_matrimonio": duracion_matrimonio,
        "vivienda_adecuada_padre": random.choice([True, False]),
        "vivienda_adecuada_madre": random.choice([True, False]),
        "apoyo_familiar_padre": random.choice(["bajo", "medio", "alto"]),
        "apoyo_familiar_madre": random.choice(["bajo", "medio", "alto"])
    }

    # Generar evidencias
    evidencias = []
    if random.random() > 0.3:
        evidencias.append("Informe psicológico")
    if random.random() > 0.4:
        evidencias.append("Informe social")
    if random.random() > 0.5:
        evidencias.append("Certificados de ingresos")
    if antecedentes_violencia:
        evidencias.append("Denuncia por violencia")

    # Determinar sentencia (lógica simplificada)
    puntos_padre = 0
    puntos_madre = 0

    # Economía
    puntos_padre += SITUACION_ECONOMICA.index(sit_eco_padre)
    puntos_madre += SITUACION_ECONOMICA.index(sit_eco_madre)

    # Estabilidad emocional
    puntos_padre += ESTABILIDAD_EMOCIONAL.index(estab_padre) * 2
    puntos_madre += ESTABILIDAD_EMOCIONAL.index(estab_madre) * 2

    # Disponibilidad
    puntos_padre += DISPONIBILIDAD_TIEMPO.index(disp_padre) * 3
    puntos_madre += DISPONIBILIDAD_TIEMPO.index(disp_madre) * 3

    # Violencia (peso fuerte)
    if antecedentes_violencia:
        if random.random() > 0.5:  # 50% padre, 50% madre
            puntos_padre -= 10
        else:
            puntos_madre -= 10

    # Preferencia del menor
    if preferencia_menor == "padre":
        puntos_padre += 3
    elif preferencia_menor == "madre":
        puntos_madre += 3

    # Vivienda
    if variables["vivienda_adecuada_padre"]:
        puntos_padre += 2
    if variables["vivienda_adecuada_madre"]:
        puntos_madre += 2

    # Determinar custodia
    if abs(puntos_padre - puntos_madre) <= 2:
        custodia = "compartida"
    elif puntos_madre > puntos_padre:
        custodia = "madre"
    else:
        custodia = "padre"

    # Pensión alimenticia
    if custodia == "madre":
        pension = random.randint(300, 800)
    elif custodia == "padre":
        pension = random.randint(300, 800)
    else:  # compartida
        pension = random.randint(200, 500)

    # Régimen de visitas
    if custodia == "compartida":
        regimen = "sin_restricciones"
    else:
        regimen = random.choice(REGIMEN_VISITAS)

    # Razonamiento
    razonamiento = f"Considerando el interés superior del menor, la estabilidad emocional, " \
                   f"económica y la disponibilidad de tiempo de ambas partes, "
    if custodia == "compartida":
        razonamiento += "se determina que la custodia compartida es la mejor opción."
    elif custodia == "madre":
        razonamiento += "se determina que la madre presenta mejores condiciones para ejercer la custodia."
    else:
        razonamiento += "se determina que el padre presenta mejores condiciones para ejercer la custodia."

    # Confianza (basada en qué tan clara es la decisión)
    diferencia = abs(puntos_padre - puntos_madre)
    confianza = min(0.95, 0.60 + (diferencia * 0.05))

    descripcion = f"Caso de custodia de {num_menores} menor{'es' if num_menores > 1 else ''} " \
                  f"de {', '.join(map(str, edades_menores))} años. " \
                  f"Matrimonio de {duracion_matrimonio} años. "
    if antecedentes_violencia:
        descripcion += "Existen antecedentes de violencia. "
    descripcion += f"Ambas partes solicitan la custodia."

    return {
        "case_type": "custodia",
        "plaintiff_name": padre if random.random() > 0.5 else madre,
        "defendant_name": madre if padre else padre,
        "description": descripcion,
        "case_variables": variables,
        "evidences": evidencias,
        "verdict_custody": custodia,
        "verdict_alimony": pension,
        "verdict_visitation": regimen,
        "verdict_reasoning": razonamiento,
        "verdict_confidence": round(confianza, 2)
    }

def generar_caso_pension():
    """Genera un caso de pensión alimenticia"""
    num_hijos = random.randint(1, 3)
    edades_hijos = [random.randint(1, 17) for _ in range(num_hijos)]

    padre = generar_nombre_completo("M")
    madre = generar_nombre_completo("F")

    ingresos_padre = random.randint(800, 5000)
    ingresos_madre = random.randint(600, 4000)
    gastos_menores = random.randint(300, 1500) * num_hijos

    variables = {
        "num_hijos": num_hijos,
        "edades_hijos": edades_hijos,
        "ingresos_mensuales_padre": ingresos_padre,
        "ingresos_mensuales_madre": ingresos_madre,
        "gastos_mensuales_menores": gastos_menores,
        "custodia_actual": random.choice(["madre", "padre", "compartida"]),
        "necesidades_especiales": random.choices([True, False], weights=[0.15, 0.85])[0],
        "padre_cumple_pension_actual": random.choices([True, False], weights=[0.6, 0.4])[0]
    }

    evidencias = ["Certificados de ingresos", "Comprobantes de gastos"]
    if variables["necesidades_especiales"]:
        evidencias.append("Certificado médico de necesidades especiales")

    # Cálculo de pensión (30-40% de ingresos del padre)
    porcentaje = 0.30 + (num_hijos * 0.05)
    if variables["necesidades_especiales"]:
        porcentaje += 0.10

    pension_sugerida = int(ingresos_padre * porcentaje)
    pension_sugerida = max(300, min(pension_sugerida, int(ingresos_padre * 0.50)))

    razonamiento = f"Considerando los ingresos del padre (${ingresos_padre}), " \
                   f"los gastos de los {num_hijos} menores (${gastos_menores}), "
    if variables["necesidades_especiales"]:
        razonamiento += "y las necesidades especiales de los menores, "
    razonamiento += f"se establece una pensión alimenticia de ${pension_sugerida} mensuales."

    confianza = 0.75 + random.uniform(0, 0.15)

    descripcion = f"Solicitud de pensión alimenticia para {num_hijos} menor{'es' if num_hijos > 1 else ''} " \
                  f"de {', '.join(map(str, edades_hijos))} años."

    return {
        "case_type": "pension_alimenticia",
        "plaintiff_name": madre if variables["custodia_actual"] in ["madre", "compartida"] else padre,
        "defendant_name": padre if variables["custodia_actual"] in ["madre", "compartida"] else madre,
        "description": descripcion,
        "case_variables": variables,
        "evidences": evidencias,
        "verdict_custody": None,
        "verdict_alimony": pension_sugerida,
        "verdict_visitation": None,
        "verdict_reasoning": razonamiento,
        "verdict_confidence": round(confianza, 2)
    }

def generar_caso_divorcio():
    """Genera un caso de divorcio"""
    padre = generar_nombre_completo("M")
    madre = generar_nombre_completo("F")

    duracion_matrimonio = random.randint(2, 30)
    tiene_hijos = random.choices([True, False], weights=[0.7, 0.3])[0]

    variables = {
        "duracion_matrimonio": duracion_matrimonio,
        "tiene_hijos": tiene_hijos,
        "tipo_divorcio": random.choice(["mutuo_acuerdo", "contencioso"]),
        "bienes_compartidos": random.choice([True, False]),
        "violencia_domestica": random.choices([True, False], weights=[0.15, 0.85])[0],
        "adulterio": random.choices([True, False], weights=[0.20, 0.80])[0],
        "abandono_hogar": random.choices([True, False], weights=[0.15, 0.85])[0]
    }

    if tiene_hijos:
        variables["num_hijos"] = random.randint(1, 3)
        variables["edades_hijos"] = [random.randint(1, 17) for _ in range(variables["num_hijos"])]

    evidencias = ["Acta de matrimonio"]
    if variables["bienes_compartidos"]:
        evidencias.append("Inventario de bienes")
    if variables["violencia_domestica"]:
        evidencias.append("Denuncias por violencia")
    if variables["adulterio"]:
        evidencias.append("Pruebas de adulterio")

    razonamiento = f"Considerando la duración del matrimonio ({duracion_matrimonio} años) "
    if variables["tipo_divorcio"] == "mutuo_acuerdo":
        razonamiento += "y el mutuo acuerdo de las partes, se declara disuelto el vínculo matrimonial."
    else:
        razonamiento += "y las causales presentadas, se declara disuelto el vínculo matrimonial."

    confianza = 0.85 if variables["tipo_divorcio"] == "mutuo_acuerdo" else 0.70

    descripcion = f"Solicitud de divorcio de matrimonio de {duracion_matrimonio} años. "
    if tiene_hijos:
        descripcion += f"Con {variables['num_hijos']} menor{'es' if variables['num_hijos'] > 1 else ''} de por medio. "
    descripcion += f"Tipo: {variables['tipo_divorcio']}."

    return {
        "case_type": "divorcio",
        "plaintiff_name": random.choice([padre, madre]),
        "defendant_name": madre if padre else padre,
        "description": descripcion,
        "case_variables": variables,
        "evidences": evidencias,
        "verdict_custody": None,
        "verdict_alimony": None,
        "verdict_visitation": None,
        "verdict_reasoning": razonamiento,
        "verdict_confidence": round(confianza, 2)
    }

def generar_casos():
    """Genera 200 casos sintéticos"""
    casos = []

    # Distribución de casos
    num_custodia = 80  # 40%
    num_pension = 70   # 35%
    num_divorcio = 50  # 25%

    print("Generando casos de custodia...")
    for i in range(num_custodia):
        caso = generar_caso_custodia()
        caso["case_number"] = f"CUS-2024-{i+1:04d}"
        caso["filing_date"] = generar_fecha_aleatoria()
        caso["is_historical"] = True
        casos.append(caso)

    print("Generando casos de pensión alimenticia...")
    for i in range(num_pension):
        caso = generar_caso_pension()
        caso["case_number"] = f"PEN-2024-{i+1:04d}"
        caso["filing_date"] = generar_fecha_aleatoria()
        caso["is_historical"] = True
        casos.append(caso)

    print("Generando casos de divorcio...")
    for i in range(num_divorcio):
        caso = generar_caso_divorcio()
        caso["case_number"] = f"DIV-2024-{i+1:04d}"
        caso["filing_date"] = generar_fecha_aleatoria()
        caso["is_historical"] = True
        casos.append(caso)

    # Mezclar casos
    random.shuffle(casos)

    # Asignar fechas de resolución a los casos históricos
    for caso in casos:
        dias_despues = random.randint(30, 180)
        caso["resolution_date"] = caso["filing_date"] + timedelta(days=dias_despues)
        caso["status"] = "resuelto"
        # Convertir fechas a strings para JSON
        caso["filing_date"] = caso["filing_date"].isoformat()
        caso["resolution_date"] = caso["resolution_date"].isoformat()

    return casos

def main():
    print("="*60)
    print("Generador de Casos Sintéticos de Familia")
    print("="*60)

    casos = generar_casos()

    # Guardar en archivo JSON
    output_file = "synthetic_family_cases.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(casos, f, ensure_ascii=False, indent=2)

    print(f"\n[OK] {len(casos)} casos generados exitosamente")
    print(f"[OK] Guardados en: {output_file}")

    # Estadísticas
    print("\nEstadísticas:")
    print(f"  - Casos de custodia: {sum(1 for c in casos if c['case_type'] == 'custodia')}")
    print(f"  - Casos de pensión: {sum(1 for c in casos if c['case_type'] == 'pension_alimenticia')}")
    print(f"  - Casos de divorcio: {sum(1 for c in casos if c['case_type'] == 'divorcio')}")

if __name__ == "__main__":
    main()
