"""Catálogo de instrumentos de renta fija mexicanos."""

from dataclasses import dataclass
from enum import Enum


class TipoInstrumento(Enum):
    CETES = "CETES"
    CUENTA_AHORRO = "Cuenta de ahorro"
    PAGARE = "Pagaré"


class Liquidez(Enum):
    DIARIA = "Diaria"
    AL_VENCIMIENTO = "Al vencimiento"


@dataclass(frozen=True)
class InstrumentoRF:
    """Instrumento de renta fija."""

    clave: str
    nombre: str
    tipo: TipoInstrumento
    tasa_bruta: float           # Tasa anualizada bruta (ej. 0.0654 = 6.54%)
    plazo_dias: int             # 0 = liquidez diaria
    liquidez: Liquidez
    monto_minimo: float
    monto_maximo: float | None  # None = sin límite
    notas: str
    emisor: str
    fecha_referencia: str = "2026-Q2"


# ISR 2026: retención provisional 0.90% anual sobre capital
ISR_RETENCION_ANUAL: float = 0.009

# ═══════════════════════════════════════════════════════════
#  CATÁLOGO — Datos de referencia Q2 2026
#  Fuentes: Banxico subasta mayo 2026, sitios oficiales
# ═══════════════════════════════════════════════════════════

CATALOGO_RF: dict[str, InstrumentoRF] = {
    "CETES_28": InstrumentoRF(
        clave="CETES_28",
        nombre="CETES 28 días",
        tipo=TipoInstrumento.CETES,
        tasa_bruta=0.0654,
        plazo_dias=28,
        liquidez=Liquidez.AL_VENCIMIENTO,
        monto_minimo=100,
        monto_maximo=None,
        notas="Plazo más corto. Ideal para fondo de emergencia con reinversión automática.",
        emisor="Gobierno Federal (Banxico)",
    ),
    "CETES_91": InstrumentoRF(
        clave="CETES_91",
        nombre="CETES 91 días",
        tipo=TipoInstrumento.CETES,
        tasa_bruta=0.0649,
        plazo_dias=91,
        liquidez=Liquidez.AL_VENCIMIENTO,
        monto_minimo=100,
        monto_maximo=None,
        notas="Plazo trimestral. Balance entre liquidez y rendimiento.",
        emisor="Gobierno Federal (Banxico)",
    ),
    "CETES_182": InstrumentoRF(
        clave="CETES_182",
        nombre="CETES 182 días",
        tipo=TipoInstrumento.CETES,
        tasa_bruta=0.0674,
        plazo_dias=182,
        liquidez=Liquidez.AL_VENCIMIENTO,
        monto_minimo=100,
        monto_maximo=None,
        notas="Plazo semestral. Buena tasa sin comprometer liquidez un año.",
        emisor="Gobierno Federal (Banxico)",
    ),
    "CETES_364": InstrumentoRF(
        clave="CETES_364",
        nombre="CETES 364 días",
        tipo=TipoInstrumento.CETES,
        tasa_bruta=0.0717,
        plazo_dias=364,
        liquidez=Liquidez.AL_VENCIMIENTO,
        monto_minimo=100,
        monto_maximo=None,
        notas="Mejor tasa de CETES. Ideal para dinero que no necesitas en 1 año.",
        emisor="Gobierno Federal (Banxico)",
    ),
    "NU_CAJITA": InstrumentoRF(
        clave="NU_CAJITA",
        nombre="Nu Cajita 24/7",
        tipo=TipoInstrumento.CUENTA_AHORRO,
        tasa_bruta=0.0650,
        plazo_dias=0,
        liquidez=Liquidez.DIARIA,
        monto_minimo=0.01,
        monto_maximo=None,
        notas="Liquidez inmediata. Rendimiento diario. Sin requisitos adicionales.",
        emisor="Nu México Financiera",
    ),
    "NU_TURBO": InstrumentoRF(
        clave="NU_TURBO",
        nombre="Nu Cajita Turbo",
        tipo=TipoInstrumento.CUENTA_AHORRO,
        tasa_bruta=0.1300,
        plazo_dias=0,
        liquidez=Liquidez.DIARIA,
        monto_minimo=0.01,
        monto_maximo=25_000,
        notas="Requiere 1 compra/mes con tarjeta Nu. Tope $25,000. La mejor tasa líquida.",
        emisor="Nu México Financiera",
    ),
    "MERCADO_PAGO": InstrumentoRF(
        clave="MERCADO_PAGO",
        nombre="Mercado Pago",
        tipo=TipoInstrumento.CUENTA_AHORRO,
        tasa_bruta=0.1300,
        plazo_dias=0,
        liquidez=Liquidez.DIARIA,
        monto_minimo=0.01,
        monto_maximo=25_000,
        notas="Requiere ingresar $3,000/mes. Tope $25,000. Rendimiento diario.",
        emisor="Mercado Pago",
    ),
    "BONDDIA": InstrumentoRF(
        clave="BONDDIA",
        nombre="Bonddia",
        tipo=TipoInstrumento.PAGARE,
        tasa_bruta=0.0700,
        plazo_dias=0,
        liquidez=Liquidez.DIARIA,
        monto_minimo=100,
        monto_maximo=None,
        notas="Fondo gubernamental en cetesdirecto. Liquidez diaria. Ideal para fondo de emergencia.",
        emisor="Gobierno Federal (cetesdirecto)",
    ),
}
