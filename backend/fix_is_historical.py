#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para arreglar los casos que tienen is_historical incorrecto
"""
from sqlalchemy.orm import Session
from app.database.connection import SessionLocal
from app.models.user import User  # Importar User primero
from app.models.family_case import FamilyCase

def fix_historical_flag():
    """
    Actualiza los casos que NO deberían ser históricos
    Los casos históricos son solo los que tienen números CUS-2024, PEN-2024, DIV-2024
    Los casos nuevos (CUS-2025, PEN-2025, etc) deben ser is_historical=False
    """
    db = SessionLocal()

    try:
        # Obtener todos los casos
        all_cases = db.query(FamilyCase).all()

        print(f"Total de casos en BD: {len(all_cases)}")

        updated = 0
        for case in all_cases:
            # Los casos de 2025 o con números especiales son casos activos
            if '2025' in case.case_number or 'ACTIVO' in case.case_number:
                if case.is_historical:
                    print(f"Corrigiendo: {case.case_number} - Era histórico, ahora será activo")
                    case.is_historical = False
                    updated += 1
            # Los casos de 2024 son históricos
            elif '2024' in case.case_number:
                if not case.is_historical:
                    print(f"Corrigiendo: {case.case_number} - Era activo, ahora será histórico")
                    case.is_historical = True
                    updated += 1

        db.commit()

        print(f"\n[OK] {updated} casos corregidos")

        # Mostrar resumen
        historical = db.query(FamilyCase).filter(FamilyCase.is_historical == True).count()
        active = db.query(FamilyCase).filter(FamilyCase.is_historical == False).count()

        print(f"\nResumen final:")
        print(f"  - Casos históricos (para IA): {historical}")
        print(f"  - Casos activos: {active}")

        # Mostrar casos activos
        active_cases = db.query(FamilyCase).filter(FamilyCase.is_historical == False).all()
        if active_cases:
            print(f"\nCasos activos:")
            for case in active_cases:
                print(f"  - {case.case_number}: {case.case_type.value} - Estado: {case.status.value}")

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("="*60)
    print("Corrección de flag is_historical")
    print("="*60)
    fix_historical_flag()
    print("\n[OK] Proceso completado")
