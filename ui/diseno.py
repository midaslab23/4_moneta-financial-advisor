"""Piezas visuales de Moneta. Solo presentación: aquí no se calcula nada.

Todo texto se escapa antes de entrar al HTML, para que un dato nunca se
interprete como código.
"""
from __future__ import annotations

from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

RAIZ = Path(__file__).resolve().parents[1]
ICONOS = RAIZ / "assets" / "iconos"

TEXTO, TEXTO_2 = "#F6F3EC", "#B4BACB"
TONO, TONO_CLARO = "#FFE14A", "#FFF09A"
RENTA_FIJA, RENTA_VARIABLE, EFECTIVO = "#4DA8FF", TONO, "#8E97AF"

DELFOS = "https://1delfos-stock-analysis-a5haofq5kqftnclvrsuqww.streamlit.app/"


def pesos(valor: float, decimales: int = 0) -> str:
    return f"${valor:,.{decimales}f}"


def cargar_estilo() -> None:
    """Aplica assets/style.css y el logo. Llamar una vez, tras set_page_config."""
    st.html(RAIZ / "assets" / "style.css")
    st.logo(str(ICONOS / "logo_moneta.svg"), size="large")


def titulo(icono: str, texto: str) -> None:
    """Título de tarjeta con su pictograma neón (nombre del SVG sin extensión)."""
    # st.html elimina los <svg> en línea; como imagen incrustada sí se conservan.
    datos_ = b64encode((ICONOS / f"{icono}.svg").read_bytes()).decode("ascii")
    st.html(f'<div class="d-titulo"><img src="data:image/svg+xml;base64,{datos_}" alt="">'
            f'<span role="heading" aria-level="2">{escape(texto)}</span></div>')


def nota(texto: str, chica: bool = False) -> None:
    st.html(f'<div class="d-nota{" chica" if chica else ""}">{escape(texto)}</div>')


def aviso(texto: str, logro: bool = False) -> None:
    st.html(f'<div class="d-aviso{" logro" if logro else ""}" role="status">{escape(texto)}</div>')


def cifra(etiqueta: str, valor: str, debajo: str = "") -> None:
    """La cifra principal de la página, con brillo."""
    st.html(f'<div class="d-nota">{escape(etiqueta)}</div>'
            f'<div class="d-cifra" style="color: {TONO_CLARO}; text-shadow: 0 0 28px {TONO}73">{escape(valor)}</div>'
            + (f'<div class="d-nota">{escape(debajo)}</div>' if debajo else ""))


def datos(pares: list[tuple[str, str]]) -> None:
    """Cifras secundarias en fila: (valor, etiqueta)."""
    st.html('<div class="d-datos">' + "".join(
        f"<div><b>{escape(v)}</b><span>{escape(e)}</span></div>" for v, e in pares) + "</div>")


def leyenda(series: list[tuple[str, str]]) -> None:
    """(nombre, color) de cada serie."""
    st.html('<div class="d-leyenda">' + "".join(
        f'<span><i style="background: {c}"></i>{escape(n)}</span>' for n, c in series) + "</div>")


def pregunta(codigo: str, texto: str) -> None:
    st.html(f'<div class="d-nota"><span class="d-codigo">{escape(codigo)}</span> · {escape(texto)}</div>')


def escala(nombre: str, puntos: str, niveles: list[str], aqui: str) -> None:
    """Los niveles en fila, con el que le tocó a la persona encendido."""
    st.html(f'<div class="d-escala-t"><span>{escape(nombre)}</span><b>{escape(puntos)}</b></div><div class="d-escala">'
            + "".join(f'<div class="{"aqui" if n == aqui else ""}">{escape(n)}</div>' for n in niveles) + "</div>")


def reparto(partes: list[tuple[str, str, float, str]]) -> None:
    """(nombre, ejemplos, proporción, color) de cada parte del dinero."""
    st.html('<div class="d-barra">' + "".join(
        f'<i style="flex: {p:.4f}; background: {c}"></i>' for _, _, p, c in partes) + '</div><div class="d-reparto">' + "".join(
        f'<div><b style="color: {c}">{p * 100:.0f}%</b><span>{escape(n)}</span><small>{escape(e)}</small></div>'
        for n, e, p, c in partes) + "</div>")


def tabla(encabezados: list[str], filas: list[list[str]], elegida: int | None = None) -> None:
    """Primera columna a la izquierda y el resto a la derecha; `elegida` queda encendida."""
    cuerpo = "".join(
        f'<tr class="{"elegida" if i == elegida else ""}"><th scope="row">{escape(f[0])}</th>'
        + "".join(f"<td>{escape(v)}</td>" for v in f[1:]) + "</tr>" for i, f in enumerate(filas))
    st.html(f'<div class="d-tabla"><table><thead><tr>{"".join(f"<th>{escape(e)}</th>" for e in encabezados)}</tr></thead>'
            f"<tbody>{cuerpo}</tbody></table></div>")


def pie(fuente: str) -> None:
    """Fuente, crédito y aviso, al final de todas las páginas."""
    st.html(
        f'<div class="d-pie">{escape(fuente)} Es una simulación, no asesoría de inversión.<br>'
        f'¿Te interesan las acciones? Prueba portafolios en <a href="{DELFOS}" target="_blank" rel="noopener">Delfos</a>.<br>'
        'Elaborado por Diego Eduardo Enríquez Hernández · <a href="https://www.linkedin.com/in/diegoeduardoenriquezhernandez/" '
        'target="_blank" rel="noopener">LinkedIn</a> · Economics · ML/Data Science · Finance</div>')
