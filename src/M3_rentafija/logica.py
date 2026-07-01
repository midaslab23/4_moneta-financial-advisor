"""Lógica de simulación para instrumentos de renta fija.

Modelos:
- CETES: reinversión al vencimiento de cada ciclo, aportes acumulados entre ciclos
- Cuentas de ahorro: interés compuesto diario con aportes mensuales
"""

import math
from dataclasses import dataclass, field

from .datos import InstrumentoRF, TipoInstrumento, ISR_RETENCION_ANUAL


@dataclass(frozen=True)
class ParametrosRF:
    """Parámetros de entrada para la simulación."""

    clave: str
    capital_inicial: float
    aportacion_mensual: float
    horizonte_anios: int = 5
    reinvertir: bool = True


@dataclass
class SnapshotAnual:
    """Estado al cierre de cada año."""

    anio: int
    capital_invertido: float     # dinero puesto de tu bolsillo
    valor_total: float           # capital + rendimientos acumulados
    rendimiento_acumulado: float # total de intereses ganados (bruto - ISR)
    rendimiento_anio: float      # rendimiento solo de ese año
    tasa_efectiva: float         # rendimiento_anio / capital al inicio del año


@dataclass
class ResultadoRF:
    """Resultado completo de la simulación de renta fija."""

    clave: str
    nombre: str
    tasa_bruta: float
    plazo_dias: int

    capital_inicial: float
    aportacion_mensual: float
    horizonte_anios: int

    valor_final: float
    rendimiento_total: float
    capital_total_invertido: float
    tasa_efectiva_anual: float     # rendimiento compuesto real neto

    snapshots: list[SnapshotAnual] = field(default_factory=list)


def _simular_cetes(
    capital: float,
    tasa_bruta: float,
    plazo_dias: int,
    aportacion_mensual: float,
    horizonte_anios: int,
    reinvertir: bool,
) -> list[SnapshotAnual]:
    """Simula inversión en CETES con reinversión automática."""
    total_dias = horizonte_anios * 365
    ciclos_por_anio = 365 / plazo_dias
    meses_por_ciclo = plazo_dias / 30.0

    saldo = capital
    capital_invertido = capital
    rendimiento_acumulado = 0.0
    snapshots: list[SnapshotAnual] = []
    dias_transcurridos = 0
    valor_inicio_anio = capital

    while dias_transcurridos < total_dias:
        # ── Un ciclo de CETES ──
        rend_bruto = saldo * tasa_bruta * (plazo_dias / 365)
        isr = saldo * ISR_RETENCION_ANUAL * (plazo_dias / 365)
        rend_neto = rend_bruto - isr

        rendimiento_acumulado += rend_neto

        if reinvertir:
            saldo += rend_neto

        # Aportes durante este ciclo
        aportes_ciclo = aportacion_mensual * meses_por_ciclo
        saldo += aportes_ciclo
        capital_invertido += aportes_ciclo

        dias_transcurridos += plazo_dias

        # ¿Cierre de año?
        anio_actual = dias_transcurridos / 365
        if len(snapshots) < int(anio_actual) and int(anio_actual) <= horizonte_anios:
            rend_este_anio = saldo - valor_inicio_anio - (
                aportacion_mensual * 12 if len(snapshots) > 0 else
                aportacion_mensual * 12 - capital
            )
            # Simplificación: rendimiento del año = valor actual - capital invertido acumulado - rendimiento previo
            rend_este_anio_simple = rendimiento_acumulado - sum(
                s.rendimiento_anio for s in snapshots
            )
            tasa_ef = rend_este_anio_simple / valor_inicio_anio if valor_inicio_anio > 0 else 0

            snapshots.append(SnapshotAnual(
                anio=len(snapshots) + 1,
                capital_invertido=capital_invertido,
                valor_total=saldo,
                rendimiento_acumulado=rendimiento_acumulado,
                rendimiento_anio=rend_este_anio_simple,
                tasa_efectiva=tasa_ef,
            ))
            valor_inicio_anio = saldo

    return snapshots


