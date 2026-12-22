"""Gráfica del portafolio en el tiempo, en Altair (ya viene con Streamlit)."""
from __future__ import annotations

import altair as alt
import pandas as pd

from ui.diseno import TEXTO_2, TONO

LINEA = "#30374B"


def crecimiento(tabla: pd.DataFrame):
    """`tabla`: Mes, Valor del portafolio, Capital invertido."""
    anios = int(tabla.Mes.max()) // 12
    cada = max(1, -(-anios // 6))
    x = alt.X("Mes:Q", title="Años", scale=alt.Scale(domain=[0, int(tabla.Mes.max())], nice=False),
              axis=alt.Axis(values=[a * 12 for a in range(0, anios + 1, cada)], labelExpr="datum.value / 12", grid=False))
    # Dos decimales como máximo y la palabra «mil» o «M», en lugar de k.
    eje = alt.Axis(orient="right", tickCount=5, labelExpr=(
        "datum.value >= 1e6 ? '$' + format(datum.value / 1e6, '.3~r') + ' M' : "
        "datum.value >= 1e3 ? '$' + format(datum.value / 1e3, ',.0f') + ' mil' : '$' + format(datum.value, ',.0f')"))
    y = lambda c: alt.Y(f"{c}:Q", title=None, axis=eje)
    pista = [alt.Tooltip("Mes:Q"), alt.Tooltip("Valor del portafolio:Q", format="$,.0f"),
             alt.Tooltip("Capital invertido:Q", format="$,.0f")]
    base = alt.Chart(tabla).encode(x=x)
    valor = base.encode(y=y("Valor del portafolio"))
    return (
        alt.layer(
            base.mark_area(color=TONO, opacity=0.13).encode(y=y("Valor del portafolio"), y2="Capital invertido:Q"),
            base.mark_line(color=TEXTO_2, strokeWidth=2.5).encode(y=y("Capital invertido"), tooltip=pista),
            *[valor.mark_line(color=TONO, strokeWidth=w, opacity=o, tooltip=None) for w, o in ((18, .07), (11, .13), (6, .25))],
            valor.mark_line(color=TONO, strokeWidth=3.5, point=alt.OverlayMarkDef(size=120, opacity=0)).encode(tooltip=pista),
        ).properties(height=340)
        .configure(background="transparent", padding={"left": 0, "right": 4, "top": 6, "bottom": 4})
        .configure_view(stroke=None)
        .configure_axis(gridColor=LINEA, gridOpacity=0.7, domain=False, ticks=False, labelColor=TEXTO_2,
                        titleColor=TEXTO_2, labelFontSize=13, titleFontSize=13, titleFontWeight=400, labelPadding=8)
        .configure_axisY(minExtent=66)
    )
