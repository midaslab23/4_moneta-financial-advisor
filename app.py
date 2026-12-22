"""
Moneta · Simulador de FIBRAs, renta fija y perfil de inversionista
Ejecutar: streamlit run app.py
"""
import streamlit as st

from src.M1_cuestionario.datos import SECCION_A, SECCION_B
from ui import diseno as ui

INICIAL = {
    # FIBRAs
    "f_fibra": "FUNO11.MX", "f_capital": 50_000, "f_aportacion": 3_000, "f_horizonte": 10, "f_meta": 5_000,
    "f_reinvertir": True, "f_exactas": False,
    # Renta fija
    "r_instrumento": "CETES_28", "r_capital": 50_000, "r_aportacion": 3_000, "r_horizonte": 5, "r_exactas": False,
    # Cuestionario
    **{f"radio_{p.codigo}": 0 for p in SECCION_A}, **{f"slider_{a.codigo}": 3 for a in SECCION_B},
}

PAGINAS = [
    st.Page("pages/2_Simulador_Fibras.py", title="FIBRAs", icon=":material/apartment:", default=True),
    st.Page("pages/1_cuestionario.py", title="Mi perfil", icon=":material/person:", url_path="cuestionario"),
    st.Page("pages/3_Renta_Fija.py", title="Renta fija", icon=":material/shield:", url_path="Renta_Fija"),
]


def main() -> None:
    st.set_page_config(page_title="Moneta | Pon a trabajar tu ahorro", page_icon="assets/iconos/moneda.svg", layout="wide")
    ui.cargar_estilo()
    # Reasignar los valores evita que Streamlit los borre al cambiar de página.
    for clave, valor in INICIAL.items():
        st.session_state[clave] = st.session_state.get(clave, valor)
    pagina = st.navigation(PAGINAS, position="top")
    with st.container(key="menu_movil", horizontal=True, gap="xxsmall"):
        for p in PAGINAS:
            st.page_link(p, icon=None, width="content")
    pagina.run()


if __name__ == "__main__":
    main()
