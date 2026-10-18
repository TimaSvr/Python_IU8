from http.server import HTTPServer, BaseHTTPRequestHandler
import json

USERS_DATA = {
    "user1": {"name": "Алексей", "game": "Dota 2", "level": 42, "score": 15320, "playtime_hours": 210},
    "user2": {"name": "Мария", "game": "Valorant", "level": 30, "score": 9870, "playtime_hours": 95},
    "user3": {"name": "Игорь", "game": "CS2", "level": 55, "score": 21000, "playtime_hours": 340},
}


class Handler(BaseHTTPRequestHandler):

    def _send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        try:
            path = self.path.split("?", 1)[0]
            parts = path.strip("/").split("/")

            if parts == ["users"]:
                self._send_json(200, USERS_DATA)
                return

            if len(parts) == 2 and parts[0] == "users":
                user_id = parts[1]
                if user_id not in USERS_DATA:
                    self._send_json(404, {"error": "Пользователь не найден"})
                    return
                self._send_json(200, USERS_DATA[user_id])
                return

            self._send_json(404, {"error": "Маршрут не найден"})

        except Exception as e:
            self._send_json(500, {"error": str(e)})

    def do_POST(self):
        try:
            path = self.path.split("?", 1)[0]
            parts = path.strip("/").split("/")

            if not (len(parts) == 3 and parts[0] == "users" and parts[2] == "score"):
                self._send_json(404, {"error": "Маршрут не найден"})
                return

            user_id = parts[1]
            if user_id not in USERS_DATA:
                self._send_json(404, {"error": "Пользователь не найден"})
                return

            try:
                length = int(self.headers.get("Content-Length", 0))
            except ValueError:
                self._send_json(400, {"error": "Некорректный Content-Length"})
                return

            if length <= 0:
                self._send_json(400, {"error": "Тело запроса отсутствует"})
                return

            raw = self.rfile.read(length)

            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                self._send_json(400, {"error": "Невалидный JSON"})
                return

            if "score" not in data:
                self._send_json(400, {"error": "Поле score обязательно"})
                return

            score = data["score"]
            if not isinstance(score, (int, float)) or isinstance(score, bool):
                self._send_json(400, {"error": "Поле score должно быть числом"})
                return

            USERS_DATA[user_id]["score"] += score
            self._send_json(200, USERS_DATA[user_id])

        except Exception as e:
            self._send_json(500, {"error": str(e)})

    def do_DELETE(self):
        self._send_json(405, {"error": "Метод не поддерживается"})


if __name__ == "__main__":
    server = HTTPServer(("localhost", 8000), Handler)
    print("Сервер на http://localhost:8000")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()