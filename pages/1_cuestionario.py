"""Mi perfil: cuestionario de capacidad financiera y tolerancia al riesgo."""
import streamlit as st

from src.M1_cuestionario.datos import SECCION_A, SECCION_B
from src.M1_cuestionario.logica import calcular_perfil
from src.M1_cuestionario.recomendaciones import DESCRIPCIONES, obtener_allocation
from ui import diseno as ui

LIKERT = {1: "Muy en desacuerdo", 2: "En desacuerdo", 3: "Neutral", 4: "De acuerdo", 5: "Muy de acuerdo"}
NIVELES = list(DESCRIPCIONES)
estado = st.session_state


def _calcular() -> None:
    puntos_a = [p.opciones[estado[f"radio_{p.codigo}"]].puntos for p in SECCION_A]
    # En las afirmaciones inversas (B6), estar de acuerdo resta tolerancia.
    puntos_b = [6 - estado[f"slider_{a.codigo}"] if a.inversa else estado[f"slider_{a.codigo}"] for a in SECCION_B]
    estado.resultado = calcular_perfil(puntos_a, puntos_b)
    estado.allocation = obtener_allocation(estado.resultado.perfil_final)


def _mostrar_resultado() -> None:
    r, a = estado.resultado, estado.allocation
    st.title(f"Tu perfil: {r.perfil_final}")
    ui.nota(DESCRIPCIONES[r.perfil_final])
    izq, der = st.columns(2, gap="medium")
    with izq, st.container(key="tarjeta_perfil", height="stretch"):
        ui.titulo("perfil", "De dónde sale")
        ui.escala("Lo que puedes arriesgar", f"{r.score_capacidad} de 25", NIVELES, r.perfil_capacidad)
        ui.escala("Lo que aguantas sin perder el sueño", f"{r.score_tolerancia} de 30", NIVELES, r.perfil_tolerancia)
        ui.nota("Entre los dos se toma el más prudente, siguiendo el criterio de la CNBV.")
    with der, st.container(key="tarjeta_reparto", height="stretch"):
        ui.titulo("monedas", "Cómo repartir tu dinero")
        ui.reparto([("Renta fija", "CETES, bonos y pagarés", a.renta_fija, ui.RENTA_FIJA),
                    ("Renta variable", "Acciones, ETFs y FIBRAs", a.renta_variable, ui.RENTA_VARIABLE),
                    ("Efectivo", "Disponible de inmediato", a.efectivo, ui.EFECTIVO)])
    with st.container(horizontal=True):
        if st.button("Simular FIBRAs", type="primary"):
            st.switch_page("pages/2_Simulador_Fibras.py")
        if st.button("Simular renta fija"):
            st.switch_page("pages/3_Renta_Fija.py")


def _cuestionario() -> None:
    with st.form("cuestionario", border=False):
        with st.container(key="tarjeta_seccion_a"):
            ui.titulo("moneda", "Lo que puedes arriesgar")
            ui.nota("Cinco preguntas sobre tu situación económica.")
            for p in SECCION_A:
                st.space("small")
                ui.pregunta(p.codigo, p.dimension)
                st.radio(p.texto, range(len(p.opciones)), key=f"radio_{p.codigo}", horizontal=True,
                         format_func=lambda i, opciones=p.opciones: opciones[i].texto)
        with st.container(key="tarjeta_seccion_b"):
            ui.titulo("escudo", "Lo que aguantas sin perder el sueño")
            ui.nota("Seis afirmaciones. Mueve cada barra según qué tan de acuerdo estás.")
            for a in SECCION_B:
                st.space("small")
                ui.pregunta(a.codigo, a.texto)
                st.select_slider(a.texto, list(LIKERT), key=f"slider_{a.codigo}", format_func=LIKERT.get,
                                 label_visibility="collapsed")
        st.form_submit_button("Ver mi perfil", type="primary", on_click=_calcular)


if "resultado" in estado:
    _mostrar_resultado()
    with st.expander("Cambiar mis respuestas", icon=":material/tune:"):
        _cuestionario()
else:
    st.title("¿Cuánto riesgo va contigo?")
    ui.nota("Once respuestas y sabrás cómo repartir tu dinero: cuánto puedes arriesgar por tu situación, "
            "y cuánto aguantas ver bajar sin vender.")
    _cuestionario()

ui.pie("Tus respuestas no se guardan: se borran al cerrar la página.")