def _simular_cuenta_ahorro(
    capital: float,
    tasa_bruta: float,
    monto_maximo: float | None,
    aportacion_mensual: float,
    horizonte_anios: int,
) -> list[SnapshotAnual]:
    """Simula cuenta de ahorro con interés compuesto diario."""
    tasa_diaria = tasa_bruta / 365
    isr_diario = ISR_RETENCION_ANUAL / 365

    saldo = min(capital, monto_maximo) if monto_maximo else capital
    excedente = max(0, capital - saldo)  # Dinero que no genera rendimiento por tope
    capital_invertido = capital
    rendimiento_acumulado = 0.0
    snapshots: list[SnapshotAnual] = []
    valor_inicio_anio = saldo + excedente

    for anio in range(1, horizonte_anios + 1):
        rend_anio = 0.0
        for dia in range(365):
            # Interés diario (solo sobre saldo dentro del tope)
            interes = saldo * tasa_diaria
            isr = saldo * isr_diario
            neto = interes - isr
            saldo += neto
            rend_anio += neto

            # Aporte mensual (cada 30 días)
            if dia > 0 and dia % 30 == 0:
                aporte = aportacion_mensual
                capital_invertido += aporte
                if monto_maximo and saldo >= monto_maximo:
                    excedente += aporte
                else:
                    espacio = (monto_maximo - saldo) if monto_maximo else aporte
                    al_saldo = min(aporte, espacio)
                    saldo += al_saldo
                    excedente += (aporte - al_saldo)

            # Aplicar tope
            if monto_maximo and saldo > monto_maximo:
                excedente += saldo - monto_maximo
                saldo = monto_maximo

        rendimiento_acumulado += rend_anio
        tasa_ef = rend_anio / valor_inicio_anio if valor_inicio_anio > 0 else 0

        snapshots.append(SnapshotAnual(
            anio=anio,
            capital_invertido=capital_invertido,
            valor_total=saldo + excedente,
            rendimiento_acumulado=rendimiento_acumulado,
            rendimiento_anio=rend_anio,
            tasa_efectiva=tasa_ef,
        ))
        valor_inicio_anio = saldo + excedente

    return snapshots


def simular_renta_fija(params: ParametrosRF, instrumento: InstrumentoRF) -> ResultadoRF:
    """Ejecuta la simulación para cualquier instrumento de renta fija."""
    if instrumento.tipo == TipoInstrumento.CETES:
        snapshots = _simular_cetes(
            capital=params.capital_inicial,
            tasa_bruta=instrumento.tasa_bruta,
            plazo_dias=instrumento.plazo_dias,
            aportacion_mensual=params.aportacion_mensual,
            horizonte_anios=params.horizonte_anios,
            reinvertir=params.reinvertir,
        )
    else:
        snapshots = _simular_cuenta_ahorro(
            capital=params.capital_inicial,
            tasa_bruta=instrumento.tasa_bruta,
            monto_maximo=instrumento.monto_maximo,
            aportacion_mensual=params.aportacion_mensual,
            horizonte_anios=params.horizonte_anios,
        )

    if snapshots:
        ultimo = snapshots[-1]
        valor_final = ultimo.valor_total
        rend_total = ultimo.rendimiento_acumulado
        cap_total = ultimo.capital_invertido
        # CAGR neto
        if params.capital_inicial > 0 and params.horizonte_anios > 0:
            tasa_ef = (valor_final / params.capital_inicial) ** (1 / params.horizonte_anios) - 1
        else:
            tasa_ef = 0
    else:
        valor_final = params.capital_inicial
        rend_total = 0
        cap_total = params.capital_inicial
        tasa_ef = 0

    return ResultadoRF(
        clave=instrumento.clave,
        nombre=instrumento.nombre,
        tasa_bruta=instrumento.tasa_bruta,
        plazo_dias=instrumento.plazo_dias,
        capital_inicial=params.capital_inicial,
        aportacion_mensual=params.aportacion_mensual,
        horizonte_anios=params.horizonte_anios,
        valor_final=valor_final,
        rendimiento_total=rend_total,
        capital_total_invertido=cap_total,
        tasa_efectiva_anual=tasa_ef,
        snapshots=snapshots,
    )
