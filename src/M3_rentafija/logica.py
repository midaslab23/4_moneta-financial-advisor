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
    """Simula inversión en CETES con reinversión automática.

    Cada año cierra a los 365 días, con 12 aportaciones, igual que en las cuentas
    de ahorro, para que se puedan comparar. Lo aportado espera al siguiente
    vencimiento para invertirse, y al cierre se cuenta el rendimiento ya devengado.
    """
    tasa_neta_diaria = (tasa_bruta - ISR_RETENCION_ANUAL) / 365

    saldo = capital          # invertido en el ciclo actual
    en_espera = 0.0          # aportaciones que entran al siguiente vencimiento
    capital_invertido = capital
    cobrado = 0.0            # rendimiento de ciclos ya vencidos
    dias_ciclo = 0
    snapshots: list[SnapshotAnual] = []
    acumulado_previo = 0.0
    valor_inicio_anio = capital

    for anio in range(1, horizonte_anios + 1):
        for dia in range(365):
            dias_ciclo += 1
            if dia > 0 and dia % 30 == 0:
                en_espera += aportacion_mensual
                capital_invertido += aportacion_mensual

            # ── Vencimiento ──
            if dias_ciclo == plazo_dias:
                rend_neto = saldo * tasa_neta_diaria * plazo_dias
                cobrado += rend_neto
                saldo += en_espera + (rend_neto if reinvertir else 0)
                en_espera = 0.0
                dias_ciclo = 0

        devengado = saldo * tasa_neta_diaria * dias_ciclo
        acumulado = cobrado + devengado
        rend_anio = acumulado - acumulado_previo
        valor = saldo + en_espera + devengado
        snapshots.append(SnapshotAnual(
            anio=anio,
            capital_invertido=capital_invertido,
            valor_total=valor,
            rendimiento_acumulado=acumulado,
            rendimiento_anio=rend_anio,
            tasa_efectiva=rend_anio / valor_inicio_anio if valor_inicio_anio > 0 else 0,
        ))
        acumulado_previo = acumulado
        valor_inicio_anio = valor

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
