# Extractor de votaciones de plenos de Leganes

Herramienta visual y CLI para convertir actas PDF de sesiones plenarias de Leganes en un Excel revisable.

El extractor identifica bloques de votacion, asigna el sentido de voto de PP, ULEG, PSOE, Mas Madrid, Podemos y Vox, sugiere un area tematica y deja el texto de evidencia para revisar cada fila.

## Instalacion recomendada en Windows

Guia completa para personas no tecnicas:

[GUIA_INSTALACION_USUARIOS.md](GUIA_INSTALACION_USUARIOS.md)

Resumen:

```powershell
cd "$HOME\Documents"
git clone https://github.com/kattulus1997/extractor-plenos-leganes.git
cd extractor-plenos-leganes
```

Luego haz doble clic en:

```text
Abrir Extractor Plenos.bat
```

El lanzador crea el entorno local, instala dependencias y abre `http://127.0.0.1:5050`.

## Instalacion manual en Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install .
extractor-plenos-web
```

Abre:

```text
http://127.0.0.1:5050
```

## Dependencias

El proyecto instala automaticamente:

- `Flask`: interfaz visual local.
- `pypdf`: lectura de PDFs.
- `openpyxl`: generacion del Excel.
- `pytest`: comprobaciones, solo en modo desarrollo.

Instalacion manual una por una:

```powershell
python -m pip install Flask
python -m pip install pypdf
python -m pip install openpyxl
python -m pip install pytest
python -m pip install .
```

## Uso visual

1. Abre `http://127.0.0.1:5050`.
2. Arrastra o selecciona todos los PDFs que quieras.
3. Pulsa `Generar Excel`.
4. Pulsa `Descargar Excel`.

La interfaz no fija un limite de numero de PDFs; el limite practico sera la memoria y el tiempo de proceso del equipo.

## Uso por terminal

```bash
extractor-plenos /ruta/al/pleno.pdf -o outputs/pleno.xlsx
```

Tambien admite varios PDFs en una sola salida:

```bash
extractor-plenos pleno_abril.pdf pleno_mayo.pdf -o outputs/votaciones.xlsx
```

## macOS

```bash
git clone https://github.com/kattulus1997/extractor-plenos-leganes.git
cd extractor-plenos-leganes
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install .
extractor-plenos-web
```

Tambien puedes usar doble clic en `Abrir Extractor Plenos.command`.

## Linux

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip
git clone https://github.com/kattulus1997/extractor-plenos-leganes.git
cd extractor-plenos-leganes
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install .
extractor-plenos-web
```

## Estructura del Excel

- `Votaciones`: tabla principal editable, con filtros y dropdowns en las columnas de partido.
- `Resumen`: recuento automatico por partido y sentido de voto.
- `Evidencia`: bloque textual que justifica cada extraccion.
- `Listas`: hoja oculta con valores permitidos para dropdowns.

Valores posibles por partido:

- `A favor`
- `En contra`
- `Abstencion`
- `Dividido`
- `No consta`
- `Ausente`

La columna `partidos_en_contra` se recalcula con formula de Excel al cambiar cualquier dropdown de partido.

## Comprobaciones

```bash
python -m pip install ".[dev]"
python -m pytest -q
```

## Limitaciones conocidas

La extraccion es por reglas sobre texto PDF. Funciona bien con actas que mantienen la estructura del PDF de ejemplo, pero conviene revisar filas marcadas como `requiere_revision = Si`, especialmente cuando:

- un grupo vota dividido;
- falta una continuacion de pagina en el texto extraido;
- una votacion aparece sin formula completa de resultado;
- el PDF cambia nombres de grupos o redaccion de las votaciones;
- el PDF es un escaneo sin texto seleccionable. Esta version no hace OCR.
