# Guia de instalacion y uso para personas no tecnicas

Esta guia esta pensada para una persona que usa Windows y no esta familiarizada con programacion.

Repositorio publico del proyecto:

```text
https://github.com/kattulus1997/extractor-plenos-leganes
```

El programa funciona en local: los PDFs se procesan en tu ordenador y se genera un Excel descargable desde una pagina web local.

## Resumen rapido para Windows

1. Instala Python.
2. Instala Git o descarga el ZIP desde GitHub.
3. Descarga el proyecto desde `https://github.com/kattulus1997/extractor-plenos-leganes`.
4. Haz doble clic en `Abrir Extractor Plenos.bat`.
5. Carga los PDFs en la pagina que se abre.
6. Pulsa `Generar Excel`.
7. Pulsa `Descargar Excel`.

## Requisitos

- Windows 10 o Windows 11.
- Conexion a internet para instalar dependencias la primera vez.
- Python 3.9 o superior.
- Git para descargar el repo con `git clone`, o navegador para descargar el ZIP desde GitHub.
- Navegador web moderno: Edge, Chrome, Firefox o similar.
- Excel, LibreOffice Calc, Google Sheets o Numbers para abrir el `.xlsx`.
- PDFs de actas de pleno.

## Instalar Python en Windows

1. Abre esta pagina:

```text
https://www.python.org/downloads/
```

2. Descarga la version recomendada de Python.

3. Abre el instalador.

4. Muy importante: marca esta casilla antes de instalar:

```text
Add python.exe to PATH
```

5. Pulsa `Install Now`.

6. Abre PowerShell y comprueba:

```powershell
python --version
```

Tambien puedes probar:

```powershell
py -3 --version
```

Debe aparecer una version `3.9` o superior.

## Instalar Git en Windows

Git sirve para descargar el repositorio y actualizarlo facilmente.

1. Abre esta pagina:

```text
https://git-scm.com/download/win
```

2. Descarga Git for Windows.

3. Instala con las opciones recomendadas.

4. Abre PowerShell y comprueba:

```powershell
git --version
```

Si aparece una version de Git, esta instalado.

## Descargar el programa desde GitHub

### Opcion A: con Git, recomendada

1. Abre PowerShell.

2. Entra en Documentos:

```powershell
cd "$HOME\Documents"
```

3. Descarga el repo:

```powershell
git clone https://github.com/kattulus1997/extractor-plenos-leganes.git
```

4. Entra en la carpeta:

```powershell
cd extractor-plenos-leganes
```

### Opcion B: sin Git, descargando ZIP

1. Abre:

```text
https://github.com/kattulus1997/extractor-plenos-leganes
```

2. Pulsa `Code`.

3. Pulsa `Download ZIP`.

4. Descomprime el ZIP.

5. Entra en la carpeta descomprimida.

## Arrancar el programa en Windows con doble clic

Dentro de la carpeta del proyecto, haz doble clic en:

```text
Abrir Extractor Plenos.bat
```

La primera vez el lanzador:

1. crea una carpeta `.venv`;
2. instala las dependencias Python;
3. abre el navegador en `http://127.0.0.1:5050`;
4. arranca el servidor local.

Deja abierta la ventana negra de PowerShell o CMD mientras uses el programa.
Para cerrar el programa, cierra esa ventana.

## Arrancar el programa en Windows manualmente

Si prefieres hacerlo paso a paso, abre PowerShell dentro de la carpeta del repo y ejecuta:

```powershell
python -m venv .venv
```

Activa el entorno:

```powershell
.\.venv\Scripts\Activate.ps1
```

Si PowerShell lo bloquea, ejecuta una vez:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Luego activa de nuevo:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instala el programa con sus dependencias:

```powershell
python -m pip install --upgrade pip
python -m pip install .
```

Arranca la interfaz:

```powershell
extractor-plenos-web
```

Abre el navegador en:

```text
http://127.0.0.1:5050
```

## Instalar cada dependencia por separado

Normalmente no hace falta hacer esto, porque `python -m pip install .` instala todo automaticamente desde `pyproject.toml`.

