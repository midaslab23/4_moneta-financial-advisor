"""Página 3 — Simulador de Renta Fija (CETES, cuentas de ahorro)."""

import sys
from pathlib import Path

import streamlit as st
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.M3_rentafija.datos import CATALOGO_RF, TipoInstrumento, ISR_RETENCION_ANUAL
from src.M3_rentafija.logica import ParametrosRF, simular_renta_fija


# ── Config ──
st.set_page_config(
    page_title="Renta Fija · Diego Eduardo",
    page_icon="🏦",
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
    st.markdown(f'<div class="greca">{_GRECA}</div>', unsafe_allow_html=True)


# ── Sidebar ──
with st.sidebar:
    st.markdown("## Δ *Diego Eduardo*")
    st.caption("CONSULTORÍA · DATOS · ESTRATEGIA")
    st.markdown("---")
    st.markdown("**🏦 Renta Fija**")
    st.caption(
        "Simula inversiones en CETES,\n"
        "cuentas de ahorro y pagarés\n"
        "con tasas actualizadas."
    )

# ── Header ──
st.markdown("# *Simulador de Renta Fija*")
st.markdown(
    "Compara instrumentos de bajo riesgo del mercado mexicano: "
    "CETES (gobierno), cuentas de ahorro fintech y pagarés. "
    "Visualiza cómo crece tu dinero año a año separando capital de rendimiento."
)

_greca()

# ══════════════════════════════════════════════════════════
#  CONFIGURACIÓN
# ══════════════════════════════════════════════════════════

instrumentos = list(CATALOGO_RF.values())
labels = [f"{i.nombre} ({i.tasa_bruta*100:.2f}%)" for i in instrumentos]

col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### *Instrumento*")
    sel_idx = st.selectbox(
        "Selecciona", range(len(instrumentos)),
        format_func=lambda i: labels[i],
        label_visibility="collapsed",
    )
    inst = instrumentos[sel_idx]

    # Info card
    tipo_str = inst.tipo.value
    tope_str = f"Tope: ${inst.monto_maximo:,.0f}" if inst.monto_maximo else "Sin tope"
    st.markdown(
        f"""
        <div style="background:#F2EAD3; padding:16px; border-radius:8px; border-left:4px solid #A37A2B; margin:8px 0;">
            <div style="font-family:'Inter'; font-size:11px; text-transform:uppercase; letter-spacing:0.1em; color:#4A4F5E;">
                {tipo_str} · {inst.liquidez.value} · {tope_str}
            </div>
            <div style="font-family:'Inter'; font-size:14px; color:#1A1F2E; margin-top:6px;">
                {inst.notas}
            </div>
            <div style="font-family:'JetBrains Mono'; font-size:11px; color:#4A4F5E; margin-top:6px;">
                {inst.emisor} · ISR 2026: {ISR_RETENCION_ANUAL*100:.1f}% anual sobre capital
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown("### *Parámetros*")
    capital = st.number_input(
        "Capital inicial (MXN)", min_value=0.0, max_value=50_000_000.0,
        value=50_000.0, step=5_000.0, format="%.0f",
    )
    aportacion = st.number_input(
        "Aportación mensual (MXN)", min_value=0.0, max_value=1_000_000.0,
        value=3_000.0, step=500.0, format="%.0f",
    )
    horizonte = st.slider("Horizonte (años)", 1, 30, 5)

st.markdown("---")

# ══════════════════════════════════════════════════════════
#  RESULTADOS
# ══════════════════════════════════════════════════════════

params = ParametrosRF(
    clave=inst.clave,
    capital_inicial=capital,
    aportacion_mensual=aportacion,
    horizonte_anios=horizonte,
)

resultado = simular_renta_fija(params, inst)

# ── Métricas principales ──
st.markdown("## *Resultado*")

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Valor final", f"${resultado.valor_final:,.0f}")
with c2:
    st.metric("Rendimiento total", f"${resultado.rendimiento_total:,.0f}")
with c3:
    st.metric("Capital invertido", f"${resultado.capital_total_invertido:,.0f}")
with c4:
    st.metric("Tasa bruta", f"{inst.tasa_bruta*100:.2f}%")

st.caption(
    f"DATOS DE REFERENCIA {inst.fecha_referencia} · "
    f"ISR {ISR_RETENCION_ANUAL*100:.1f}% · "
    f"PLAZO {inst.plazo_dias}d" if inst.plazo_dias > 0 else
    f"DATOS DE REFERENCIA {inst.fecha_referencia} · "
    f"ISR {ISR_RETENCION_ANUAL*100:.1f}% · LIQUIDEZ DIARIA"
)

_greca()

# ── Gráfica de barras apiladas ──
st.markdown("### *Capital vs Rendimiento por año*")

if resultado.snapshots:
    max_val = max(s.valor_total for s in resultado.snapshots)

    bars_html = ""
    for s in resultado.snapshots:
        cap_pct = (s.capital_invertido / max_val * 100) if max_val > 0 else 0
        rend_pct = (s.rendimiento_acumulado / max_val * 100) if max_val > 0 else 0

        bars_html += f"""
        <div style="display:flex; align-items:center; margin:6px 0; gap:12px;">
            <div style="font-family:'Inter'; font-size:13px; font-weight:500; width:50px; text-align:right; color:#1A1F2E;">
                Año {s.anio}
            </div>
            <div style="flex:1; display:flex; height:32px; border-radius:4px; overflow:hidden; background:rgba(163,122,43,0.08);">
                <div style="width:{cap_pct}%; background:#4A4F5E;" title="Capital: ${s.capital_invertido:,.0f}"></div>
                <div style="width:{rend_pct}%; background:#A37A2B;" title="Rendimiento: ${s.rendimiento_acumulado:,.0f}"></div>
            </div>
            <div style="font-family:'JetBrains Mono'; font-size:12px; width:100px; text-align:right; color:#1A1F2E;">
                ${s.valor_total:,.0f}
            </div>
        </div>
        """

    st.markdown(
        f"""
        <div style="margin:16px 0;">
            {bars_html}
        </div>
        <div style="display:flex; gap:24px; font-family:'Inter'; font-size:12px; color:#4A4F5E; margin-top:8px;">
            <span><span style="display:inline-block; width:12px; height:12px; background:#4A4F5E; border-radius:2px; margin-right:4px;"></span>Capital invertido</span>
            <span><span style="display:inline-block; width:12px; height:12px; background:#A37A2B; border-radius:2px; margin-right:4px;"></span>Rendimiento acumulado</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("")

# ── Tabla detallada ──
st.markdown("### *Evolución anual*")

if resultado.snapshots:
    rows_html = ""
    for s in resultado.snapshots:
        rows_html += f"""
        <tr style="border-bottom:1px solid rgba(163,122,43,0.15);">
            <td style="font-weight:500; padding:8px 4px;">Año {s.anio}</td>
            <td style="text-align:right; padding:8px 4px;">${s.capital_invertido:,.0f}</td>
            <td style="text-align:right; padding:8px 4px;">${s.rendimiento_anio:,.0f}</td>
            <td style="text-align:right; padding:8px 4px;">${s.rendimiento_acumulado:,.0f}</td>
            <td style="text-align:right; padding:8px 4px; font-family:'JetBrains Mono'; font-weight:500;">${s.valor_total:,.0f}</td>
        </tr>
        """

    st.markdown(
        f"""
        <div style="overflow-x:auto;">
        <table style="width:100%; border-collapse:collapse; font-family:'Inter'; font-size:14px;">
            <thead>
                <tr style="border-bottom:2px solid #A37A2B; text-transform:uppercase; font-size:11px; letter-spacing:0.08em; color:#4A4F5E;">
                    <th style="text-align:left; padding:8px 4px;">Periodo</th>
                    <th style="text-align:right; padding:8px 4px;">Capital invertido</th>
                    <th style="text-align:right; padding:8px 4px;">Rend. del año</th>
                    <th style="text-align:right; padding:8px 4px;">Rend. acumulado</th>
                    <th style="text-align:right; padding:8px 4px;">Valor total</th>
                </tr>
            </thead>
            <tbody>{rows_html}</tbody>
        </table>
        </div>
        """,
        unsafe_allow_html=True,
    )

_greca()

# ── Comparador ──
st.markdown("### *Comparador de instrumentos*")
st.markdown(
    f"Simulación con **${capital:,.0f}** iniciales + "
    f"**${aportacion:,.0f}/mes** a **{horizonte} años**:"
)

comp_rows = ""
for clave, inst_comp in CATALOGO_RF.items():
    p = ParametrosRF(clave=clave, capital_inicial=capital,
                     aportacion_mensual=aportacion, horizonte_anios=horizonte)
    r = simular_renta_fija(p, inst_comp)
    tope = f"${inst_comp.monto_maximo:,.0f}" if inst_comp.monto_maximo else "—"
    liquidez = "Diaria" if inst_comp.plazo_dias == 0 else f"{inst_comp.plazo_dias}d"

    # Highlight row if it's the selected instrument
    bg = "background:rgba(163,122,43,0.08);" if clave == resultado.clave else ""

    comp_rows += f"""
    <tr style="border-bottom:1px solid rgba(163,122,43,0.15); {bg}">
        <td style="font-weight:500; padding:6px 4px;">{inst_comp.nombre}</td>
        <td style="text-align:right; padding:6px 4px;">{inst_comp.tasa_bruta*100:.2f}%</td>
        <td style="text-align:center; padding:6px 4px;">{liquidez}</td>
        <td style="text-align:center; padding:6px 4px;">{tope}</td>
        <td style="text-align:right; padding:6px 4px;">${r.rendimiento_total:,.0f}</td>
        <td style="text-align:right; padding:6px 4px; font-family:'JetBrains Mono'; font-weight:500;">${r.valor_final:,.0f}</td>
    </tr>
    """

st.markdown(
    f"""
    <div style="overflow-x:auto;">
    <table style="width:100%; border-collapse:collapse; font-family:'Inter'; font-size:13px;">
        <thead>
            <tr style="border-bottom:2px solid #A37A2B; text-transform:uppercase; font-size:10px; letter-spacing:0.08em; color:#4A4F5E;">
                <th style="text-align:left; padding:6px 4px;">Instrumento</th>
                <th style="text-align:right; padding:6px 4px;">Tasa bruta</th>
                <th style="text-align:center; padding:6px 4px;">Liquidez</th>
                <th style="text-align:center; padding:6px 4px;">Tope</th>
                <th style="text-align:right; padding:6px 4px;">Rendimiento</th>
                <th style="text-align:right; padding:6px 4px;">Valor final</th>
            </tr>
        </thead>
        <tbody>{comp_rows}</tbody>
    </table>
    </div>
    """,
    unsafe_allow_html=True,
)

st.caption(
    "NOTA · Simulación con reinversión automática. "
    "ISR 2026: retención 0.90% anual sobre capital. "
    "Las tasas son de referencia y pueden cambiar semanalmente (CETES) "
    "o por decisión del emisor (cuentas de ahorro). "
    "No constituye asesoría de inversión."
)
