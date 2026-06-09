from __future__ import annotations

import argparse
import tempfile
import uuid
from pathlib import Path

from flask import Flask, jsonify, request, send_file
from werkzeug.utils import secure_filename

from .excel import write_workbook
from .parser import parse_votes_from_pages
from .pdf_text import extract_pdf_pages


DEFAULT_OUTPUT_DIR = Path("outputs/web")


INDEX_HTML = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Extractor de plenos</title>
  <style>
    :root {
      --paper: #f7f5f0;
      --ink: #191919;
      --muted: #64615b;
      --line: #d7d0c3;
      --panel: #fffdf8;
      --teal: #0f766e;
      --teal-dark: #0b4f4a;
      --wine: #8f1d2c;
      --amber: #d68b1f;
      --ok: #0b7a47;
      --danger: #aa1e2f;
      --shadow: 0 18px 50px rgba(25, 25, 25, .11);
    }

    * { box-sizing: border-box; }
    [hidden] { display: none !important; }

    body {
      margin: 0;
      color: var(--ink);
      background:
        linear-gradient(90deg, rgba(15,118,110,.08) 1px, transparent 1px),
        linear-gradient(0deg, rgba(143,29,44,.06) 1px, transparent 1px),
        var(--paper);
      background-size: 34px 34px;
      font-family: "Avenir Next", "Helvetica Neue", sans-serif;
    }

    button, input { font: inherit; }

    .shell {
      min-height: 100vh;
      display: grid;
      grid-template-rows: auto 1fr;
    }

    header {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 24px;
      padding: 26px clamp(18px, 4vw, 48px) 18px;
      border-bottom: 1px solid var(--line);
      background: rgba(247, 245, 240, .82);
      backdrop-filter: blur(14px);
    }

    h1 {
      margin: 0;
      font-family: "Iowan Old Style", Georgia, serif;
      font-size: clamp(28px, 4vw, 48px);
      font-weight: 700;
      letter-spacing: 0;
    }

    .status-line {
      display: flex;
      align-items: center;
      gap: 10px;
      color: var(--muted);
      min-height: 26px;
      text-align: right;
    }

    .dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--amber);
      box-shadow: 0 0 0 4px rgba(214,139,31,.16);
      flex: 0 0 auto;
    }

    main {
      display: grid;
      grid-template-columns: minmax(280px, 440px) minmax(0, 1fr);
      gap: clamp(18px, 3vw, 34px);
      padding: clamp(18px, 4vw, 48px);
    }

    .upload-panel,
    .work-panel {
      background: rgba(255, 253, 248, .95);
      border: 1px solid var(--line);
      box-shadow: var(--shadow);
    }

    .upload-panel {
      align-self: start;
      padding: 18px;
    }

    .dropzone {
      position: relative;
      display: grid;
      place-items: center;
      min-height: 270px;
      border: 2px dashed color-mix(in srgb, var(--teal) 72%, var(--line));
      background:
        radial-gradient(circle at top left, rgba(15,118,110,.16), transparent 34%),
        radial-gradient(circle at bottom right, rgba(143,29,44,.12), transparent 30%),
        #fbfaf6;
      padding: 24px;
      text-align: center;
      transition: border-color .16s ease, transform .16s ease, background .16s ease;
    }

    .dropzone.is-dragging {
      border-color: var(--wine);
      transform: translateY(-2px);
      background: #fff8ec;
    }

    .dropzone input {
      position: absolute;
      inset: 0;
      opacity: 0;
      cursor: pointer;
    }

    .drop-content {
      display: grid;
      gap: 12px;
      justify-items: center;
      pointer-events: none;
    }

    .upload-mark {
      width: 58px;
      height: 58px;
      border: 2px solid var(--ink);
      display: grid;
      place-items: center;
      color: var(--teal-dark);
      background: var(--panel);
      box-shadow: 6px 6px 0 rgba(143,29,44,.18);
    }

    .upload-mark svg {
      width: 30px;
      height: 30px;
      stroke: currentColor;
      stroke-width: 2;
      fill: none;
    }

    .drop-title {
      font-family: "Iowan Old Style", Georgia, serif;
      font-size: 26px;
      line-height: 1.08;
    }

    .drop-meta {
      color: var(--muted);
      max-width: 270px;
      line-height: 1.4;
    }

    .actions {
      display: grid;
      grid-template-columns: 1fr;
      gap: 10px;
      margin-top: 16px;
    }

    .primary,
    .secondary,
    .download {
      min-height: 46px;
      border: 1px solid transparent;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
      text-decoration: none;
      cursor: pointer;
    }

    .primary {
      background: var(--teal);
      color: white;
      box-shadow: 5px 5px 0 rgba(15,118,110,.18);
    }

    .primary:disabled {
      opacity: .45;
      cursor: not-allowed;
      box-shadow: none;
    }

    .secondary {
      background: transparent;
      color: var(--ink);
      border-color: var(--line);
    }

    .download {
      background: var(--wine);
      color: white;
      padding: 0 18px;
      box-shadow: 5px 5px 0 rgba(143,29,44,.18);
    }

    .work-panel {
      min-width: 0;
      display: grid;
      grid-template-rows: auto minmax(220px, 1fr) auto;
    }

    .panel-head,
    .panel-foot {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 16px 18px;
      border-bottom: 1px solid var(--line);
    }

    .panel-foot {
      border-top: 1px solid var(--line);
      border-bottom: 0;
      min-height: 76px;
    }

    .metric {
      display: flex;
      align-items: baseline;
      gap: 8px;
      color: var(--muted);
    }

    .metric strong {
      color: var(--ink);
      font-size: 24px;
    }

    .table-wrap {
      overflow: auto;
      background: #fffdf8;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      min-width: 640px;
    }

    th,
    td {
      text-align: left;
      padding: 13px 14px;
      border-bottom: 1px solid #eee6d8;
      vertical-align: middle;
    }

    th {
      position: sticky;
      top: 0;
      z-index: 1;
      background: #efe8dc;
      color: #3b352b;
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: .08em;
    }

    td {
      color: #26231f;
      max-width: 360px;
      overflow-wrap: anywhere;
    }

    .file-size,
    .empty {
      color: var(--muted);
    }

    .empty {
      min-height: 220px;
      display: grid;
      place-items: center;
      padding: 28px;
      text-align: center;
    }

    .pill {
      display: inline-flex;
      align-items: center;
      min-height: 26px;
      padding: 0 10px;
      border: 1px solid var(--line);
      background: #faf5e8;
      color: #564c3f;
      white-space: nowrap;
    }

    .spinner {
      width: 18px;
      height: 18px;
      border: 2px solid rgba(255,255,255,.45);
      border-top-color: white;
      border-radius: 50%;
      animation: spin .8s linear infinite;
    }

    .message {
      color: var(--muted);
      line-height: 1.35;
    }

    .message.error { color: var(--danger); }
    .message.ok { color: var(--ok); }

    @keyframes spin { to { transform: rotate(360deg); } }

    @media (max-width: 860px) {
      header {
        display: grid;
        align-items: start;
      }

      .status-line {
        text-align: left;
      }

      main {
        grid-template-columns: 1fr;
      }

      .dropzone {
        min-height: 230px;
      }

      .panel-head,
      .panel-foot {
        display: grid;
        align-items: start;
      }

      .download {
        width: 100%;
      }
    }
  </style>
