from flask import Flask, jsonify
import threading
import time
import requests
import hashlib

app = Flask(__name__)

API_LIST = [
    {
        "url": "http://147.135.212.197/crapi/st/viewstats?token=RVJVRkVBUzRrd2OCgJOKaGKBjVxJZ49gioRsSVlyh0JmhZlghGJ2aw",
        "type": "array"
    },
    {
        "url": "http://51.77.216.195/crapi/rx/viewstats?token=QlVTSTRSQkdkmI5ZRJZygGhzkGFCk4p7YYNhWmJsaoSJVE9oVY2Q",
        "type": "json"
    }
]

stored_data = []
last_hash = {}

def generate_hash(data):
    return hashlib.md5(str(data).encode()).hexdigest()

def background_worker():
    while True:
        for api in API_LIST:
            try:
                r = requests.get(api["url"], timeout=10)
                data = r.json()

                if api["type"] == "array":
                    if not data:
                        continue
                    latest = data[0]
                    formatted = {
                        "cli": latest[0],
                        "number": latest[1],
                        "message": latest[2],
                        "datetime": latest[3]
                    }

                elif api["type"] == "json":
                    if not data.get("data"):
                        continue
                    raw = data["data"][0]
                    formatted = {
                        "cli": raw["cli"],
                        "number": raw["num"],
                        "message": raw["message"],
                        "datetime": raw["dt"]
                    }

                else:
                    continue

                h = generate_hash(formatted)

                if api["url"] not in last_hash or last_hash[api["url"]] != h:
                    stored_data.insert(0, formatted)
                    last_hash[api["url"]] = h

            except:
                pass

        time.sleep(5)

@app.route("/")
def home():
    return jsonify(stored_data[:50])

if __name__ == "__main__":
    thread = threading.Thread(target=background_worker)
    thread.daemon = True
    thread.start()
    app.run(host="0.0.0.0", port=10000)
