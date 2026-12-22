"""Renta fija: cuánto crece tu dinero en CETES y cuentas de ahorro."""
import streamlit as st

from src.M3_rentafija.datos import CATALOGO_RF, ISR_RETENCION_ANUAL
from src.M3_rentafija.logica import ParametrosRF, simular_renta_fija
from ui import diseno as ui
from ui import monedas, plan

CAMPOS = ("capital", "aportacion")
ISR = f"{ISR_RETENCION_ANUAL * 100:.1f}%"


def _tope(inst) -> str:
    return ui.pesos(inst.monto_maximo) if inst.monto_maximo else "Sin tope"


def _plazo(inst) -> str:
    return f"{inst.plazo_dias} días" if inst.plazo_dias else "Diaria"


estado = st.session_state
st.title("Haz crecer tu dinero con calma")

izq, der = st.columns([1, 2.45], gap="medium")
with izq, st.container(key="tarjeta_plan"):
    ui.titulo("moneda", "Tu plan")
    st.selectbox("Dónde lo pones", list(CATALOGO_RF), key="r_instrumento",
                 format_func=lambda k: f"{CATALOGO_RF[k].nombre} ({CATALOGO_RF[k].tasa_bruta * 100:.2f}%)")
    capital, aportacion = plan.capturar("r", CAMPOS)
    plan.exactas("r", CAMPOS)

inst, horizonte = CATALOGO_RF[estado.r_instrumento], estado.r_horizonte
resultados = {k: simular_renta_fija(ParametrosRF(clave=k, capital_inicial=capital, aportacion_mensual=aportacion,
                                                 horizonte_anios=horizonte), i) for k, i in CATALOGO_RF.items()}
resultado = resultados[inst.clave]

with der, st.container(key="tarjeta_resultado"):
    arriba = st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="bottom")
    with arriba.container(width="content"):
        ui.cifra(f"En {plan.anios(horizonte)} tendrías", ui.pesos(resultado.valor_final))
    with arriba.container(width="content"):
        ui.datos([(ui.pesos(resultado.rendimiento_total), "rendimiento, ya sin ISR"),
                  (f"{inst.tasa_bruta * 100:.2f}%", "tasa al año, antes de ISR")])
    if resultado.snapshots:
        monedas.mostrar([(s.anio, s.capital_invertido, s.rendimiento_acumulado) for s in resultado.snapshots],
                        "Lo que pusiste", "Lo que ganaste", "monedas_renta")

with st.container(key="tarjeta_instrumento"):
    ui.titulo("escudo", inst.nombre)
    ui.nota(inst.notas)
    ui.datos([(inst.tipo.value, "tipo"), (_plazo(inst), "liquidez" if not inst.plazo_dias else "plazo"),
              (_tope(inst), "monto máximo"), (inst.emisor, "emisor")])
    if resultado.snapshots:
        with st.expander("Ver año por año"):
            ui.tabla(["Año", "Lo que pusiste", "Rendimiento del año", "Rendimiento acumulado", "Valor total"],
                     [[f"Año {s.anio}", ui.pesos(s.capital_invertido), ui.pesos(s.rendimiento_anio),
                       ui.pesos(s.rendimiento_acumulado), ui.pesos(s.valor_total)] for s in resultado.snapshots])

with st.container(key="tarjeta_comparar"):
    ui.titulo("crecer", "Compara todas las opciones")
    ui.nota(f"El mismo plan en cada una: {ui.pesos(capital)} al inicio y {ui.pesos(aportacion)} al mes durante {plan.anios(horizonte)}.")
    ui.tabla(["Instrumento", "Tasa", "Liquidez", "Tope", "Rendimiento", "Valor final"],
             [[i.nombre, f"{i.tasa_bruta * 100:.2f}%", _plazo(i), _tope(i), ui.pesos(resultados[k].rendimiento_total),
               ui.pesos(resultados[k].valor_final)] for k, i in CATALOGO_RF.items()], list(CATALOGO_RF).index(inst.clave))

ui.pie(f"Tasas de referencia de {inst.fecha_referencia} (Banxico y sitios oficiales): cambian cada semana en CETES y cuando el emisor decide en "
       f"las cuentas. Reinversión automática y retención de ISR 2026 de {ISR} anual sobre el capital.")
