"""Barras para armar el plan, con salida a cifras exactas."""
from __future__ import annotations

import streamlit as st


# La barra cubre lo más común; escribiendo se llega a los límites completos.
# dato: (etiqueta, límite para escribir, límite de la barra, paso, ayuda)
CAMPOS = {
    "capital": ("Empiezas con", 50_000_000, 500_000, 5_000, None),
    "aportacion": ("Aportas cada mes", 1_000_000, 50_000, 500, None),
    "meta": ("Quisieras recibir cada mes", 500_000, 50_000, 1_000, "Tu meta de ingreso pasivo. En cero, sin meta."),
}


def _ajustar(prefijo: str, campos: tuple[str, ...]) -> None:
    """Al volver a las barras, lo que quede fuera de su rango se ajusta al extremo."""
    if not st.session_state[f"{prefijo}_exactas"]:
        for c in campos:
            clave = f"{prefijo}_{c}"
            st.session_state[clave] = min(st.session_state[clave], CAMPOS[c][2])


def capturar(prefijo: str, campos: tuple[str, ...]) -> list[float]:
    """Dibuja los campos y regresa sus valores en pesos, en el mismo orden."""
    for c in campos:
        etiqueta, limite, barra, paso, ayuda = CAMPOS[c]
        if st.session_state[f"{prefijo}_exactas"]:
            st.number_input(f"{etiqueta} (MXN)", 0, limite, step=paso, key=f"{prefijo}_{c}", help=ayuda)
        else:
            st.slider(etiqueta, 0, barra, step=paso, key=f"{prefijo}_{c}", help=ayuda, format="$%,d")
    st.slider("Durante", 1, 30, key=f"{prefijo}_horizonte", format="%d años")
    return [float(st.session_state[f"{prefijo}_{c}"]) for c in campos]


def exactas(prefijo: str, campos: tuple[str, ...]) -> None:
    st.toggle("Escribir cifras exactas", key=f"{prefijo}_exactas", on_change=_ajustar, args=(prefijo, campos),
              help="También permite montos más grandes que los de las barras.")


def anios(n: int) -> str:
    return "1 año" if n == 1 else f"{n} años"


def tiempo(meses: int) -> str:
    """64 -> 5 años y 4 meses."""
    a, m = divmod(meses, 12)
    partes = ([anios(a)] if a else []) + ([f"{m} {'mes' if m == 1 else 'meses'}"] if m else [])
    return " y ".join(partes)


