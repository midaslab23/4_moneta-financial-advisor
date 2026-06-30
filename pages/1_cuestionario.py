"""Página 1 — Cuestionario de perfilamiento de riesgo."""

import sys
from pathlib import Path

import streamlit as st

# Asegurar que src/ sea importable desde pages/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.M1_cuestionario.datos import SECCION_A, SECCION_B, AfirmacionB
from src.M1_cuestionario.logica import calcular_perfil
from src.M1_cuestionario.recomendaciones import obtener_allocation, DESCRIPCIONES
from src.M1_cuestionario.persistencia import guardar_perfil


# ── Constantes UI ──
_LIKERT_LABELS: dict[int, str] = {
    1: "Totalmente en desacuerdo",
    2: "En desacuerdo",
    3: "Neutral",
    4: "De acuerdo",
    5: "Totalmente de acuerdo",
}

_COLORES_PERFIL: dict[str, str] = {
    "Conservador": "#4A6B3A",   # Oliva
    "Moderado":    "#4A6B3A",
    "Balanceado":  "#A37A2B",   # Oro
    "Crecimiento": "#C4963A",   # Oro Bright
    "Agresivo":    "#7A2233",   # Granate
}

_GRECA = "◻ " * 30


# ── Helpers ──
def _cargar_css():
    css_path = Path(__file__).resolve().parent.parent / "assets" / "style.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def _greca():
    st.markdown(
        f'<div class="greca">{_GRECA}</div>',
        unsafe_allow_html=True,
    )


