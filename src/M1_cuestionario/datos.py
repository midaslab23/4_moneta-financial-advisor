"""Catálogo de preguntas y afirmaciones del cuestionario de perfilamiento."""

from dataclasses import dataclass


@dataclass(frozen=True)
class OpcionA:
    texto: str
    puntos: int


@dataclass(frozen=True)
class PreguntaA:
    codigo: str
    dimension: str
    texto: str
    opciones: tuple[OpcionA, ...]


@dataclass(frozen=True)
class AfirmacionB:
    codigo: str
    texto: str
    inversa: bool = False


SECCION_A: tuple[PreguntaA, ...] = (
    PreguntaA(
        codigo="A1",
        dimension="Horizonte de inversión",
        texto="¿Cuántos años tienes actualmente?",
        opciones=(
            OpcionA("55 años o más", 1),
            OpcionA("45–54 años", 2),
            OpcionA("35–44 años", 3),
            OpcionA("25–34 años", 4),
            OpcionA("18–24 años", 5),
        ),
    ),
    PreguntaA(
        codigo="A2",
        dimension="Ingreso mensual",
        texto="¿Cuál es tu ingreso mensual neto aproximado (MXN)?",
        opciones=(
            OpcionA("Menos de $10,000", 1),
            OpcionA("$10,000–$25,000", 2),
            OpcionA("$25,001–$50,000", 3),
            OpcionA("$50,001–$100,000", 4),
            OpcionA("Más de $100,000", 5),
        ),
    ),
    PreguntaA(
        codigo="A3",
        dimension="Capacidad de ahorro",
        texto="¿Qué porcentaje de tu ingreso puedes destinar a inversión sin comprometer gastos fijos?",
        opciones=(
            OpcionA("Menos del 5%", 1),
            OpcionA("5–10%", 2),
            OpcionA("11–20%", 3),
            OpcionA("21–35%", 4),
            OpcionA("Más del 35%", 5),
        ),
    ),
    PreguntaA(
        codigo="A4",
        dimension="Carga de deuda",
        texto="¿Qué porcentaje de tu ingreso mensual va al pago de deudas (créditos, hipoteca, tarjetas)?",
        opciones=(
            OpcionA("Más del 50%", 1),
            OpcionA("36–50%", 2),
            OpcionA("21–35%", 3),
            OpcionA("10–20%", 4),
            OpcionA("Menos del 10% / Sin deuda", 5),
        ),
    ),
    PreguntaA(
        codigo="A5",
        dimension="Fondo de emergencia",
        texto="¿Cuántos meses de gastos tienes cubiertos en liquidez inmediata (ahorro, CETES 28d)?",
        opciones=(
            OpcionA("Sin fondo de emergencia", 1),
            OpcionA("Menos de 1 mes", 2),
            OpcionA("1–3 meses", 3),
            OpcionA("4–6 meses", 4),
            OpcionA("Más de 6 meses", 5),
        ),
    ),
)

SECCION_B: tuple[AfirmacionB, ...] = (
    AfirmacionB(
        codigo="B1",
        texto=(
            "Estoy dispuesto a asumir una pérdida temporal del 30% en mi inversión "
            "si el potencial de recuperación y ganancia a 5 años es significativamente mayor."
        ),
    ),
    AfirmacionB(
        codigo="B2",
        texto=(
            "Si mi portafolio cayera $50,000 MXN en un solo mes, mantendría "
            "todas mis posiciones sin vender ningún instrumento."
        ),
    ),
    AfirmacionB(
        codigo="B3",
        texto=(
            "Prefiero una inversión que puede rendir entre −15% y +45% anual "
            "sobre una que garantiza +7% anual sin variaciones."
        ),
    ),
    AfirmacionB(
        codigo="B4",
        texto=(
            "Tengo experiencia directa operando al menos tres tipos de instrumentos "
            "financieros (acciones, ETFs, bonos, fondos, FIBRAS, derivados u otros)."
        ),
    ),
    AfirmacionB(
        codigo="B5",
        texto=(
            "Ante una caída generalizada de mercado como la de 2020 (COVID) o 2008, "
            "mi primera reacción sería aprovechar los precios bajos para invertir más."
        ),
    ),
    AfirmacionB(
        codigo="B6",
        texto=(
            "Prefiero invertir en instrumentos con rendimiento menor pero estable, "
            "aunque eso signifique perder oportunidades de alto rendimiento."
        ),
        inversa=True,
    ),
)
