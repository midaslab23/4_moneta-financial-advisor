"""Módulo 1 — Perfilamiento de riesgo del inversionista."""

from .logica import calcular_perfil, ResultadoPerfil
from .datos import SECCION_A, SECCION_B
from .recomendaciones import obtener_allocation, Allocation

__all__ = [
    "calcular_perfil",
    "ResultadoPerfil",
    "SECCION_A",
    "SECCION_B",
    "obtener_allocation",
    "Allocation",
]
