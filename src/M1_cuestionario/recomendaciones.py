"""Tabla de asset allocation por perfil de riesgo."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Allocation:
    renta_fija: float
    renta_variable: float
    efectivo: float


_TABLA: dict[str, Allocation] = {
    "Conservador": Allocation(0.70, 0.20, 0.10),
    "Moderado":    Allocation(0.55, 0.35, 0.10),
    "Balanceado":  Allocation(0.40, 0.55, 0.05),
    "Crecimiento": Allocation(0.20, 0.75, 0.05),
    "Agresivo":    Allocation(0.05, 0.93, 0.02),
}

# Descripciones por perfil para la UI
DESCRIPCIONES: dict[str, str] = {
    "Conservador": (
        "Priorizas la preservación de capital. Tu portafolio se concentra en "
        "instrumentos de renta fija (CETES, bonos, pagarés) con una exposición "
        "limitada a renta variable."
    ),
    "Moderado": (
        "Buscas crecimiento moderado con estabilidad. Combinas renta fija como "
        "base con una participación significativa en renta variable."
    ),
    "Balanceado": (
        "Equilibras crecimiento y estabilidad. Tu portafolio divide peso entre "
        "renta fija y variable, aprovechando oportunidades sin perder piso."
    ),
    "Crecimiento": (
        "Priorizas el crecimiento de largo plazo. La mayor parte de tu portafolio "
        "está en renta variable (acciones, ETFs, FIBRAs) con renta fija como ancla."
    ),
    "Agresivo": (
        "Maximizas rendimiento asumiendo alta volatilidad. Tu portafolio está casi "
        "enteramente en renta variable, con mínima liquidez."
    ),
}


def obtener_allocation(perfil: str) -> Allocation:
    if perfil not in _TABLA:
        raise ValueError(f"Perfil desconocido: '{perfil}'.")
    return _TABLA[perfil]