</head>
<body>
  <div class="shell">
    <header>
      <h1>Extractor de plenos</h1>
      <div class="status-line"><span class="dot"></span><span id="statusText">Listo</span></div>
    </header>

    <main>
      <section class="upload-panel" aria-label="Carga de PDFs">
        <form id="uploadForm">
          <label id="dropzone" class="dropzone" for="pdfInput">
            <input id="pdfInput" type="file" name="pdfs" accept="application/pdf,.pdf" multiple>
            <span class="drop-content">
              <span class="upload-mark" aria-hidden="true">
                <svg viewBox="0 0 24 24">
                  <path d="M12 16V4"></path>
                  <path d="M7 9l5-5 5 5"></path>
                  <path d="M5 16v3h14v-3"></path>
                </svg>
              </span>
              <span class="drop-title">Arrastra PDFs</span>
              <span class="drop-meta">Selecciona todas las actas que quieras procesar en una sola tanda.</span>
            </span>
          </label>

          <div class="actions">
            <button id="processButton" class="primary" type="submit" disabled>Generar Excel</button>
            <button id="clearButton" class="secondary" type="button">Vaciar lista</button>
          </div>
        </form>
      </section>

      <section class="work-panel" aria-label="PDFs seleccionados">
        <div class="panel-head">
          <div class="metric"><strong id="fileCount">0</strong><span>PDFs</span></div>
          <div class="metric"><strong id="voteCount">0</strong><span>votaciones</span></div>
        </div>
        <div id="fileArea" class="table-wrap">
          <div class="empty">Sin PDFs seleccionados</div>
        </div>
        <div class="panel-foot">
          <div id="message" class="message">El Excel conservara evidencia y dropdowns por partido.</div>
          <a id="downloadLink" class="download" href="#" hidden>Descargar Excel</a>
        </div>
      </section>
    </main>
  </div>

  <script>
    const input = document.getElementById('pdfInput');
    const dropzone = document.getElementById('dropzone');
    const form = document.getElementById('uploadForm');
    const fileArea = document.getElementById('fileArea');
    const fileCount = document.getElementById('fileCount');
    const voteCount = document.getElementById('voteCount');
    const processButton = document.getElementById('processButton');
    const clearButton = document.getElementById('clearButton');
    const downloadLink = document.getElementById('downloadLink');
    const message = document.getElementById('message');
    const statusText = document.getElementById('statusText');

    let selectedFiles = [];

    function formatSize(bytes) {
      if (bytes < 1024) return `${bytes} B`;
      if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
      return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
    }

    function setMessage(text, kind = '') {
      message.textContent = text;
      message.className = `message ${kind}`.trim();
    }

    function setBusy(isBusy) {
      processButton.disabled = isBusy || selectedFiles.length === 0;
      clearButton.disabled = isBusy;
      input.disabled = isBusy;
      if (isBusy) {
        processButton.innerHTML = '<span class="spinner" aria-hidden="true"></span>Procesando';
        statusText.textContent = 'Procesando';
      } else {
        processButton.textContent = 'Generar Excel';
        statusText.textContent = selectedFiles.length ? 'PDFs cargados' : 'Listo';
      }
    }

    function renderFiles() {
      fileCount.textContent = String(selectedFiles.length);
      processButton.disabled = selectedFiles.length === 0;
      downloadLink.hidden = true;
      voteCount.textContent = '0';

      if (!selectedFiles.length) {
        fileArea.innerHTML = '<div class="empty">Sin PDFs seleccionados</div>';
        statusText.textContent = 'Listo';
        return;
      }

      const rows = selectedFiles.map((file, index) => `
        <tr>
          <td>${index + 1}</td>
          <td>${file.name}</td>
          <td class="file-size">${formatSize(file.size)}</td>
          <td><span class="pill">Pendiente</span></td>
        </tr>
      `).join('');

      fileArea.innerHTML = `
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Archivo</th>
              <th>Tamano</th>
              <th>Estado</th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      `;
      statusText.textContent = 'PDFs cargados';
    }

    function mergeFiles(files) {
      const next = Array.from(files).filter(file => file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf'));
      selectedFiles = selectedFiles.concat(next);
      renderFiles();
      if (next.length) setMessage(`${next.length} PDF(s) anadido(s).`);
    }

    input.addEventListener('change', event => mergeFiles(event.target.files));

    ['dragenter', 'dragover'].forEach(type => {
      dropzone.addEventListener(type, event => {
        event.preventDefault();
        dropzone.classList.add('is-dragging');
      });
    });

    ['dragleave', 'drop'].forEach(type => {
      dropzone.addEventListener(type, event => {
        event.preventDefault();
        dropzone.classList.remove('is-dragging');
      });
    });

    dropzone.addEventListener('drop', event => mergeFiles(event.dataTransfer.files));

    clearButton.addEventListener('click', () => {
      selectedFiles = [];
      input.value = '';
      renderFiles();
      setMessage('Lista vacia.');
    });

    form.addEventListener('submit', async event => {
      event.preventDefault();
      if (!selectedFiles.length) return;

      const data = new FormData();
      selectedFiles.forEach(file => data.append('pdfs', file, file.name));
      setBusy(true);
      downloadLink.hidden = true;
      setMessage('Extrayendo votaciones y preparando Excel.');

      try {
        const response = await fetch('/api/extract', { method: 'POST', body: data });
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.error || 'No se pudo generar el Excel.');

        voteCount.textContent = String(payload.recordCount);
        downloadLink.href = payload.downloadUrl;
        downloadLink.download = payload.fileName;
        downloadLink.hidden = false;
        setMessage(`Excel generado con ${payload.recordCount} votaciones.`, 'ok');
        statusText.textContent = 'Excel listo';
      } catch (error) {
        setMessage(error.message, 'error');
        statusText.textContent = 'Error';
      } finally {
        setBusy(false);
      }
    });

    renderFiles();
  </script>
