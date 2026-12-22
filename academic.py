"""Reglas académicas del algoritmo original."""
from decimal import Decimal, InvalidOperation

def numero(valor, campo, limite):
    try:
        n = Decimal(str(valor))
        if not n.is_finite() or not 0 <= n <= limite or n != n.quantize(Decimal("0.01")):
            raise ValueError
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{campo}: ingresa un número entre 0 y {limite} con máximo dos decimales.")
    return n

def evaluar(datos):
    alumno = datos.get("alumno", "").strip()
    if not alumno or len(alumno) > 150:
        raise ValueError("Ingresa un nombre válido (máximo 150 caracteres).")
    parcial_1 = numero(datos.get("parcial_1"), "Nota de medio ciclo", 10)
    parcial_2 = numero(datos.get("parcial_2"), "Nota de fin de ciclo", 10)
    porcentaje_asistencia = numero(datos.get("porcentaje_asistencia"), "Asistencia", 100)
    nota_final = (parcial_1 + parcial_2) / 2
    nota_supletorio = None
    if porcentaje_asistencia < 70:
        resultado = "Reprueba por faltas"
    elif nota_final >= 7:
        resultado = "Aprueba"
    elif nota_final >= 5:
        nota_supletorio = numero(datos.get("nota_supletorio"), "Nota de recuperación", 10)
        resultado = "Aprueba en recuperación" if nota_supletorio >= 7 else "Reprueba en recuperación"
    else:
        resultado = "Reprueba por notas"
    return (alumno, float(parcial_1), float(parcial_2), float(porcentaje_asistencia),
            float(nota_final), None if nota_supletorio is None else float(nota_supletorio),
            resultado, int(resultado.startswith("Aprueba")))
