# Guia tecnica para desarrolladores y agentes

## Arquitectura

Aplicacion Python local para extraer votaciones desde PDFs de actas plenarias y generar un Excel revisable.

- `pdf_text.py`: extrae texto de PDFs con `pypdf`.
- `parser.py`: detecta puntos del orden del dia, bloques de votacion y sentido de voto por partido.
- `classifier.py`: sugiere area tematica y proponente mediante reglas.
- `excel.py`: crea el `.xlsx` con `openpyxl`, tablas, formulas y validaciones.
- `cli.py`: comando `extractor-plenos`.
- `web.py`: interfaz local Flask y endpoints de carga/descarga.

## Estructura

- `src/extractor_plenos_leganes/`: paquete Python.
- `tests/`: pruebas de parser, Excel e interfaz web.
- `outputs/`: artefactos generados localmente, ignorados por git.
- `Abrir Extractor Plenos.bat`: lanzador Windows first para usuarios no tecnicos.
- `Abrir Extractor Plenos.command`: lanzador macOS.

## Dependencias

Declaradas en `pyproject.toml`:

- `Flask`: servidor web local.
- `pypdf`: lectura de PDF.
- `openpyxl`: escritura de Excel.
- `pytest`: pruebas en el extra `dev`.

## Desarrollo local

Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Ejecucion

Interfaz:

```bash
extractor-plenos-web
```

CLI:

```bash
extractor-plenos acta.pdf -o outputs/votaciones.xlsx
```

## Comprobaciones

```bash
python -m pytest -q
```

Smoke web:

```bash
extractor-plenos-web --host 127.0.0.1 --port 5050
```

Abrir `http://127.0.0.1:5050`.

## Artefactos

- No commitear `outputs/`.
- No commitear PDFs de entrada ni Excels generados.
- Los lanzadores deben mantenerse sin rutas absolutas.

## Troubleshooting

- Si PowerShell bloquea `.venv\Scripts\Activate.ps1`, usar `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- Si el puerto `5050` esta ocupado, arrancar con `extractor-plenos-web --port 5051`.
- Si no se detectan votaciones en un PDF, comprobar si contiene texto seleccionable. Esta version no hace OCR.
