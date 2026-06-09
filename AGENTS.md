# Instrucciones para agentes

## Prioridad documental

- `README.md` es la entrada publica del proyecto.
- `GUIA_INSTALACION_USUARIOS.md` es la guia principal para usuarios no tecnicos; debe estar orientada a Windows primero.
- `DEVELOPERS.md` es la referencia tecnica para estructura, comandos y mantenimiento.
- Si una modificacion exige pasos fuera del codigo, documentalos en `INSTRUCCIONES_USO.md` o en la guia especifica correspondiente.

## Superficies del proyecto

- `src/extractor_plenos_leganes/`: extractor PDF, parser, generacion Excel, CLI e interfaz Flask.
- `tests/`: pruebas unitarias y de endpoint web.
- `README.md`, `GUIA_INSTALACION_USUARIOS.md`, `INSTRUCCIONES_USO.md`: documentacion de instalacion y uso.
- `Abrir Extractor Plenos.bat` y `Abrir Extractor Plenos.command`: lanzadores de Windows y macOS.

## Forma de trabajo

- Mantener Windows como flujo principal en la documentacion publica.
- No commitear `.venv`, salidas `outputs/`, caches, PDFs privados ni Excels generados.
- Mantener la CLI y la interfaz web compartiendo el mismo extractor; no duplicar reglas de parsing.
- No cambiar nombres de columnas del Excel sin actualizar tests y documentacion.

## Validacion

- Ejecutar `python -m pytest -q` dentro del entorno virtual.
- Para cambios web, verificar al menos que `extractor-plenos-web` sirve `http://127.0.0.1:5050` y que el endpoint genera un `.xlsx`.
- Para cambios de documentacion, comprobar que las rutas, comandos y URLs siguen siendo coherentes con el repo publico.
