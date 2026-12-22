# Moneta · Perfil de riesgo y simulador de inversión

¿Cuánto riesgo puedes tomar y qué rendimiento podrías esperar? Moneta calcula tu perfil de inversionista y simula inversiones en FIBRAs y renta fija de México.

**[Abrir la app](https://4moneta-financial-advisor-3s22bzeqb85wkezmbr597t.streamlit.app/)**

## Qué hace

- **Perfil de riesgo:** 11 preguntas miden tu capacidad financiera y tu tolerancia. El perfil final es el más conservador de los dos.
- **Simulador de FIBRAs:** proyecta títulos, dividendos y metas para 8 FIBRAs.
- **Simulador de renta fija:** compara 8 instrumentos, como CETES a cuatro plazos, Bonddia y cuentas de ahorro.

## Fuentes

- **FIBRAs:** precio y dividendos de [Yahoo Finance](https://finance.yahoo.com). El dividendo anual es la suma de los pagos de los últimos 12 meses, y el rendimiento es esa suma entre el precio. Si Yahoo no responde, usa valores de referencia del segundo trimestre de 2026.
- **Renta fija:** tasas capturadas a mano en el segundo trimestre de 2026, con base en la subasta de Banxico de mayo de 2026 y los sitios de cada institución.
- **ISR:** retención de 0.90% anual sobre el capital, para 2026.

## Limitaciones

- Las tasas de renta fija no se actualizan solas. Revisa la vigente antes de decidir.
- El cuestionario es una versión propia, no un formato oficial de la CNBV.
- Las proyecciones suponen condiciones constantes; no son una promesa de rendimiento.
- Es un proyecto educativo; no es asesoría de inversión.

## Estructura

```
4_moneta-financial-advisor/
├── app.py            # portada y navegación
├── pages/            # cuestionario, FIBRAs y renta fija
├── src/              # cálculos, sin código de interfaz
├── ui/               # diseño y gráficas
├── tests/            # 30 pruebas de los cálculos
├── assets/           # estilos, animación e iconos
└── requirements.txt  # versiones fijas
```

## Instalación

```bash
git clone https://github.com/midaslab23/4_moneta-financial-advisor
cd 4_moneta-financial-advisor
python -m venv .venv
.venv\Scripts\activate        # Mac o Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
python -m pytest              # pruebas
```

## Autor

**Diego Eduardo Enríquez Hernández** · [LinkedIn](https://www.linkedin.com/in/diegoeduardoenriquezhernandez/)
