"""Tests para el módulo de perfilamiento de riesgo."""

import pytest

from src.M1_cuestionario.logica import calcular_perfil, ResultadoPerfil
from src.M1_cuestionario.recomendaciones import obtener_allocation, Allocation


# ── Casos extremos ──

def test_perfil_maximo_capacidad_minimo_tolerancia():
    """Regla CNBV: perfil final = el más conservador."""
    resultado = calcular_perfil([5, 5, 5, 5, 5], [1, 1, 1, 1, 1, 5])
    # B6 ya invertida: puntos_b llega ya procesado, 5 = Totalmente en desacuerdo invertido
    # Tolerancia: 1+1+1+1+1+5 = 10 → Conservador
    assert resultado.score_capacidad == 25
    assert resultado.perfil_capacidad == "Agresivo"
    assert resultado.score_tolerancia == 10
    assert resultado.perfil_tolerancia == "Conservador"
    assert resultado.perfil_final == "Conservador"


def test_perfil_minimo_capacidad_maximo_tolerancia():
    resultado = calcular_perfil([1, 1, 1, 1, 1], [5, 5, 5, 5, 5, 1])
    # Tolerancia: 5+5+5+5+5+1 = 26 → Crecimiento
    assert resultado.score_capacidad == 5
    assert resultado.perfil_capacidad == "Conservador"
    assert resultado.perfil_final == "Conservador"


def test_perfil_balanceado_simetrico():
    resultado = calcular_perfil([3, 3, 3, 3, 3], [3, 3, 3, 3, 3, 3])
    assert resultado.score_capacidad == 15
    assert resultado.perfil_capacidad == "Balanceado"
    assert resultado.score_tolerancia == 18
    assert resultado.perfil_tolerancia == "Balanceado"
    assert resultado.perfil_final == "Balanceado"


# ── Allocation ──

def test_allocation_conservador():
    alloc = obtener_allocation("Conservador")
    assert alloc.renta_fija == 0.70
    assert alloc.renta_variable == 0.20
    assert alloc.efectivo == 0.10


def test_allocation_agresivo():
    alloc = obtener_allocation("Agresivo")
    assert alloc.renta_fija == 0.05
    assert alloc.renta_variable == 0.93
    assert alloc.efectivo == 0.02


def test_allocation_perfil_invalido():
    with pytest.raises(ValueError):
        obtener_allocation("Inexistente")


# ── Scores fuera de rango ──

def test_score_capacidad_fuera_de_rango():
    with pytest.raises(ValueError):
        calcular_perfil([6, 6, 6, 6, 6], [3, 3, 3, 3, 3, 3])


# ── Sumas correctas ──

def test_suma_allocation_es_uno():
    for perfil in ["Conservador", "Moderado", "Balanceado", "Crecimiento", "Agresivo"]:
        alloc = obtener_allocation(perfil)
        total = alloc.renta_fija + alloc.renta_variable + alloc.efectivo
        assert abs(total - 1.0) < 0.01, f"{perfil}: allocation suma {total}"
