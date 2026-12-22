"""Pilas de monedas: oscuras las que pone la persona, encendidas las que ganó."""
from __future__ import annotations

import math
from pathlib import Path

import streamlit as st

from ui.diseno import pesos

_ASSETS = Path(__file__).resolve().parents[1] / "assets"
MAXIMO = 22  # monedas en la pila más alta


def valor_de_moneda(total: float) -> float:
    """El valor redondo más chico con el que la pila más alta cabe en pantalla."""
    crudo = max(total / MAXIMO, 1)
    magnitud = 10 ** math.floor(math.log10(crudo))
    return next(m * magnitud for m in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10) if m * magnitud >= crudo)


def mostrar(anios: list[tuple[int, float, float]], puso: str, gano: str, clave: str) -> None:
    """(año, lo que puso, lo que ganó). Más de 10 años se muestran salteados, siempre con el último."""
    salto = math.ceil(len(anios) / 10)
    vistos = [a for a in anios if (anios[-1][0] - a[0]) % salto == 0]
    moneda = valor_de_moneda(max(p + g for _, p, g in anios))
    pilas = []
    for anio, p, g in vistos:
        todas = round((p + g) / moneda)
        nuevas = min(round(g / moneda), todas)
        pilas.append({"t": anio, "p": todas - nuevas, "g": nuevas,
                      "detalle": f"Año {anio}. {puso}: {pesos(p)}. {gano}: {pesos(g)}."})
    _, p, g = anios[-1]
    componente = st.components.v2.component(
        "moneta_monedas", html='<div class="monedas"></div>',
        css=(_ASSETS / "monedas.css").read_text(encoding="utf-8"),
        js=(_ASSETS / "monedas.js").read_text(encoding="utf-8"))
    componente(data={"pilas": pilas, "puso": f"{puso}: {pesos(p)}", "gano": f"{gano}: {pesos(g)}",
                     "vale": f"Cada moneda vale {pesos(moneda, 0 if moneda >= 10 else 2)}."}, key=clave)
