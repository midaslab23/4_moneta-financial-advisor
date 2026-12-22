"""Tests para el módulo de simulación de FIBRAs."""

import pandas as pd
import pytest
from src.M2_fibras.api_client import _dividendos_12_meses
from src.M2_fibras.datos import CATALOGO_FIBRAS, DatosFIBRA, FrecuenciaPago
from src.M2_fibras.logica import SimulacionFIBRA, proyectar_inversion


def _datos_funo() -> DatosFIBRA:
    """Datos mock de FUNO para tests determinísticos."""
    return DatosFIBRA(
        ticker="FUNO11.MX",
        precio_actual=30.0,
        dividendo_anual=2.40,
        yield_actual=0.08,
        ultima_actualizacion="2026-01-01",
        fuente="test",
        es_fallback=True,
    )


def test_compra_inicial_basica():
    sim = SimulacionFIBRA(
        ticker="FUNO11.MX",
        capital_inicial=30_000,
        aportacion_mensual=0,
        horizonte_anios=1,
    )
    resultado = proyectar_inversion(sim, _datos_funo())
    assert resultado.titulos_iniciales == 1000
    assert resultado.cambio_sobrante == 0.0
    assert resultado.dividendo_anual_inicial == 2400.0


def test_sobrante_correcto():
    sim = SimulacionFIBRA(
        ticker="FUNO11.MX",
        capital_inicial=50.0,
        aportacion_mensual=0,
        horizonte_anios=1,
    )
    resultado = proyectar_inversion(sim, _datos_funo())
    assert resultado.titulos_iniciales == 1
    assert resultado.cambio_sobrante == 20.0


def test_cero_capital():
    sim = SimulacionFIBRA(
        ticker="FUNO11.MX",
        capital_inicial=0,
        aportacion_mensual=3000,
        horizonte_anios=1,
    )
    resultado = proyectar_inversion(sim, _datos_funo())
    assert resultado.titulos_iniciales == 0
    assert resultado.dividendo_anual_inicial == 0
    # Pero después de aportes debería tener títulos
    ultimo = resultado.snapshots[-1]
    assert ultimo.titulos > 0


def test_proyeccion_crece_con_aportes():
    sim = SimulacionFIBRA(
        ticker="FUNO11.MX",
        capital_inicial=30_000,
        aportacion_mensual=3_000,
        reinvertir_dividendos=True,
        horizonte_anios=5,
    )
    resultado = proyectar_inversion(sim, _datos_funo())
    primer_anio = resultado.snapshots[11]
    ultimo_anio = resultado.snapshots[-1]
    assert ultimo_anio.titulos > primer_anio.titulos
    assert ultimo_anio.ingreso_mensual > primer_anio.ingreso_mensual


def test_meta_se_alcanza():
    sim = SimulacionFIBRA(
        ticker="FUNO11.MX",
        capital_inicial=30_000,
        aportacion_mensual=5_000,
        reinvertir_dividendos=True,
        horizonte_anios=20,
        meta_ingreso_mensual=1_000,
    )
    resultado = proyectar_inversion(sim, _datos_funo())
    assert resultado.meses_para_meta is not None
    assert resultado.meses_para_meta > 0


def test_meta_no_alcanzada():
    sim = SimulacionFIBRA(
        ticker="FUNO11.MX",
        capital_inicial=1_000,
        aportacion_mensual=0,
        reinvertir_dividendos=True,
        horizonte_anios=1,
        meta_ingreso_mensual=100_000,
    )
    resultado = proyectar_inversion(sim, _datos_funo())
    assert resultado.meses_para_meta is None


def test_sin_reinversion_menos_crecimiento():
    params = dict(
        ticker="FUNO11.MX",
        capital_inicial=30_000,
        aportacion_mensual=3_000,
        horizonte_anios=5,
        meta_ingreso_mensual=0,
    )
    r_con = proyectar_inversion(
        SimulacionFIBRA(**params, reinvertir_dividendos=True),
        _datos_funo(),
    )
    r_sin = proyectar_inversion(
        SimulacionFIBRA(**params, reinvertir_dividendos=False),
        _datos_funo(),
    )
    assert r_con.snapshots[-1].titulos > r_sin.snapshots[-1].titulos


def test_catalogo_tiene_fibras():
    assert len(CATALOGO_FIBRAS) >= 5
    for ticker, info in CATALOGO_FIBRAS.items():
        assert info.precio_referencia > 0
        assert info.dividendo_anual_referencia > 0
        assert info.yield_referencia > 0


def test_dividendos_suma_solo_el_ultimo_anio():
    fechas = pd.to_datetime(["2025-08-08", "2026-02-06", "2026-05-08", "2026-08-07", "2026-11-06"])
    pagos = pd.Series([0.57, 0.67, 0.62, 0.64, 0.68], index=fechas)
    assert _dividendos_12_meses(pagos, pd.Timestamp("2026-12-22")) == pytest.approx(2.61)


def test_dividendos_sin_historial():
    assert _dividendos_12_meses(pd.Series(dtype=float)) is None
