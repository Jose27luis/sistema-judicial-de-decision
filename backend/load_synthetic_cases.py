#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para cargar los casos sintéticos en la base de datos
"""
import json
import sys
from datetime import datetime
from sqlalchemy.orm import Session
from app.database.connection import SessionLocal, engine, Base
from app.models.family_case import FamilyCase, FamilyCaseType, CaseStatus, CustodyVerdict
from app.models.user import User  # Importar User para que SQLAlchemy conozca la tabla

def create_tables():
    """Crear las tablas si no existen"""
    print("Creando tablas en la base de datos...")
    Base.metadata.create_all(bind=engine)
    print("[OK] Tablas creadas")

def load_cases_from_json(filename: str):
    """Cargar casos desde archivo JSON"""
    print(f"Leyendo casos desde {filename}...")
    with open(filename, 'r', encoding='utf-8') as f:
        casos = json.load(f)
    print(f"[OK] {len(casos)} casos leidos")
    return casos

def insert_cases(db: Session, casos: list):
    """Insertar casos en la base de datos"""
    print("Insertando casos en la base de datos...")

    inserted = 0
    errors = 0

    for caso in casos:
        try:
            # Mapear tipo de caso
            case_type_map = {
                "custodia": FamilyCaseType.CUSTODIA,
                "pension_alimenticia": FamilyCaseType.PENSION_ALIMENTICIA,
                "divorcio": FamilyCaseType.DIVORCIO
            }

            # Mapear estado
            status_map = {
                "resuelto": CaseStatus.RESUELTO,
                "pendiente": CaseStatus.PENDIENTE,
                "en_analisis": CaseStatus.EN_ANALISIS
            }

            # Mapear custodia
            custody_map = {
                "madre": CustodyVerdict.MADRE,
                "padre": CustodyVerdict.PADRE,
                "compartida": CustodyVerdict.COMPARTIDA,
                None: None
            }

            # Crear objeto FamilyCase
            family_case = FamilyCase(
                case_number=caso.get("case_number"),
                case_type=case_type_map.get(caso.get("case_type")),
                status=status_map.get(caso.get("status"), CaseStatus.RESUELTO),
                plaintiff_name=caso.get("plaintiff_name"),
                defendant_name=caso.get("defendant_name"),
                description=caso.get("description"),
                case_variables=caso.get("case_variables"),
                evidences=caso.get("evidences"),
                verdict_custody=custody_map.get(caso.get("verdict_custody")),
                verdict_alimony=caso.get("verdict_alimony"),
                verdict_visitation=caso.get("verdict_visitation"),
                verdict_reasoning=caso.get("verdict_reasoning"),
                verdict_confidence=caso.get("verdict_confidence"),
                is_historical=caso.get("is_historical", True),
                filing_date=datetime.fromisoformat(caso.get("filing_date")),
                resolution_date=datetime.fromisoformat(caso.get("resolution_date")) if caso.get("resolution_date") else None
            )

            db.add(family_case)
            inserted += 1

            # Commit cada 50 casos para evitar problemas de memoria
            if inserted % 50 == 0:
                db.commit()
                print(f"  Progreso: {inserted}/{len(casos)} casos insertados")

        except Exception as e:
            errors += 1
            print(f"[ERROR] Error al insertar caso {caso.get('case_number')}: {str(e)}")
            continue

    # Commit final
    db.commit()

    print(f"\n[OK] Inserción completada")
    print(f"  - Casos insertados: {inserted}")
    print(f"  - Errores: {errors}")

    return inserted, errors

def main():
    print("="*60)
    print("Carga de Casos Sintéticos en Base de Datos")
    print("="*60)

    # Crear tablas
    create_tables()

    # Cargar casos desde JSON
    casos = load_cases_from_json("synthetic_family_cases.json")

    # Crear sesión de base de datos
    db = SessionLocal()

    try:
        # Insertar casos
        inserted, errors = insert_cases(db, casos)

        # Verificar inserción
        total_in_db = db.query(FamilyCase).count()
        print(f"\nTotal de casos en BD: {total_in_db}")

    except Exception as e:
        print(f"[ERROR] Error general: {str(e)}")
        db.rollback()
    finally:
        db.close()

    print("\n[OK] Proceso completado")

if __name__ == "__main__":
    main()
