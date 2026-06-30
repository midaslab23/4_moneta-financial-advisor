"""Página 3 — Dashboard de resultados e historial."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.M1_cuestionario.persistencia import leer_perfiles

st.set_page_config(
    page_title="Resultados · Diego Eduardo",
    page_icon="📈",
    layout="wide",
)

css_path = Path(__file__).resolve().parent.parent / "assets" / "style.css"
if css_path.exists():
   st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## Δ *Diego Eduardo*")
    st.caption("CONSULTORÍA · DATOS · ESTRATEGIA")
    st.markdown("---")

st.markdown("# *Historial de perfiles*")

perfiles = leer_perfiles()

if not perfiles:
    st.info("No hay perfiles guardados todavía. Completa el cuestionario primero.")
else:
    for i, p in enumerate(reversed(perfiles)):
        with st.expander(
            f"**{p['nombre']}** · {p['perfil_final']} · {p['fecha'][:10]}",
            expanded=(i == 0),
        ):
            c1, c2, c3 = st.columns(3)
            with c1:
                st.metric("Capacidad", f"{p['score_capacidad']}/25", p['perfil_capacidad'])
            with c2:
                st.metric("Tolerancia", f"{p['score_tolerancia']}/30", p['perfil_tolerancia'])
            with c3:
                st.metric("Perfil Final", p['perfil_final'])

            alloc = p.get("allocation", {})
            if alloc:
                rf = alloc.get("renta_fija", 0) * 100
                rv = alloc.get("renta_variable", 0) * 100
                ef = alloc.get("efectivo", 0) * 100
                st.markdown(
                    f"**Allocation:** Renta Fija {rf:.0f}% · "
                    f"Renta Variable {rv:.0f}% · Efectivo {ef:.0f}%"
                )
