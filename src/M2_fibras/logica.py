"""Lógica de simulación de inversiones en FIBRAs.

Cálculos principales:
1. Compra inicial: ¿cuántos títulos puedo comprar con $X?
2. Dividendo estimado: ¿cuánto recibiría trimestral/mensual/anual?
3. Proyección: con aportes periódicos + reinversión, ¿cómo crece mi portafolio?
4. Meta: ¿cuánto tiempo para llegar a $Y de ingreso pasivo mensual?
"""

import math
from dataclasses import dataclass, field

from .datos import CATALOGO_FIBRAS, DatosFIBRA, FrecuenciaPago


@dataclass(frozen=True)
class SimulacionFIBRA:
    """Parámetros de entrada para la simulación."""

    ticker: str
    capital_inicial: float       # MXN
    aportacion_mensual: float    # MXN (0 si no hay aportes recurrentes)
    reinvertir_dividendos: bool = True
    horizonte_anios: int = 10
    meta_ingreso_mensual: float = 0.0  # MXN, 0 = sin meta


@dataclass
class SnapshotMensual:
    """Estado del portafolio en un mes dado."""

    mes: int
    titulos: int
    valor_portafolio: float      # títulos × precio
    dividendo_acumulado: float   # total de dividendos recibidos hasta este mes
    ingreso_mensual: float       # dividendo mensualizado a este punto
    capital_invertido: float     # dinero que has puesto de tu bolsillo


@dataclass
class ResultadoSimulacion:
    """Resultado completo de la proyección."""

    ticker: str
    nombre: str
    precio: float
    dividendo_anual: float
    yield_pct: float
    es_fallback: bool

    # Snapshot día 0
    titulos_iniciales: int
    cambio_sobrante: float       # lo que no alcanza para un título
    dividendo_trimestral_inicial: float
    dividendo_anual_inicial: float
    ingreso_mensual_inicial: float

    # Proyección
    horizonte_anios: int
    snapshots: list[SnapshotMensual] = field(default_factory=list)

    # Meta
    meta_ingreso_mensual: float = 0.0
    meses_para_meta: int | None = None  # None = no se alcanza en el horizonte


def _pagos_por_anio(frecuencia: FrecuenciaPago) -> int:
    return 12 if frecuencia == FrecuenciaPago.MENSUAL else 4


def proyectar_inversion(sim: SimulacionFIBRA, datos: DatosFIBRA) -> ResultadoSimulacion:
    """Ejecuta la simulación completa.

    Modelo simplificado:
    - Precio constante (sin apreciación de capital — conservador)
    - Dividendo anual constante
    - Aportes mensuales compran títulos cuando alcanzan
    - Dividendos se acumulan y compran títulos cuando alcanzan (si reinvertir)
    """
    info = CATALOGO_FIBRAS[sim.ticker]
    precio = datos.precio_actual
    div_anual = datos.dividendo_anual
    frecuencia = info.frecuencia
    pagos_anio = _pagos_por_anio(frecuencia)
    div_por_pago = div_anual / pagos_anio

    # Meses entre pagos de dividendo
    meses_entre_pagos = 12 // pagos_anio

    # ── Día 0 ──
    titulos = math.floor(sim.capital_inicial / precio) if precio > 0 else 0
    sobrante = sim.capital_inicial - (titulos * precio)
    div_trim_inicial = titulos * div_por_pago if pagos_anio == 4 else titulos * div_anual / 4
    div_anual_inicial = titulos * div_anual
    ingreso_mensual_inicial = div_anual_inicial / 12

    # ── Proyección mes a mes ──
    total_meses = sim.horizonte_anios * 12
    snapshots: list[SnapshotMensual] = []
    meses_para_meta: int | None = None

    titulos_actuales = titulos
    caja = sobrante          # dinero disponible para comprar más títulos
    dividendo_acumulado = 0.0
    capital_invertido = sim.capital_inicial

    for mes in range(1, total_meses + 1):
        # Aportación mensual
        caja += sim.aportacion_mensual
        capital_invertido += sim.aportacion_mensual

        # ¿Mes de pago de dividendo?
        if mes % meses_entre_pagos == 0:
            pago = titulos_actuales * div_por_pago
            dividendo_acumulado += pago
            if sim.reinvertir_dividendos:
                caja += pago
            # Si no reinvierte, el dividendo se acumula pero no entra a caja

        # Comprar títulos con caja disponible
        nuevos = math.floor(caja / precio) if precio > 0 else 0
        if nuevos > 0:
            titulos_actuales += nuevos
            caja -= nuevos * precio

        # Snapshot
        valor = titulos_actuales * precio + caja
        ingreso_mensual = (titulos_actuales * div_anual) / 12

        snapshots.append(SnapshotMensual(
            mes=mes,
            titulos=titulos_actuales,
            valor_portafolio=valor,
            dividendo_acumulado=dividendo_acumulado,
            ingreso_mensual=ingreso_mensual,
            capital_invertido=capital_invertido,
        ))

        # Check meta
        if (
            sim.meta_ingreso_mensual > 0
            and meses_para_meta is None
            and ingreso_mensual >= sim.meta_ingreso_mensual
        ):
            meses_para_meta = mes

    return ResultadoSimulacion(
        ticker=sim.ticker,
        nombre=info.nombre,
        precio=precio,
        dividendo_anual=div_anual,
        yield_pct=datos.yield_actual * 100,
        es_fallback=datos.es_fallback,
        titulos_iniciales=titulos,
        cambio_sobrante=sobrante,
        dividendo_trimestral_inicial=div_trim_inicial,
        dividendo_anual_inicial=div_anual_inicial,
        ingreso_mensual_inicial=ingreso_mensual_inicial,
        horizonte_anios=sim.horizonte_anios,
        snapshots=snapshots,
        meta_ingreso_mensual=sim.meta_ingreso_mensual,
        meses_para_meta=meses_para_meta,
    )
