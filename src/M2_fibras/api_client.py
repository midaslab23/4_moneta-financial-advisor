"""Cliente para obtener datos de FIBRAs vía yfinance con fallback a datos estáticos."""

from datetime import datetime

import pandas as pd

from .datos import CATALOGO_FIBRAS, DatosFIBRA

try:
    import yfinance as yf
    _YF_DISPONIBLE = True
except ImportError:
    _YF_DISPONIBLE = False


def _dividendos_12_meses(pagos: pd.Series, hoy: pd.Timestamp | None = None) -> float | None:
    """Suma lo pagado por título en el último año. None si Yahoo no trae historial."""
    if pagos.empty:
        return None
    hoy = hoy or pd.Timestamp.now(tz=pagos.index.tz)
    return float(pagos[pagos.index > hoy - pd.DateOffset(years=1)].sum())


def obtener_datos_fibra(ticker: str) -> DatosFIBRA:
    """Obtiene precio y dividendo actuales de una FIBRA.

    Intenta yfinance primero; si falla, usa datos de referencia del catálogo.
    """
    if ticker not in CATALOGO_FIBRAS:
        raise ValueError(f"Ticker desconocido: '{ticker}'")

    info_base = CATALOGO_FIBRAS[ticker]

    # ── Intento con yfinance ──
    if _YF_DISPONIBLE:
        try:
            t = yf.Ticker(ticker)
            info = t.info

            precio = info.get("regularMarketPrice") or info.get("previousClose")

            if precio and precio > 0:
                # Yahoo a veces da en trailingAnnualDividendRate un solo pago en vez del año, y
                # dividendYield unas veces en porcentaje y otras en proporción. Se suman los
                # pagos de los últimos 12 meses y el rendimiento sale de dividirlos entre el precio.
                div_rate = _dividendos_12_meses(t.dividends)
                if div_rate is None:
                    div_rate = info_base.dividendo_anual_referencia
                div_yield = div_rate / precio

                return DatosFIBRA(
                    ticker=ticker,
                    precio_actual=float(precio),
                    dividendo_anual=float(div_rate),
                    yield_actual=float(div_yield),
                    ultima_actualizacion=datetime.now().isoformat(timespec="seconds"),
                    fuente="yfinance",
                    es_fallback=False,
                )
        except Exception:
            pass  # Fallback a datos estáticos

    # ── Fallback ──
    return DatosFIBRA(
        ticker=ticker,
        precio_actual=info_base.precio_referencia,
        dividendo_anual=info_base.dividendo_anual_referencia,
        yield_actual=info_base.yield_referencia,
        ultima_actualizacion=info_base.fecha_referencia,
        fuente="catálogo estático",
        es_fallback=True,
    )


def obtener_datos_multiples(tickers: list[str]) -> dict[str, DatosFIBRA]:
    """Obtiene datos para múltiples FIBRAs."""
    return {t: obtener_datos_fibra(t) for t in tickers}
