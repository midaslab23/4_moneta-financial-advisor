"""Persistencia del historial de perfiles en data/perfiles.json."""

import json
from datetime import datetime
from pathlib import Path

from .logica import ResultadoPerfil
from .recomendaciones import Allocation


_DATA_DIR = Path(__file__).parent.parent.parent / "data"
_PERFILES_FILE = _DATA_DIR / "perfiles.json"


def guardar_perfil(nombre: str, resultado: ResultadoPerfil, allocation: Allocation) -> None:
    _DATA_DIR.mkdir(exist_ok=True)

    registro = {
        "nombre": nombre,
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "score_capacidad": resultado.score_capacidad,
        "perfil_capacidad": resultado.perfil_capacidad,
        "score_tolerancia": resultado.score_tolerancia,
        "perfil_tolerancia": resultado.perfil_tolerancia,
        "perfil_final": resultado.perfil_final,
        "allocation": {
            "renta_fija": allocation.renta_fija,
            "renta_variable": allocation.renta_variable,
            "efectivo": allocation.efectivo,
        },
    }

    historial: list[dict] = []
    if _PERFILES_FILE.exists():
        historial = json.loads(_PERFILES_FILE.read_text(encoding="utf-8"))

    historial.append(registro)
    _PERFILES_FILE.write_text(
        json.dumps(historial, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def leer_perfiles() -> list[dict]:
    if not _PERFILES_FILE.exists():
        return []
    return json.loads(_PERFILES_FILE.read_text(encoding="utf-8"))
