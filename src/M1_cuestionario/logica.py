"""Cálculo de scores y clasificación de perfil de riesgo."""

from dataclasses import dataclass


_UMBRALES_CAPACIDAD: tuple[tuple[int, int, str], ...] = (
    (5,  9,  "Conservador"),
    (10, 13, "Moderado"),
    (14, 17, "Balanceado"),
    (18, 21, "Crecimiento"),
    (22, 25, "Agresivo"),
)

_UMBRALES_TOLERANCIA: tuple[tuple[int, int, str], ...] = (
    (6,  10, "Conservador"),
    (11, 15, "Moderado"),
    (16, 20, "Balanceado"),
    (21, 25, "Crecimiento"),
    (26, 30, "Agresivo"),
)

_ORDINAL: dict[str, int] = {
    "Conservador": 1,
    "Moderado":    2,
    "Balanceado":  3,
    "Crecimiento": 4,
    "Agresivo":    5,
}

_PERFIL: dict[int, str] = {v: k for k, v in _ORDINAL.items()}


@dataclass
class ResultadoPerfil:
    score_capacidad: int
    perfil_capacidad: str
    score_tolerancia: int
    perfil_tolerancia: str
    perfil_final: str


def _clasificar(score: int, umbrales: tuple[tuple[int, int, str], ...]) -> str:
    for lo, hi, perfil in umbrales:
        if lo <= score <= hi:
            return perfil
    raise ValueError(f"Score {score} fuera de rango válido.")


def calcular_perfil(puntos_a: list[int], puntos_b: list[int]) -> ResultadoPerfil:
    """Calcula perfil de riesgo aplicando la regla conservadora CNBV.

    puntos_a: 5 valores (1–5 c/u), ya procesados por cuestionario.py.
    puntos_b: 6 valores (1–5 c/u), ya procesados (B6 ya invertida).
    Devuelve el perfil más conservador entre capacidad y tolerancia.
    """
    score_capacidad = sum(puntos_a)
    score_tolerancia = sum(puntos_b)

    perfil_capacidad = _clasificar(score_capacidad, _UMBRALES_CAPACIDAD)
    perfil_tolerancia = _clasificar(score_tolerancia, _UMBRALES_TOLERANCIA)

    perfil_final = _PERFIL[min(_ORDINAL[perfil_capacidad], _ORDINAL[perfil_tolerancia])]

    return ResultadoPerfil(
        score_capacidad=score_capacidad,
        perfil_capacidad=perfil_capacidad,
        score_tolerancia=score_tolerancia,
        perfil_tolerancia=perfil_tolerancia,
        perfil_final=perfil_final,
    )
