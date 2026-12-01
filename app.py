"""CendanaMed Telehealth & Triage API server berbasis Python 3.13 stdlib."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8000"))

HTML = """<!doctype html>
<html lang="id">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>CendanaMed Telehealth — Clinical Triage API</title>
    <style>
      * { box-sizing: border-box; }
      body {
        margin: 0; min-height: 100vh; font-family: system-ui, sans-serif;
        background: #071216; color: #ecfeff;
        background-image: linear-gradient(to right, rgba(45,212,191,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(45,212,191,0.06) 1px, transparent 1px);
        background-size: 46px 46px;
      }
      .wrap { max-width: 1040px; margin: 0 auto; padding: 0 1.5rem 4rem; }
      header { border-bottom: 1px solid rgba(45,212,191,0.2); background: rgba(7,18,22,0.9); }
      .nav { max-width: 1040px; margin: 0 auto; padding: 0 1.5rem; height: 64px; display: flex; align-items: center; justify-content: space-between; }
      .eyebrow { font-family: monospace; font-size: 11px; letter-spacing: 0.1em; text-transform: uppercase; color: #2dd4bf; }
      .hero { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 2rem; align-items: center; padding-top: 3.5rem; }
      h1 { font-size: clamp(2rem, 4.5vw, 3.2rem); line-height: 1.08; margin: 12px 0; }
      .panel { border: 1px solid rgba(45,212,191,0.25); border-radius: 16px; padding: 1.5rem; background: #0b1b21; }
      .btn { border: 0; border-radius: 10px; padding: 0.68rem 1.15rem; background: #2dd4bf; color: #071216; font-weight: 700; cursor: pointer; }
      pre { background: #040b0e; border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; padding: 1rem; overflow-x: auto; font-size: 12px; color: #5eead4; }
      @keyframes ecg-flow { from { stroke-dashoffset: 240; } to { stroke-dashoffset: 0; } }
      .ecg-beam { stroke-dasharray: 44 196; animation: ecg-flow 2.2s linear infinite; }
    </style>
  </head>
  <body>
    <header>
      <div class="nav">
        <strong>CendanaMed Telehealth API</strong>
        <span class="eyebrow">Python 3.13 · Mode SERVER (Dockerfile · Port 8000)</span>
      </div>
    </header>
    <main class="wrap">
      <section class="hero">
        <div>
          <span class="eyebrow stagger">Clinical Triage &amp; Telemedicine</span>
          <h1 class="stagger">Triase pasien cerdas dengan respon <span style="color:#2dd4bf;">real-time.</span></h1>
          <p class="stagger" style="color:#bae6fd; line-height:1.65;">
            Server API Python berjalan di container read-only tanpa Node.js pada port kustom 8000, diperiksa otomatis lewat sidecar readiness probe.
          </p>
          <div class="stagger" style="margin-top:1.25rem; display:flex; gap:12px; align-items:center;">
            <button id="triage-btn" type="button" class="btn">Panggil GET /api/triage →</button>
            <a href="/api/triage" style="color:#5eead4; font-size:13px;">Buka JSON</a>
          </div>
        </div>
        <div class="panel stagger">
          <div style="display:flex; justify-content:space-between; font-family:monospace; font-size:11px; color:#94a3b8;">
            <span>TELEMETRY ECG WAVE</span>
            <span style="color:#2dd4bf;">PORT """ + str(PORT) + """</span>
          </div>
          <svg viewBox="0 0 380 155" style="width:100%; margin-top:10px;">
            <path class="draw-line" d="M 15 95 L 90 95 L 115 45 L 140 130 L 165 70 L 185 95 L 365 95" fill="none" stroke="rgba(45,212,191,0.4)" stroke-width="2" />
            <path class="ecg-beam" d="M 15 95 L 90 95 L 115 45 L 140 130 L 165 70 L 185 95 L 365 95" fill="none" stroke="#2dd4bf" stroke-width="3" stroke-linecap="round" />
          </svg>
        </div>
      </section>
      <section class="panel" style="margin-top:2rem;">
        <span class="eyebrow">RESPONS SERVER PYTHON</span>
        <pre id="triage-out">Klik tombol di atas untuk memanggil GET /api/triage…</pre>
      </section>
    </main>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js"></script>
    <script type="module">
      if (window.gsap) {
        window.gsap.fromTo('.stagger', { y: 18, opacity: 0 }, { y: 0, opacity: 1, duration: 0.7, stagger: 0.08, ease: 'power3.out' });
        document.querySelectorAll('.draw-line').forEach((p) => { const l = p.getTotalLength(); window.gsap.fromTo(p, { strokeDasharray: l, strokeDashoffset: l }, { strokeDashoffset: 0, duration: 1.5 }); });
      }
      let animateFn = null;
      import('https://cdn.jsdelivr.net/npm/motion@11.13.5/+esm').then((m) => { animateFn = m.animate; }).catch(() => {});
      const out = document.getElementById('triage-out');
      document.getElementById('triage-btn')?.addEventListener('click', async () => {
        const res = await fetch('/api/triage', { cache: 'no-store' });
        out.textContent = JSON.stringify(await res.json(), null, 2);
        if (animateFn) animateFn(out, { scale: [0.98, 1] }, { duration: 0.25 });
      });
    </script>
  </body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/api/triage" or self.path == "/health":
            payload = json.dumps({
                "ok": True,
                "service": "cendanamed-triage",
                "runtime": f"python-{sys.version.split()[0]}",
                "port": PORT,
                "clinicRegion": os.environ.get("CLINIC_REGION", "Jakarta Selatan"),
                "doctorsOnline": 14,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        body = HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"CendanaMed Python server listening on 0.0.0.0:{PORT}", flush=True)
    server.serve_forever()
