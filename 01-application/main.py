import os
import socket
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()

Instrumentator().instrument(app).expose(app)

@app.get("/", response_class=HTMLResponse)
async def root():
    hostname = socket.gethostname()
    try:
        ip_address = socket.gethostbyname(hostname)
    except Exception:
        ip_address = "127.0.0.1"
    author = os.getenv("AUTHOR", "Переменная окружения не найдена")

    return f"""
    <html>
        <head><title>DevOps Test App</title></head>
        <body style="font-family: sans-serif; padding: 2rem;">
            <h1>Application Info</h1>
            <ul>
                <li><b>Hostname:</b> {hostname}</li>
                <li><b>IP Address:</b> {ip_address}</li>
                <li><b>Author:</b> {author}</li>
            </ul>
        </body>
    </html>
    """

@app.get("/health")
async def health():
    return {"status": "ok"}