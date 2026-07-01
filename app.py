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
    def sidebar_brand():
        with st.sidebar:
            st.markdown("## Δ *Diego Eduardo*")
            st.caption("CONSULTORÍA · ECONOMÍA · ESTRATEGIA")
            st.markdown("---")
            st.markdown(
            "[App Bursátil →](https://1proyectoappbursatildeeh-amzjwuzutmzsor9eakhgge.streamlit.app/)",)
            st.markdown("---")
            st.markdown("""
            <a href="https://www.linkedin.com/in/diegoeduardoenriquezhernandez/" target="_blank">
                <img src="https://cdn-icons-png.flaticon.com/512/174/174857.png" width="26" style="vertical-align:middle"/>
                &nbsp;   Ver perfil en LinkedIn
            </a><br><br>
            Economics · ML/Data Science · Finance
            """, unsafe_allow_html=True)

    # ── Landing page ──
    st.markdown("# *Asesoría Financiera*")
    st.markdown(
        "Descubre tu perfil de riesgo y simula inversiones en FIBRAs  y renta fija"
        "con datos reales del mercado mexicano."
    )

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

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
        if st.button("Ir al simulador", key="btn_fibras"):
            st.switch_page("pages/2_Simulador_Fibras.py") 

    with col3:
        st.markdown("### 📈 Simulador de renta fija")
        st.markdown(
            "Simula inversiones en CETES,Bonddia y otros instrumentos de "
            "renta fija. Calcula rendimientos y metas de inversión."
        )
        if st.button("Ir al simulador", key="btn_rentafija"):
            st.switch_page("pages/3_Renta_Fija.py")
if __name__ == "__main__":
    main()