Si quieres instalar las dependencias una a una en Windows, activa primero el entorno:

```powershell
.\.venv\Scripts\Activate.ps1
```

Actualiza `pip`:

```powershell
python -m pip install --upgrade pip
```

Instala Flask:

```powershell
python -m pip install Flask
```

Instala pypdf:

```powershell
python -m pip install pypdf
```

Instala openpyxl:

```powershell
python -m pip install openpyxl
```

Instala pytest, solo si quieres ejecutar las comprobaciones:

```powershell
python -m pip install pytest
```

Despues instala los comandos del proyecto:

```powershell
python -m pip install .
```

## Comprobar que funciona

Con el entorno activado:

```powershell
python -m pip install ".[dev]"
python -m pytest -q
```

El resultado esperado es parecido a:

```text
8 passed
```

## Usar el programa

1. Abre `http://127.0.0.1:5050`.
2. Arrastra PDFs a la zona de carga o pulsa la zona para seleccionarlos.
3. Puedes seleccionar muchos PDFs a la vez. El programa no fija un limite artificial; el limite real depende de la memoria del ordenador y del tamano de los PDFs.
4. Pulsa `Generar Excel`.
5. Espera a que termine.
6. Pulsa `Descargar Excel`.
7. Abre el `.xlsx` con Excel o equivalente.

## Que contiene el Excel

- `Votaciones`: tabla principal con una fila por votacion.
- `Resumen`: recuentos automaticos por partido.
- `Evidencia`: texto extraido del PDF que justifica cada fila.
- `Listas`: valores usados para los desplegables.

Valores posibles por partido:

- `A favor`
- `En contra`
- `Abstencion`
- `Dividido`
- `No consta`
- `Ausente`

La columna `partidos_en_contra` se recalcula al abrir o guardar el Excel.

## Actualizar desde GitHub

Si descargaste con Git:

```powershell
cd "$HOME\Documents\extractor-plenos-leganes"
git pull
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install .
```

Si descargaste ZIP:

1. Vuelve a descargar el ZIP desde GitHub.
2. Descomprimelo.
3. Copia tus PDFs o Excels fuera de la carpeta antigua si los guardaste dentro.
4. Usa la carpeta nueva.

## macOS

Descarga el repo:

```bash
git clone https://github.com/kattulus1997/extractor-plenos-leganes.git
cd extractor-plenos-leganes
```

O descarga el ZIP desde GitHub.

Opcion facil: doble clic en:

```text
Abrir Extractor Plenos.command
```

Opcion manual:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install .
extractor-plenos-web
```

Abre:

```text
http://127.0.0.1:5050
```

## Linux

En Ubuntu o Debian:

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

Abre:

```text
http://127.0.0.1:5050
```

## Errores frecuentes

### `python` no se reconoce

Python no esta instalado o no esta en el PATH.

Solucion:

- Reinstala Python desde `https://www.python.org/downloads/`.
- Marca `Add python.exe to PATH`.
- Cierra y vuelve a abrir PowerShell.

### `git` no se reconoce

Git no esta instalado.

Solucion:

- Instala Git desde `https://git-scm.com/download/win`.
- Cierra y vuelve a abrir PowerShell.

### PowerShell no deja activar `.venv`

Ejecuta:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Y vuelve a activar:

```powershell
.\.venv\Scripts\Activate.ps1
```

### No se abre `http://127.0.0.1:5050`

Comprueba que `extractor-plenos-web` sigue abierto.

Si el puerto esta ocupado:

```powershell
extractor-plenos-web --port 5051
```

Abre:

```text
http://127.0.0.1:5051
```

### No detecta votaciones

Puede pasar si:

- el PDF tiene una estructura distinta;
- el PDF esta escaneado como imagen y no contiene texto seleccionable;
- el acta usa otros nombres de grupos o otra redaccion.

Esta version no hace OCR. Si el PDF es una imagen escaneada, primero hay que pasarlo por OCR.

## Desinstalar

1. Cierra la ventana del programa.
2. Borra la carpeta `extractor-plenos-leganes`.

El programa no instala servicios permanentes ni modifica bases de datos.
