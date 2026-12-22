"""Tests para el módulo de renta fija."""

import pytest
from src.M3_rentafija.datos import CATALOGO_RF, ISR_RETENCION_ANUAL
from src.M3_rentafija.logica import ParametrosRF, simular_renta_fija


def test_cetes_28_rendimiento_positivo():
    inst = CATALOGO_RF["CETES_28"]
    params = ParametrosRF(clave="CETES_28", capital_inicial=100_000,
                          aportacion_mensual=0, horizonte_anios=1)
    r = simular_renta_fija(params, inst)
    assert r.rendimiento_total > 0
    assert r.valor_final > 100_000


def test_cetes_364_mejor_que_28():
    p28 = ParametrosRF(clave="CETES_28", capital_inicial=100_000,
                       aportacion_mensual=0, horizonte_anios=5)
    p364 = ParametrosRF(clave="CETES_364", capital_inicial=100_000,
                        aportacion_mensual=0, horizonte_anios=5)
    r28 = simular_renta_fija(p28, CATALOGO_RF["CETES_28"])
    r364 = simular_renta_fija(p364, CATALOGO_RF["CETES_364"])
    assert r364.rendimiento_total > r28.rendimiento_total


def test_nu_turbo_respeta_tope():
    inst = CATALOGO_RF["NU_TURBO"]
    params = ParametrosRF(clave="NU_TURBO", capital_inicial=50_000,
                          aportacion_mensual=0, horizonte_anios=1)
    r = simular_renta_fija(params, inst)
    # Con $50k en un instrumento con tope $25k, el rendimiento
    # no debería ser como si los $50k generaran 13%
    rend_full = 50_000 * 0.13  # sin tope
    assert r.rendimiento_total < rend_full


def test_aportes_mensuales_aumentan_capital():
    inst = CATALOGO_RF["CETES_182"]
    sin = ParametrosRF(clave="CETES_182", capital_inicial=50_000,
                       aportacion_mensual=0, horizonte_anios=3)
    con = ParametrosRF(clave="CETES_182", capital_inicial=50_000,
                       aportacion_mensual=3_000, horizonte_anios=3)
    r_sin = simular_renta_fija(sin, inst)
    r_con = simular_renta_fija(con, inst)
    assert r_con.valor_final > r_sin.valor_final


def test_snapshots_por_anio():
    inst = CATALOGO_RF["CETES_91"]
    params = ParametrosRF(clave="CETES_91", capital_inicial=10_000,
                          aportacion_mensual=0, horizonte_anios=5)
    r = simular_renta_fija(params, inst)
    assert len(r.snapshots) == 5
    for i, s in enumerate(r.snapshots):
        assert s.anio == i + 1


def test_catalogo_completo():
    assert len(CATALOGO_RF) >= 5
    for clave, inst in CATALOGO_RF.items():
        assert inst.tasa_bruta > 0
        assert inst.monto_minimo >= 0


def test_isr_reduce_rendimiento():
    """El rendimiento neto por ciclo debe ser menor que el bruto."""
    inst = CATALOGO_RF["CETES_364"]
    capital = 100_000
    rend_bruto_ciclo = capital * inst.tasa_bruta * (inst.plazo_dias / 365)
    isr_ciclo = capital * ISR_RETENCION_ANUAL * (inst.plazo_dias / 365)
    rend_neto_ciclo = rend_bruto_ciclo - isr_ciclo
    assert rend_neto_ciclo < rend_bruto_ciclo
    assert isr_ciclo > 0


@pytest.mark.parametrize("anios", [1, 2, 5, 30])
def test_mismo_plan_pone_lo_mismo_en_todos(anios):
    """Para comparar instrumentos, todos deben recibir las mismas aportaciones."""
    puesto = {simular_renta_fija(ParametrosRF(clave=c, capital_inicial=50_000, aportacion_mensual=3_000,
                                              horizonte_anios=anios), i).capital_total_invertido
              for c, i in CATALOGO_RF.items()}
    assert puesto == {50_000 + 3_000 * 12 * anios}


def test_cetes_364_un_anio_sin_aportes():
    """Un ciclo de 364 días más el primer día del siguiente."""
    r = simular_renta_fija(ParametrosRF(clave="CETES_364", capital_inicial=100_000,
                                        aportacion_mensual=0, horizonte_anios=1), CATALOGO_RF["CETES_364"])
    neta = CATALOGO_RF["CETES_364"].tasa_bruta - ISR_RETENCION_ANUAL
    assert r.valor_final == pytest.approx(100_000 * (1 + neta * 364 / 365) * (1 + neta / 365))
