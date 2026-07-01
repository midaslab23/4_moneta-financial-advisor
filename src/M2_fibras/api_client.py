"""Cliente para obtener datos de FIBRAs vía yfinance con fallback a datos estáticos."""

from datetime import datetime

from .datos import CATALOGO_FIBRAS, DatosFIBRA

try:
    import yfinance as yf
    _YF_DISPONIBLE = True
except ImportError:
    _YF_DISPONIBLE = False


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
            div_rate = info.get("trailingAnnualDividendRate")
            div_yield = info.get("dividendYield")

            if precio and precio > 0:
                # Si no hay dividendo en info, calcular desde historial
                if not div_rate:
                    divs = t.dividends
                    if len(divs) >= 4:
                        div_rate = divs.tail(4).sum()
                    else:
                        div_rate = info_base.dividendo_anual_referencia

                if not div_yield and div_rate:
                    div_yield = div_rate / precio

                return DatosFIBRA(
                    ticker=ticker,
                    precio_actual=float(precio),
                    dividendo_anual=float(div_rate or 0),
                    yield_actual=float(div_yield or 0),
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
