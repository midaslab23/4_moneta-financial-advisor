"""FIBRAs: cuánto recibirías de dividendos si inviertes cada mes."""
from datetime import datetime

import pandas as pd
import streamlit as st

from src.M2_fibras.api_client import obtener_datos_fibra
from src.M2_fibras.datos import CATALOGO_FIBRAS, DatosFIBRA, FrecuenciaPago
from src.M2_fibras.logica import SimulacionFIBRA, proyectar_inversion
from ui import diseno as ui
from ui import monedas, plan, viz

CAMPOS = ("capital", "aportacion", "meta")
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


@st.cache_data(ttl=3600, show_spinner="Consultando precios…")
def _obtener_datos(ticker: str) -> DatosFIBRA:
    return obtener_datos_fibra(ticker)


def _nombre(ticker: str) -> str:
    return f"{CATALOGO_FIBRAS[ticker].nombre} ({ticker.replace('.MX', '')})"


def _fuente(datos: DatosFIBRA) -> str:
    if datos.es_fallback:
        return f"Precios de referencia, {datos.ultima_actualizacion}."
    f = datetime.fromisoformat(datos.ultima_actualizacion)
    return f"Precio y dividendos de Yahoo Finance, consultados el {f.day} {MESES[f.month - 1]} {f.year}."


estado = st.session_state
st.title("Pon a trabajar tu ahorro")

izq, der = st.columns([1, 2.45], gap="medium")
with izq, st.container(key="tarjeta_plan"):
    ui.titulo("moneda", "Tu plan")
    st.selectbox("FIBRA", list(CATALOGO_FIBRAS), format_func=_nombre, key="f_fibra",
                 help="Una FIBRA es dueña de inmuebles y reparte sus rentas. Compras títulos en la bolsa, como una acción.")
    capital, aportacion, meta = plan.capturar("f", CAMPOS)
    st.checkbox("Reinvertir los dividendos", key="f_reinvertir")
    plan.exactas("f", CAMPOS)

info, horizonte = CATALOGO_FIBRAS[estado.f_fibra], estado.f_horizonte
datos = _obtener_datos(estado.f_fibra)
resultado = proyectar_inversion(SimulacionFIBRA(
    ticker=estado.f_fibra, capital_inicial=capital, aportacion_mensual=aportacion,
    reinvertir_dividendos=estado.f_reinvertir, horizonte_anios=horizonte, meta_ingreso_mensual=meta), datos)
final = resultado.snapshots[-1]
anuales = [s for s in resultado.snapshots if s.mes % 12 == 0]
mensual = info.frecuencia == FrecuenciaPago.MENSUAL

with der, st.container(key="tarjeta_resultado"):
    arriba = st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="bottom")
    with arriba.container(width="content"):
        ui.cifra(f"En {plan.anios(horizonte)} recibirías", ui.pesos(final.ingreso_mensual), "al mes en dividendos")
    with arriba.container(width="content"):
        ui.datos([(ui.pesos(final.valor_portafolio), "Valor de tu portafolio")])
    monedas.mostrar(
        [(s.mes // 12, s.capital_invertido, s.dividendo_acumulado) for s in anuales], "Lo que pusiste",
        "Dividendos que reinvertiste" if estado.f_reinvertir else "Dividendos que cobraste", "monedas_fibras")
    if resultado.meses_para_meta is not None:
        ui.aviso(f"Llegas a {ui.pesos(meta)} al mes en {plan.tiempo(resultado.meses_para_meta)}.", logro=True)
    elif meta > 0:
        ui.aviso(f"Con este plan no llegas a {ui.pesos(meta)} al mes en {plan.anios(horizonte)}. "
                 "Prueba con más aportación o más tiempo.")

if datos.es_fallback:
    st.warning(f"Yahoo Finance no respondió: usamos los precios de referencia de {datos.ultima_actualizacion}.")

with st.container(key="tarjeta_hoy"):
    ui.titulo("edificio", f"{info.nombre}, hoy")
    ui.nota(f"{info.sector.value}. {info.descripcion}")
    periodo = "mes" if mensual else "trimestre"
    ui.datos([
        (ui.pesos(datos.precio_actual, 2), "precio por título"),
        (ui.pesos(datos.dividendo_anual / (12 if mensual else 4), 2), f"dividendo por título, cada {periodo}"),
        (f"{resultado.yield_pct:.1f}%", "dividendo al año sobre el precio"),
    ])
    st.space("small")
    ui.nota(f"Con tus primeros {ui.pesos(capital)}:")
    ui.datos([
        (f"{resultado.titulos_iniciales:,}", "títulos que compras"),
        (ui.pesos(resultado.cambio_sobrante, 2), "te sobran"),
        (ui.pesos(resultado.ingreso_mensual_inicial), "ingreso al mes"),
        (ui.pesos(resultado.dividendo_trimestral_inicial), "dividendo cada trimestre"),
        (ui.pesos(resultado.dividendo_anual_inicial), "dividendo al año"),
    ])

with st.container(key="tarjeta_tiempo"):
    ui.titulo("crecer", "Tu portafolio en el tiempo")
    ui.leyenda([("Valor del portafolio", ui.TONO), ("Lo que pusiste", ui.TEXTO_2)])
    puntos = [s for s in resultado.snapshots if s.mes % 3 == 0 or s.mes == len(resultado.snapshots)]
    st.altair_chart(viz.crecimiento(pd.DataFrame({
        "Mes": [s.mes for s in puntos], "Valor del portafolio": [s.valor_portafolio for s in puntos],
        "Capital invertido": [s.capital_invertido for s in puntos]})), width="stretch")
    with st.expander("Ver año por año"):
        ui.tabla(["Año", "Títulos", "Valor del portafolio", "Lo que pusiste", "Dividendos acumulados", "Ingreso al mes"],
                 [[f"Año {s.mes // 12}", f"{s.titulos:,}", ui.pesos(s.valor_portafolio), ui.pesos(s.capital_invertido),
                   ui.pesos(s.dividendo_acumulado), ui.pesos(s.ingreso_mensual)] for s in anuales])

with st.container(key="tarjeta_comparar"):
    ui.titulo("monedas", "Compara las ocho FIBRAs")
    ui.nota("Lo que darían $50,000 en cada una, con precios y dividendos de referencia del segundo trimestre de 2026.")
    filas = []
    for f in CATALOGO_FIBRAS.values():
        titulos = int(50_000 / f.precio_referencia) if f.precio_referencia > 0 else 0
        filas.append([f.nombre, f.sector.value, ui.pesos(f.precio_referencia, 2), f"{f.yield_referencia * 100:.1f}%",
                      f.frecuencia.value, f"{titulos:,}", ui.pesos(titulos * f.dividendo_anual_referencia)])
    ui.tabla(["FIBRA", "Sector", "Precio", "Dividendo", "Pago", "Títulos", "Dividendo al año"], filas,
             list(CATALOGO_FIBRAS).index(estado.f_fibra))

ui.pie(f"{_fuente(datos)} La proyección supone precio y dividendo constantes, sin comisiones ni impuestos.")
