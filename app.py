"""ASESORIA APP — Entry point."""

import streamlit as st
from pathlib import Path


def _cargar_css():
    """Inyecta el CSS custom de la marca."""
    css_path = Path(__file__).parent / "assets" / "style.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def main():
    st.set_page_config(
        page_title="Diego Eduardo · Asesoría Financiera",
        page_icon="Δ",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _cargar_css()

    # ── Sidebar branding ──
    with st.sidebar:
        st.markdown("## Δ *Diego Eduardo*")
        st.caption("CONSULTORÍA · DATOS · ESTRATEGIA")
        st.markdown("---")

    # ── Landing page ──
    st.markdown("# *Asesoría Financiera*")
    st.markdown(
        "Descubre tu perfil de riesgo y simula inversiones en FIBRAs "
        "con datos reales del mercado mexicano."
    )

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📊 Perfilamiento de riesgo")
        st.markdown(
            "Cuestionario de dos secciones que evalúa tu capacidad financiera "
            "y tolerancia psicológica al riesgo, siguiendo lineamientos CNBV."
        )
        if st.button("Ir al cuestionario →", key="btn_cuestionario"):
            st.switch_page("pages/1_cuestionario.py")

    with col2:
        st.markdown("### 💰 Simulador de FIBRAs")
        st.markdown(
            "Proyecta tus inversiones en FIBRAs mexicanas con datos de "
            "dividendos reales. Calcula títulos, rendimientos y metas."
        )
        st.button("Próximamente", key="btn_fibras", disabled=True)


if __name__ == "__main__":
    main()
