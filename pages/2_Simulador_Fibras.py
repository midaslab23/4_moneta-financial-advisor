"""Página 2 — Simulador de inversiones en FIBRAs mexicanas."""

import sys
from pathlib import Path

import streamlit as st
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.M2_fibras.datos import (
    CATALOGO_FIBRAS, obtener_nombres, FrecuenciaPago,
)
from src.M2_fibras.api_client import obtener_datos_fibra
from src.M2_fibras.logica import SimulacionFIBRA, proyectar_inversion


# ── Config ──
st.set_page_config(
    page_title="Simulador FIBRAs · Diego Eduardo",
    page_icon="💰",
    layout="wide",
)

css_path = Path(__file__).resolve().parent.parent / "assets" / "style.css"
if css_path.exists():
    st.markdown(
        f"<style>{css_path.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )

_GRECA = "▰▰▰▰▰▰▰▰▰▰▰▰" * 12


def _greca():
    st.markdown(
        f'<div class="greca">{_GRECA}</div>', unsafe_allow_html=True,
    )


# ── Sidebar ──
with st.sidebar:
    st.markdown("## Δ *Diego Eduardo*")
    st.caption("CONSULTORÍA · DATOS · ESTRATEGIA")
    st.markdown("---")
    st.markdown("**💰 Simulador FIBRAs**")
    st.caption(
        "Proyecta tus inversiones en FIBRAs\n"
        "mexicanas con datos de dividendos\n"
        "reales o de referencia."
    )

# ── Header ──
st.markdown("# *Simulador de FIBRAs*")
st.markdown(
    "Selecciona una FIBRA, ingresa tu capital y aportes mensuales, "
    "y visualiza cuántos títulos puedes comprar, cuánto dividendo "
    "recibirías y cómo crecería tu portafolio en el tiempo."
)

_greca()

# ══════════════════════════════════════════════════════════
#  PANEL DE CONFIGURACIÓN
# ══════════════════════════════════════════════════════════

nombres = obtener_nombres()
tickers = list(nombres.keys())
labels = [f"{nombres[t]} ({t.replace('.MX','')})" for t in tickers]

col_cfg1, col_cfg2 = st.columns([1, 1])

with col_cfg1:
    st.markdown("### *Selecciona una FIBRA*")
    seleccion_idx = st.selectbox(
        "FIBRA",
        range(len(tickers)),
        format_func=lambda i: labels[i],
        label_visibility="collapsed",
    )
    ticker_seleccionado = tickers[seleccion_idx]
    info = CATALOGO_FIBRAS[ticker_seleccionado]

    # Info card
    st.markdown(
        f"""
        <div style="background:#F2EAD3; padding:16px; border-radius:8px; border-left:4px solid #A37A2B; margin:8px 0;">
            <div style="font-family:'Inter'; font-size:11px; text-transform:uppercase; letter-spacing:0.1em; color:#4A4F5E;">
                {info.sector.value} · Pago {info.frecuencia.value}
            </div>
            <div style="font-family:'Inter'; font-size:14px; color:#1A1F2E; margin-top:6px;">
                {info.descripcion}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_cfg2:
    st.markdown("### *Parámetros de inversión*")
    capital = st.number_input(
        "Capital inicial (MXN)",
        min_value=0.0,
        max_value=50_000_000.0,
        value=50_000.0,
        step=5_000.0,
        format="%.0f",
    )
    aportacion = st.number_input(
        "Aportación mensual (MXN)",
        min_value=0.0,
        max_value=1_000_000.0,
        value=3_000.0,
        step=500.0,
        format="%.0f",
    )
    horizonte = st.slider(
        "Horizonte (años)",
        min_value=1,
        max_value=30,
        value=10,
    )
    meta = st.number_input(
        "Meta de ingreso mensual pasivo (MXN, 0 = sin meta)",
        min_value=0.0,
        max_value=500_000.0,
        value=5_000.0,
        step=1_000.0,
        format="%.0f",
    )
    reinvertir = st.checkbox("Reinvertir dividendos", value=True)

st.markdown("---")

# ══════════════════════════════════════════════════════════
#  RESULTADOS
# ══════════════════════════════════════════════════════════

@st.cache_data(ttl=3600, show_spinner="Consultando datos de la FIBRA...")
def _obtener_datos(ticker: str):
    return obtener_datos_fibra(ticker)


datos = _obtener_datos(ticker_seleccionado)

if datos.es_fallback:
    st.warning(
        f"Usando datos de referencia ({datos.ultima_actualizacion}). "
        "Instala `yfinance` para datos en tiempo real: `pip install yfinance`"
    )

# ── Ejecutar simulación ──
sim = SimulacionFIBRA(
    ticker=ticker_seleccionado,
    capital_inicial=capital,
    aportacion_mensual=aportacion,
    reinvertir_dividendos=reinvertir,
    horizonte_anios=horizonte,
    meta_ingreso_mensual=meta,
)

resultado = proyectar_inversion(sim, datos)

# ── Snapshot día 0 ──
st.markdown("## *Hoy*")

c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    st.metric("Precio CBFI", f"${datos.precio_actual:,.2f}")
with c2:
    st.metric("Títulos que compras", f"{resultado.titulos_iniciales:,}")
with c3:
    div_por_cbfi = datos.dividendo_anual / (12 if info.frecuencia == FrecuenciaPago.MENSUAL else 4)
    freq_label_corto = "mensual" if info.frecuencia == FrecuenciaPago.MENSUAL else "trimestral"
    st.metric("Dividendo/CBFI", f"${div_por_cbfi:,.2f}", delta=freq_label_corto)
with c4:
    st.metric("Div. anual est.", f"${resultado.dividendo_anual_inicial:,.0f}")
with c5:
    st.metric("Yield", f"{resultado.yield_pct:.1f}%")

st.caption(
    f"FUENTE · {datos.fuente.upper()} · {datos.ultima_actualizacion} · "
    f"SOBRANTE: ${resultado.cambio_sobrante:,.2f} MXN"
)

st.markdown("")

# Cards de dividendo
c_t, c_m, c_a = st.columns(3)
freq_label = "mensual" if info.frecuencia == FrecuenciaPago.MENSUAL else "trimestral"

with c_t:
    div_trim = resultado.dividendo_trimestral_inicial
    st.markdown(
        f"""
        <div style="text-align:center; padding:20px; background:#F2EAD3; border-radius:8px; border-left:4px solid #4A6B3A;">
            <div style="font-family:'Inter'; font-size:11px; text-transform:uppercase; letter-spacing:0.1em; color:#4A4F5E;">
                Dividendo {freq_label}
            </div>
            <div style="font-family:'JetBrains Mono'; font-size:38px; font-weight:600; color:#1A1F2E;">
                ${div_trim:,.0f}
            </div>
        </div>
        """, unsafe_allow_html=True,
    )
with c_m:
    st.markdown(
        f"""
        <div style="text-align:center; padding:20px; background:#F2EAD3; border-radius:8px; border-left:4px solid #A37A2B;">
            <div style="font-family:'Inter'; font-size:11px; text-transform:uppercase; letter-spacing:0.1em; color:#4A4F5E;">
                Ingreso mensual est.
            </div>
            <div style="font-family:'JetBrains Mono'; font-size:38px; font-weight:600; color:#1A1F2E;">
                ${resultado.ingreso_mensual_inicial:,.0f}
            </div>
        </div>
        """, unsafe_allow_html=True,
    )
with c_a:
    st.markdown(
        f"""
        <div style="text-align:center; padding:20px; background:#F2EAD3; border-radius:8px; border-left:4px solid #4A4F5E;">
            <div style="font-family:'Inter'; font-size:11px; text-transform:uppercase; letter-spacing:0.1em; color:#4A4F5E;">
                Dividendo anual est.
            </div>
            <div style="font-family:'JetBrains Mono'; font-size:38px; font-weight:600; color:#1A1F2E;">
                ${resultado.dividendo_anual_inicial:,.0f}
            </div>
        </div>
        """, unsafe_allow_html=True,
    )

_greca()

# ── Proyección ──
st.markdown(f"## *Proyección a {horizonte} años*")

if resultado.meses_para_meta is not None:
    anios_meta = resultado.meses_para_meta // 12
    meses_rest = resultado.meses_para_meta % 12
    if anios_meta > 0:
        tiempo_str = f"{anios_meta} años y {meses_rest} meses"
    else:
        tiempo_str = f"{meses_rest} meses"
    st.success(
        f"Alcanzas tu meta de **${meta:,.0f}/mes** en ingreso pasivo en "
        f"**{tiempo_str}** ({resultado.meses_para_meta} meses)."
    )
elif meta > 0:
    st.info(
        f"Con estos parámetros, no alcanzas la meta de ${meta:,.0f}/mes "
        f"en {horizonte} años. Prueba aumentar el aporte o el horizonte."
    )

# Tabla anual
st.markdown("### *Evolución anual*")
hitos = [s for s in resultado.snapshots if s.mes % 12 == 0]

if hitos:
    rows_html = ""
    for s in hitos:
        anio = s.mes // 12
        rows_html += f"""
        <tr style="border-bottom:1px solid rgba(163,122,43,0.15);">
            <td style="font-weight:500; padding:8px 4px;">Año {anio}</td>
            <td style="text-align:right; padding:8px 4px;">{s.titulos:,}</td>
            <td style="text-align:right; padding:8px 4px;">${s.valor_portafolio:,.0f}</td>
            <td style="text-align:right; padding:8px 4px;">${s.capital_invertido:,.0f}</td>
            <td style="text-align:right; padding:8px 4px;">${s.dividendo_acumulado:,.0f}</td>
            <td style="text-align:right; padding:8px 4px; font-family:'JetBrains Mono';">${s.ingreso_mensual:,.0f}</td>
        </tr>
        """

    st.markdown(
        f"""
        <div style="overflow-x:auto;">
        <table style="width:100%; border-collapse:collapse; font-family:'Inter'; font-size:14px;">
            <thead>
                <tr style="border-bottom:2px solid #A37A2B; text-transform:uppercase; font-size:11px; letter-spacing:0.08em; color:#4A4F5E;">
                    <th style="text-align:left; padding:8px 4px;">Periodo</th>
                    <th style="text-align:right; padding:8px 4px;">Títulos</th>
                    <th style="text-align:right; padding:8px 4px;">Valor portafolio</th>
                    <th style="text-align:right; padding:8px 4px;">Capital invertido</th>
                    <th style="text-align:right; padding:8px 4px;">Div. acumulado</th>
                    <th style="text-align:right; padding:8px 4px;">Ingreso/mes</th>
                </tr>
            </thead>
            <tbody>{rows_html}</tbody>
        </table>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("")

# ── Gráfica ──
st.markdown("### *Crecimiento del portafolio*")

chart_data = {"Mes": [], "Valor del portafolio": [], "Capital invertido": []}
for s in resultado.snapshots:
    if s.mes % 3 == 0 or s.mes == len(resultado.snapshots):
        chart_data["Mes"].append(s.mes)
        chart_data["Valor del portafolio"].append(s.valor_portafolio)
        chart_data["Capital invertido"].append(s.capital_invertido)

df_chart = pd.DataFrame(chart_data).set_index("Mes")
st.line_chart(df_chart, color=["#A37A2B", "#4A4F5E"])

st.caption(
    "NOTA · Modelo simplificado: precio constante (sin apreciación), "
    "dividendo constante, sin comisiones ni impuestos. "
    "La proyección es ilustrativa, no constituye asesoría de inversión."
)

_greca()

# ── Comparador ──
with st.expander("Comparar todas las FIBRAs del catálogo"):
    comp_rows = ""
    for t, f in CATALOGO_FIBRAS.items():
        freq = "Mensual" if f.frecuencia == FrecuenciaPago.MENSUAL else "Trimestral"
        titulos_ej = int(50_000 / f.precio_referencia) if f.precio_referencia > 0 else 0
        div_anual_ej = titulos_ej * f.dividendo_anual_referencia
        comp_rows += f"""
        <tr style="border-bottom:1px solid rgba(163,122,43,0.15);">
            <td style="font-weight:500; padding:6px 4px;">{f.nombre}</td>
            <td style="padding:6px 4px;">{f.sector.value}</td>
            <td style="text-align:right; padding:6px 4px;">${f.precio_referencia:,.2f}</td>
            <td style="text-align:right; padding:6px 4px;">{f.yield_referencia*100:.1f}%</td>
            <td style="text-align:center; padding:6px 4px;">{freq}</td>
            <td style="text-align:right; padding:6px 4px;">{titulos_ej:,}</td>
            <td style="text-align:right; padding:6px 4px; font-family:'JetBrains Mono';">${div_anual_ej:,.0f}</td>
        </tr>
        """

    st.markdown(
        f"""
        <div style="overflow-x:auto;">
        <table style="width:100%; border-collapse:collapse; font-family:'Inter'; font-size:13px;">
            <thead>
                <tr style="border-bottom:2px solid #A37A2B; text-transform:uppercase; font-size:10px; letter-spacing:0.08em; color:#4A4F5E;">
                    <th style="text-align:left; padding:6px 4px;">FIBRA</th>
                    <th style="text-align:left; padding:6px 4px;">Sector</th>
                    <th style="text-align:right; padding:6px 4px;">Precio</th>
                    <th style="text-align:right; padding:6px 4px;">Yield</th>
                    <th style="text-align:center; padding:6px 4px;">Frecuencia</th>
                    <th style="text-align:right; padding:6px 4px;">Títulos c/$50k</th>
                    <th style="text-align:right; padding:6px 4px;">Div. anual c/$50k</th>
                </tr>
            </thead>
            <tbody>{comp_rows}</tbody>
        </table>
        </div>
        <p style="font-family:'JetBrains Mono'; font-size:10px; color:#4A4F5E; margin-top:8px;">
            DATOS DE REFERENCIA Q2 2026 · INSTALA YFINANCE PARA DATOS EN TIEMPO REAL
        </p>
        """,
        unsafe_allow_html=True,
    )
