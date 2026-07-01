"""Módulo 2 — Simulador de inversiones en FIBRAs mexicanas."""

from .logica import SimulacionFIBRA, ResultadoSimulacion, proyectar_inversion
from .datos import CATALOGO_FIBRAS, InfoFIBRA

__all__ = [
    "SimulacionFIBRA",
    "ResultadoSimulacion",
    "proyectar_inversion",
    "CATALOGO_FIBRAS",
    "InfoFIBRA",
]
