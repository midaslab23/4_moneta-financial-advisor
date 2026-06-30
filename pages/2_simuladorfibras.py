"""Página 2 — Simulador de FIBRAs (próximamente)."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

st.set_page_config(
    page_title="Simulador FIBRAs · Diego Eduardo",
    page_icon="💰",
    layout="wide",
)

# CSS
css_path = Path(__file__).resolve().parent.parent / "assets" / "style.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## Δ *Diego Eduardo*")
    st.caption("CONSULTORÍA · DATOS · ESTRATEGIA")
    st.markdown("---")

st.markdown("# *Simulador de FIBRAs*")
st.markdown("### Módulo en desarrollo")
st.markdown(
    "Este módulo permitirá consultar datos de FIBRAs mexicanas en tiempo real, "
    "simular compras de títulos y proyectar ingresos pasivos por dividendos."
)

st.info(
    "**Funcionalidades planeadas:**\n\n"
    "- Consulta dinámica de precios y dividendos (yfinance)\n"
    "- Calculadora de títulos por capital disponible\n"
    "- Proyección de dividendos trimestrales/anuales\n"
    "- Simulación de crecimiento con aportes periódicos\n"
    "- Tiempo estimado para alcanzar meta de ingreso pasivo"
)
