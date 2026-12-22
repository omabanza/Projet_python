'''
Fausse API REST pour tester sans PHP.
Dans config/config_api.py :  HOST = "http://localhost:8000"   API_DIR = "/api"
'''
import json
from urllib.parse import urlparse, parse_qs
from http.server import BaseHTTPRequestHandler, HTTPServer

DATA = {
    "manufacturers": [{"id": 1, "name": "Camp", "short_name": "CP"},
                      {"id": 2, "name": "Petzl", "short_name": None}],
    "types": [{"id": 1, "name": "Mousqueton"}, {"id": 2, "name": "Corde"}],
    "models": [{"id": 1, "name": "Nano22", "life_time": 10, "ce": 1,
                "manufacturer_id": 1, "type_id": 1}],
    "users": [{"id": 1, "first_name": "Alice", "last_name": "Martin", "login": "amartin"}],
    "materials": [
        {"id": 1, "model_id": 1, "user_id": 1, "marking": "AB12",
         "distinctive_sign": "Ruban rouge", "date": "2024-03-01",
         "acquisition_date": "2024-04-10", "service_date": "2024-05-01",
         "group_number": 0, "is_lost": 0, "is_reformed": 0,
         "next_control_date": "2027-01-10"},
        {"id": 2, "model_id": 1, "user_id": 1, "marking": "CD34",
         "distinctive_sign": "", "date": "2025-06-15",
         "acquisition_date": "2025-07-01", "service_date": "2025-07-15",
         "group_number": 0, "is_lost": 0, "is_reformed": 0,
         "next_control_date": "2026-12-01"},
    ],
    "controls": [{"material_id": 1, "user_id": 1, "date": "2026-01-10",
                  "report": "RAS", "is_exceptional": 0}],
}


def filter_items(route, items, query):
    for key, values in query.items():
        v = values[0]
        if route == "materials" and key in ("manufacturer_id", "type_id"):
            ids = {m["id"] for m in DATA["models"] if str(m.get(key)) == v}
            items = [i for i in items if i.get("model_id") in ids]
        elif route == "materials" and key == "year":
            items = [i for i in items if str(i.get("date") or "")[:4] == v]
        elif route == "materials" and key == "next_control_date":
            items = [i for i in items if str(i.get("next_control_date") or "9999") <= v]
        else:
            items = [i for i in items if str(i.get(key)) == v]
    return items


class Handler(BaseHTTPRequestHandler):

    def _parse(self):
        url = urlparse(self.path)
        parts = [p for p in url.path.split("/") if p]
        if "api" in parts:
            parts = parts[parts.index("api") + 1:]
        route = parts[0] if parts else ""
        rid = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else None
        return route, rid, parse_qs(url.query)

    def _send(self, code, obj=None):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        if obj is not None:
            self.wfile.write(json.dumps(obj).encode())

    def _body(self):
        n = int(self.headers.get("Content-Length", 0))
        try:
            return json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return None

    def do_GET(self):
        route, rid, query = self._parse()
        if route not in DATA:
            return self._send(404, {"message": "Not Found"})
        if rid is not None:
            found = [i for i in DATA[route] if i.get("id") == rid]
            return self._send(200, found[0]) if found else self._send(404, {"message": "Not Found"})
        self._send(200, filter_items(route, DATA[route], query))

    def do_POST(self):
        route, rid, query = self._parse()
        body = self._body()
        if body is None:
            return self._send(400, {"message": "Bad JSON"})
        if route == "import":
            for name in DATA:
                if name in body:
                    DATA[name] = body[name]
            return self._send(200, {"message": "imported"})
        if route not in DATA:
            return self._send(404, {"message": "Not Found"})
        body["id"] = max([i.get("id", 0) for i in DATA[route]] + [0]) + 1
        DATA[route].append(body)
        self._send(200, body)

    def do_PUT(self):
        route, rid, query = self._parse()
        body = self._body()
        if route not in DATA or rid is None or body is None:
            return self._send(404, {"message": "Not Found"})
        for i in DATA[route]:
            if i.get("id") == rid:
                i.update(body)
                return self._send(200, i)
        self._send(404, {"message": "Not Found"})

    def do_DELETE(self):
        route, rid, query = self._parse()
        if route not in DATA or rid is None:
            return self._send(404, {"message": "Not Found"})
        if not any(i.get("id") == rid for i in DATA[route]):
            return self._send(404, {"message": "Not Found"})
        DATA[route] = [i for i in DATA[route] if i.get("id") != rid]
        self._send(200, {})


if __name__ == "__main__":
    print("Fausse API sur http://localhost:8000/api/  (Ctrl+C pour arrêter)")
    HTTPServer(("localhost", 8000), Handler).serve_forever()