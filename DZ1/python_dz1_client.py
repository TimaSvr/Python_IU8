import requests

BASE = "http://localhost:8000"


def get(path):
    r = requests.get(BASE + path)
    print("GET", path, " ", r.status_code, r.text)


def post(path, body):
    r = requests.post(BASE + path, json=body)
    print("POST", path, " ", r.status_code, r.text)


def post_raw(path, raw):
    r = requests.post(BASE + path, data=raw,
                      headers={"Content-Type": "application/json"})
    print("POST", path, " ", r.status_code, r.text)


def post_no_body(path):
    r = requests.post(BASE + path)
    print("POST", path, " ", r.status_code, r.text)


def delete(path):
    r = requests.delete(BASE + path)
    print("DELETE", path, " ", r.status_code, r.text)


# хорошие
get("/users")
get("/users/user2")
post("/users/user1/score", {"score": 500})
get("/users/user1")

# плохие
get("/users/user99")
get("/foo")
post_no_body("/users/user1/score")
post("/users/user1/score", {"score": "abc"})
post_raw("/users/user1/score", "{bad json")
delete("/users")

# проверка что сервер жив
get("/users")