def _mostrar_resultados(puntos_a: list[int], puntos_b: list[int]):
    """Calcula y muestra los resultados del perfilamiento."""
    resultado = calcular_perfil(puntos_a, puntos_b)
    allocation = obtener_allocation(resultado.perfil_final)
    color = _COLORES_PERFIL[resultado.perfil_final]

    # Guardar en session_state para persistencia
    st.session_state["resultado"] = resultado
    st.session_state["allocation"] = allocation

    st.markdown("---")
    _greca()

    # ── Header resultado ──
    st.markdown(f"# *Tu perfil: {resultado.perfil_final}*")
    st.markdown(DESCRIPCIONES[resultado.perfil_final])

    # ── Scores ──
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(
            label="Score Capacidad",
            value=f"{resultado.score_capacidad} / 25",
            delta=resultado.perfil_capacidad,
        )
    with col2:
        st.metric(
            label="Score Tolerancia",
            value=f"{resultado.score_tolerancia} / 30",
            delta=resultado.perfil_tolerancia,
        )
    with col3:
        st.metric(
            label="Perfil Final (CNBV)",
            value=resultado.perfil_final,
            delta="Min(Capacidad, Tolerancia)",
        )

    st.markdown("")

    # ── Allocation recomendada ──
    st.markdown("### *Allocation recomendada*")

    col_rf, col_rv, col_ef = st.columns(3)
    with col_rf:
        pct = allocation.renta_fija * 100
        st.markdown(
            f"""
            <div style="text-align:center; padding:20px; background:#F2EAD3; border-radius:8px; border-left:4px solid #4A6B3A;">
                <div style="font-family:'Inter'; font-size:11px; text-transform:uppercase; letter-spacing:0.1em; color:#4A4F5E;">Renta Fija</div>
                <div style="font-family:'Cormorant Garamond'; font-size:42px; font-weight:600; color:#1A1F2E;">{pct:.0f}%</div>
                <div style="font-family:'Inter'; font-size:12px; color:#4A4F5E;">CETES · Bonos · Pagarés</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_rv:
        pct = allocation.renta_variable * 100
        st.markdown(
            f"""
            <div style="text-align:center; padding:20px; background:#F2EAD3; border-radius:8px; border-left:4px solid #A37A2B;">
                <div style="font-family:'Inter'; font-size:11px; text-transform:uppercase; letter-spacing:0.1em; color:#4A4F5E;">Renta Variable</div>
                <div style="font-family:'Cormorant Garamond'; font-size:42px; font-weight:600; color:#1A1F2E;">{pct:.0f}%</div>
                <div style="font-family:'Inter'; font-size:12px; color:#4A4F5E;">Acciones · ETFs · FIBRAs</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_ef:
        pct = allocation.efectivo * 100
        st.markdown(
            f"""
            <div style="text-align:center; padding:20px; background:#F2EAD3; border-radius:8px; border-left:4px solid #4A4F5E;">
                <div style="font-family:'Inter'; font-size:11px; text-transform:uppercase; letter-spacing:0.1em; color:#4A4F5E;">Efectivo</div>
                <div style="font-family:'Cormorant Garamond'; font-size:42px; font-weight:600; color:#1A1F2E;">{pct:.0f}%</div>
                <div style="font-family:'Inter'; font-size:12px; color:#4A4F5E;">Liquidez inmediata</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("")

    # ── Barra visual de allocation ──
    rf_w = allocation.renta_fija * 100
    rv_w = allocation.renta_variable * 100
    ef_w = allocation.efectivo * 100
    st.markdown(
        f"""
        <div style="display:flex; height:24px; border-radius:4px; overflow:hidden; margin:8px 0 24px 0;">
            <div style="width:{rf_w}%; background:#4A6B3A;" title="Renta Fija {rf_w:.0f}%"></div>
            <div style="width:{rv_w}%; background:#A37A2B;" title="Renta Variable {rv_w:.0f}%"></div>
            <div style="width:{ef_w}%; background:#4A4F5E;" title="Efectivo {ef_w:.0f}%"></div>
        </div>
        <div style="display:flex; justify-content:space-between; font-family:'JetBrains Mono'; font-size:11px; color:#4A4F5E; text-transform:uppercase; letter-spacing:0.05em;">
            <span>● Renta Fija</span>
            <span>● Renta Variable</span>
            <span>● Efectivo</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _greca()

    # ── Guardar perfil ──
    st.markdown("### *Guardar resultado*")
    nombre = st.text_input(
        "Tu nombre (para el historial):",
        placeholder="Diego Eduardo",
    )
    if st.button("Guardar perfil", disabled=not nombre):
        guardar_perfil(nombre, resultado, allocation)
        st.success(f"Perfil guardado para {nombre}.")

    st.markdown(
        "<div style='text-align:center; margin-top:40px; font-family:\"Cormorant Garamond\"; "
        "font-style:italic; font-size:18px; color:#4A4F5E;'>"
        "La regla CNBV asigna el perfil más conservador entre capacidad y tolerancia.</div>",
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════
#  PÁGINA PRINCIPAL
# ══════════════════════════════════════════════════════════

st.set_page_config(
    page_title="Perfilamiento de Riesgo · Diego Eduardo",
    page_icon="📊",
    layout="wide",
)
_cargar_css()

# ── Sidebar ──
with st.sidebar:
    st.markdown("## Δ *Diego Eduardo*")
    st.caption("CONSULTORÍA · DATOS · ESTRATEGIA")
    st.markdown("---")
    st.markdown("**📊 Perfilamiento**")
    st.caption(
        "Cuestionario basado en dos dimensiones:\n"
        "capacidad financiera objetiva y\n"
        "tolerancia psicológica al riesgo."
    )

# ── Header ──
st.markdown("# *Perfilamiento de riesgo*")
st.markdown(
    "Responde las siguientes preguntas para determinar tu perfil de "
    "inversionista. El resultado combina tu **capacidad financiera** "
    "(situación económica real) con tu **tolerancia psicológica** "
    "(disposición emocional ante el riesgo)."
)

_greca()

# ── Formulario ──
with st.form("cuestionario", border=False):

    # ═══ SECCIÓN A ═══
    st.markdown("## *Sección A — Capacidad Financiera*")
    st.caption("CINCO PREGUNTAS SOBRE TU SITUACIÓN ECONÓMICA ACTUAL")
    st.markdown("")

    respuestas_a: list[int] = []

    for pregunta in SECCION_A:
        st.markdown(
            f"**`{pregunta.codigo}`** · {pregunta.dimension}"
        )
        opciones_texto = [op.texto for op in pregunta.opciones]
        seleccion = st.radio(
            pregunta.texto,
            options=range(len(pregunta.opciones)),
            format_func=lambda i, opts=opciones_texto: opts[i],
            key=f"radio_{pregunta.codigo}",
            horizontal=True,
        )
        respuestas_a.append(pregunta.opciones[seleccion].puntos)
        st.markdown("")

    st.markdown("---")

    # ═══ SECCIÓN B ═══
    st.markdown("## *Sección B — Tolerancia Psicológica*")
    st.caption("SEIS AFIRMACIONES · ESCALA 1 (TOTALMENTE EN DESACUERDO) A 5 (TOTALMENTE DE ACUERDO)")
    st.markdown("")

    respuestas_b: list[int] = []

    for afirmacion in SECCION_B:
        st.markdown(f"**`{afirmacion.codigo}`**")
        valor = st.select_slider(
            afirmacion.texto,
            options=[1, 2, 3, 4, 5],
            value=3,
            format_func=lambda v: _LIKERT_LABELS[v],
            key=f"slider_{afirmacion.codigo}",
        )
        # Aplicar inversión si corresponde (B6)
        puntos = (6 - valor) if afirmacion.inversa else valor
        respuestas_b.append(puntos)
        st.markdown("")

    st.markdown("---")

    # ═══ SUBMIT ═══
    enviado = st.form_submit_button(
        "Calcular perfil de riesgo",
        use_container_width=True,
    )

# ── Resultados (fuera del form) ──
if enviado:
    _mostrar_resultados(respuestas_a, respuestas_b)
