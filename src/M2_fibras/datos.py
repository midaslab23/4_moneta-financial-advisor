"""Catálogo de FIBRAs mexicanas y estructuras de datos."""

from dataclasses import dataclass, field
from enum import Enum


class FrecuenciaPago(Enum):
    MENSUAL = "Mensual"
    TRIMESTRAL = "Trimestral"


class SectorFIBRA(Enum):
    DIVERSIFICADO = "Diversificado"
    INDUSTRIAL = "Industrial"
    COMERCIAL = "Comercial"
    OFICINAS = "Oficinas"
    HOTELERO = "Hotelero"
    AUTOPISTAS = "Autopistas"
    EDUCACION = "Educación"
    ENERGIA = "Energía"


@dataclass(frozen=True)
class InfoFIBRA:
    """Información base de una FIBRA (estática / de referencia)."""

    ticker: str
    nombre: str
    sector: SectorFIBRA
    frecuencia: FrecuenciaPago
    descripcion: str

    # Datos de referencia (fallback si la API falla)
    precio_referencia: float          # MXN por CBFI
    dividendo_anual_referencia: float  # MXN por CBFI por año
    yield_referencia: float            # Porcentaje (ej. 0.084 = 8.4%)
    fecha_referencia: str = "2026-Q2"  # Fecha de los datos de referencia


@dataclass
class DatosFIBRA:
    """Datos dinámicos obtenidos de la API."""

    ticker: str
    precio_actual: float
    dividendo_anual: float
    yield_actual: float
    ultima_actualizacion: str
    fuente: str = "yfinance"
    es_fallback: bool = False


# ═══════════════════════════════════════════════════════════
#  CATÁLOGO — Datos de referencia Q2 2026
#  Fuentes: Yahoo Finance, FibrasMX.com, reportes trimestrales
# ═══════════════════════════════════════════════════════════

CATALOGO_FIBRAS: dict[str, InfoFIBRA] = {
    "FUNO11.MX": InfoFIBRA(
        ticker="FUNO11.MX",
        nombre="Fibra Uno",
        sector=SectorFIBRA.DIVERSIFICADO,
        frecuencia=FrecuenciaPago.TRIMESTRAL,
        descripcion=(
            "La FIBRA más grande de México. Portafolio diversificado con "
            "centros comerciales, parques industriales y oficinas."
        ),
        precio_referencia=29.36,
        dividendo_anual_referencia=2.47,
        yield_referencia=0.0844,
    ),
    "FIBRAPL14.MX": InfoFIBRA(
        ticker="FIBRAPL14.MX",
        nombre="Fibra Prologis",
        sector=SectorFIBRA.INDUSTRIAL,
        frecuencia=FrecuenciaPago.TRIMESTRAL,
        descripcion=(
            "Enfocada en inmuebles logísticos e industriales. "
            "Respaldada por Prologis, líder global en logística."
        ),
        precio_referencia=68.50,
        dividendo_anual_referencia=3.40,
        yield_referencia=0.0496,
    ),
    "DANHOS13.MX": InfoFIBRA(
        ticker="DANHOS13.MX",
        nombre="Fibra Danhos",
        sector=SectorFIBRA.COMERCIAL,
        frecuencia=FrecuenciaPago.TRIMESTRAL,
        descripcion=(
            "Portafolio premium de centros comerciales y oficinas "
            "en ubicaciones AAA de la CDMX (Reforma, Toreo, etc.)."
        ),
        precio_referencia=26.80,
        dividendo_anual_referencia=1.95,
        yield_referencia=0.0728,
    ),
    "FMTY14.MX": InfoFIBRA(
        ticker="FMTY14.MX",
        nombre="Fibra Monterrey",
        sector=SectorFIBRA.INDUSTRIAL,
        frecuencia=FrecuenciaPago.MENSUAL,
        descripcion=(
            "Enfocada en inmuebles industriales y de oficinas en el "
            "norte de México. Pago mensual de dividendos."
        ),
        precio_referencia=12.40,
        dividendo_anual_referencia=1.00,
        yield_referencia=0.0806,
    ),
    "FIBRAMQ12.MX": InfoFIBRA(
        ticker="FIBRAMQ12.MX",
        nombre="Fibra Macquarie",
        sector=SectorFIBRA.INDUSTRIAL,
        frecuencia=FrecuenciaPago.TRIMESTRAL,
        descripcion=(
            "Portafolio industrial y comercial diversificado. "
            "Gestionada por Macquarie Infrastructure and Real Assets."
        ),
        precio_referencia=23.50,
        dividendo_anual_referencia=1.80,
        yield_referencia=0.0766,
    ),
    "FNOVA17.MX": InfoFIBRA(
        ticker="FNOVA17.MX",
        nombre="Fibra Nova",
        sector=SectorFIBRA.INDUSTRIAL,
        frecuencia=FrecuenciaPago.TRIMESTRAL,
        descripcion=(
            "Portafolio industrial, comercial y de oficinas en el "
            "norte y Bajío de México. Crecimiento acelerado."
        ),
        precio_referencia=36.00,
        dividendo_anual_referencia=2.45,
        yield_referencia=0.0681,
    ),
    "FIBRAHD15.MX": InfoFIBRA(
        ticker="FIBRAHD15.MX",
        nombre="Fibra HD",
        sector=SectorFIBRA.HOTELERO,
        frecuencia=FrecuenciaPago.TRIMESTRAL,
        descripcion=(
            "Enfocada en el sector hotelero y turístico. "
            "Propiedades en destinos clave de México."
        ),
        precio_referencia=16.20,
        dividendo_anual_referencia=1.10,
        yield_referencia=0.0679,
    ),
    "FCFE18.MX": InfoFIBRA(
        ticker="FCFE18.MX",
        nombre="Fibra CFE",
        sector=SectorFIBRA.ENERGIA,
        frecuencia=FrecuenciaPago.TRIMESTRAL,
        descripcion=(
            "Fideicomiso de inversión en energía, enfocado en infraestructura eléctrica. Permite a los inversionistas"
            " participar en la Red Nacional de Transmisión de la CFE y recibir ingresos por la transmisión de electricidad."
        ),
        precio_referencia=24.71,
        dividendo_anual_referencia=2.28,
        yield_referencia=0.0922,
    )
}


def obtener_tickers() -> list[str]:
    """Lista de tickers disponibles."""
    return list(CATALOGO_FIBRAS.keys())


def obtener_nombres() -> dict[str, str]:
    """Mapeo ticker → nombre legible."""
    return {t: f.nombre for t, f in CATALOGO_FIBRAS.items()}
