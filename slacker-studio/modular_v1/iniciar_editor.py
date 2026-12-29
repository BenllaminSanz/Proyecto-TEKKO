#!/usr/bin/env python3
"""Servidor local ligero para el Estudio Unificado de Pixel Art de Slacker U.

Sirve editor_slacker_u.html con catalogo fresco desde disco y permite guardar
cambios directamente en los PNG de modular_v1/ y actualizar modular_chars.json
del juego con respaldo automatico.

Uso:
  python iniciar_editor.py [--port 8765] [--no-browser]
"""
from __future__ import annotations

import argparse
import json
import socket
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

MOD_ROOT = Path(__file__).resolve().parent
if str(MOD_ROOT) not in sys.path:
    sys.path.insert(0, str(MOD_ROOT))

import build_pixel_editor  # noqa: E402
import studio_catalog  # noqa: E402


def _find_free_port(preferred: int) -> int:
    for port in range(preferred, preferred + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class StudioHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        print(f"[STUDIO] {fmt % args}")

    def _send_json(self, code: int, obj: dict) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)
        try:
            if path in ("/", "/index.html", "/editor_slacker_u.html"):
                html = build_pixel_editor.render_studio_html()
                raw = html.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(raw)
                return
            if path == "/api/health":
                self._send_json(HTTPStatus.OK, {"ok": True})
                return
            if path == "/api/catalog":
                cat = studio_catalog.build_studio_catalog()
                self._send_json(HTTPStatus.OK, cat)
                return
            if path == "/api/rooms":
                self._send_json(HTTPStatus.OK, studio_catalog.load_rooms_studio_data())
                return
            if path == "/api/rooms/bg":
                rid = (qs.get("room") or [""])[0].strip()
                if not rid:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "Falta parametro ?room="})
                    return
                self._send_json(HTTPStatus.OK, studio_catalog.render_room_background_b64(rid))
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Ruta no encontrada"})
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
        except Exception as exc:
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"ok": False, "error": str(exc)})

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        handlers = {
            "/api/save": lambda body: studio_catalog.apply_studio_edits(
                body, dry_run=bool(body.get("dry_run", False)), rebuild_html=not bool(body.get("dry_run", False))
            ),
            "/api/components/create": studio_catalog.create_wardrobe_component,
            "/api/components/update": studio_catalog.update_wardrobe_component,
            "/api/components/delete": studio_catalog.delete_wardrobe_component,
            "/api/furniture/create": studio_catalog.create_furniture_item,
            "/api/furniture/update": studio_catalog.update_furniture_item,
            "/api/furniture/delete": studio_catalog.delete_furniture_item,
            "/api/rooms/bg": lambda body: studio_catalog.render_room_background_b64(
                str(body.get("room_id", "")),
                body.get("room") if isinstance(body.get("room"), dict) else None,
            ),
            "/api/rooms/save": studio_catalog.save_rooms_studio_data,
        }
        handler = handlers.get(path)
        if handler is None:
            self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Ruta no encontrada"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 20 * 1024 * 1024:
                self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": "Tamano de peticion invalido"})
                return
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            res = handler(body)
            self._send_json(HTTPStatus.OK, res)
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(exc)})
        except Exception as exc:
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"ok": False, "error": str(exc)})


def main() -> None:
    parser = argparse.ArgumentParser(description="Servidor local del Estudio Unificado Slacker U.")
    parser.add_argument("--port", type=int, default=8765, help="Puerto local preferido (default: 8765).")
    parser.add_argument("--no-browser", action="store_true", help="No abre el navegador automaticamente.")
    args = parser.parse_args()

    port = _find_free_port(args.port)
    server = ThreadingHTTPServer(("127.0.0.1", port), StudioHandler)
    url = f"http://127.0.0.1:{port}/"
    print(f"[STUDIO] Estudio Unificado de Slacker U activo en: {url}")
    print("[STUDIO] Pulsa Ctrl+C para cerrar el servidor.")
    if not args.no_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[STUDIO] Cerrando servidor...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
