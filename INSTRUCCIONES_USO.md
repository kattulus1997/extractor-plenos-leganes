# Instrucciones de uso

Repositorio publico:

```text
https://github.com/kattulus1997/extractor-plenos-leganes
```

La guia principal para usuarios no tecnicos es:

```text
GUIA_INSTALACION_USUARIOS.md
```

## Windows first

### 1. Instalar requisitos

Instala Python 3.9 o superior:

```text
https://www.python.org/downloads/
```

Durante la instalacion marca:

```text
Add python.exe to PATH
```

Instala Git:

```text
https://git-scm.com/download/win
```

### 2. Descargar desde GitHub

En PowerShell:

```powershell
cd "$HOME\Documents"
git clone https://github.com/kattulus1997/extractor-plenos-leganes.git
cd extractor-plenos-leganes
```

Si no quieres instalar Git, descarga el ZIP desde GitHub con `Code` > `Download ZIP`.

### 3. Ejecutar con doble clic

Haz doble clic en:

```text
Abrir Extractor Plenos.bat
```

### 4. Ejecutar manualmente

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

## Dependencias Python

El comando recomendado instala todo automaticamente:

```powershell
python -m pip install .
```

Instalacion manual una por una:

```powershell
python -m pip install Flask
python -m pip install pypdf
python -m pip install openpyxl
python -m pip install pytest
python -m pip install .
```

## Uso

1. Abre `http://127.0.0.1:5050`.
2. Carga uno o muchos PDFs.
3. Pulsa `Generar Excel`.
4. Pulsa `Descargar Excel`.
5. Revisa la hoja `Votaciones`, especialmente las filas con `requiere_revision = Si`.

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

O doble clic en:

```text
Abrir Extractor Plenos.command
```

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