</body>
</html>
"""


def create_app(output_dir: str | Path = DEFAULT_OUTPUT_DIR) -> Flask:
    app = Flask(__name__)
    output_root = Path(output_dir).resolve()
    output_root.mkdir(parents=True, exist_ok=True)

    @app.get("/")
    def index() -> str:
        return INDEX_HTML

    @app.post("/api/extract")
    def extract():
        files = request.files.getlist("pdfs")
        if not files:
            return jsonify({"error": "Selecciona al menos un PDF."}), 400

        job_id = uuid.uuid4().hex
        job_dir = output_root / job_id
        uploads_dir = job_dir / "uploads"
        uploads_dir.mkdir(parents=True, exist_ok=True)

        records = []
        processed_files: list[str] = []
        with tempfile.TemporaryDirectory(dir=uploads_dir) as tmp:
            tmp_dir = Path(tmp)
            for index, file_storage in enumerate(files, start=1):
                original_name = file_storage.filename or f"pleno_{index}.pdf"
                if not original_name.lower().endswith(".pdf"):
                    continue
                safe_name = secure_filename(original_name) or f"pleno_{index}.pdf"
                pdf_path = tmp_dir / f"{index:04d}_{safe_name}"
                file_storage.save(pdf_path)
                pages = extract_pdf_pages(pdf_path)
                records.extend(parse_votes_from_pages(pages, source_file=original_name))
                processed_files.append(original_name)

        if not processed_files:
            return jsonify({"error": "No se recibio ningun archivo PDF valido."}), 400
        if not records:
            return jsonify({"error": "No se detectaron votaciones en los PDFs indicados."}), 422

        output_path = job_dir / "votaciones_plenos.xlsx"
        write_workbook(records, output_path)
        return jsonify(
            {
                "recordCount": len(records),
                "fileCount": len(processed_files),
                "files": processed_files,
                "fileName": output_path.name,
                "downloadUrl": f"/download/{job_id}/{output_path.name}",
            }
        )

    @app.get("/download/<job_id>/<filename>")
    def download(job_id: str, filename: str):
        safe_job_id = secure_filename(job_id)
        safe_filename = secure_filename(filename)
        output_path = output_root / safe_job_id / safe_filename
        if not output_path.exists():
            return jsonify({"error": "Archivo no encontrado."}), 404
        return send_file(output_path, as_attachment=True, download_name=safe_filename)

    return app


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="extractor-plenos-web",
        description="Arranca la interfaz visual local del extractor de plenos.",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Host local de escucha.")
    parser.add_argument("--port", default=5050, type=int, help="Puerto local de escucha.")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR), help="Directorio para Excels generados.")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    app = create_app(args.output_dir)
    app.run(host=args.host, port=args.port, debug=False)


if __name__ == "__main__":
    main()
