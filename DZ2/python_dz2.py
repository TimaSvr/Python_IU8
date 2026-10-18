from pydantic import BaseModel, Field, ValidationError
from http.server import HTTPServer, BaseHTTPRequestHandler
import json


class UserStats(BaseModel):
    name: str = Field(..., description="Имя игрока")
    game: str = Field(..., description="Название игры")
    level: int = Field(..., ge=0, description="Уровень игрока")
    score: int = Field(..., ge=0, description="Количество очков")
    playtime_hours: int = Field(..., ge=0, description="Время в игре (часы)")


class ScoreUpdate(BaseModel):
    score: int = Field(..., description="Сколько очков прибавить")

USERS_DATA: dict[str, UserStats] = {
    "user1": UserStats(name="Алексей", game="Dota 2", level=42, score=15320, playtime_hours=210),
    "user2": UserStats(name="Мария", game="Valorant", level=30, score=9870, playtime_hours=95),
    "user3": UserStats(name="Игорь", game="CS2", level=55, score=21000, playtime_hours=340),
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
                p = {uid: u.model_dump() for uid, u in USERS_DATA.items()}
                self._send_json(200, p)
                return

            if len(parts) == 2 and parts[0] == "users":
                user_id = parts[1]
                if user_id not in USERS_DATA:
                    self._send_json(404, {"error": "Пользователь не найден"})
                    return
                self._send_json(200, USERS_DATA[user_id].model_dump())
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
                update = ScoreUpdate.model_validate_json(raw)
            except ValidationError:
                types = {err["type"] for err in e.errors()}
                if "json_invalid" in types:
                    self._send_json(400, {"error": "Невалидный JSON"})
                elif "missing" in types:
                    self._send_json(400, {"error": "Поле score обязательно"})
                else:
                    self._send_json(400, {"error": "Поле score должно быть числом"})
                return
                        
            USERS_DATA[user_id].score += update.score
        
            self._send_json(200, USERS_DATA[user_id].model_dump())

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