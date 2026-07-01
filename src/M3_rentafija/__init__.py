"""Módulo 3 — Simulador de renta fija (CETES, cuentas de ahorro)."""

from .logica import simular_renta_fija, ParametrosRF, ResultadoRF
from .datos import CATALOGO_RF, InstrumentoRF

__all__ = ["simular_renta_fija", "ParametrosRF", "ResultadoRF", "CATALOGO_RF", "InstrumentoRF"]
