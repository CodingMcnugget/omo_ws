import asyncio
import logging
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles

# ---------- 设置日志 ----------
logging.basicConfig(level=logging.DEBUG, format="%(asctime)s [%(levelname)s] %(message)s")

app = FastAPI()

# 1) 注册 WebSocket 路由，并添加调试日志
@app.websocket("/ws")
async def ws_echo(ws: WebSocket):
    await ws.accept()
    logging.debug("WebSocket connection accepted")
    in_q = asyncio.Queue()
    out_q = asyncio.Queue()

    async def reader():
        try:
            while True:
                data = await ws.receive_bytes()
                logging.debug(f"Reader: received {len(data)} bytes")
                await in_q.put(data)
        except WebSocketDisconnect:
            logging.debug("Reader: WebSocket disconnected")

    async def processor():
        try:
            while True:
                chunk = await in_q.get()
                logging.debug(f"Processor: got chunk of size {len(chunk)}")
                await out_q.put(chunk)
        except asyncio.CancelledError:
            logging.debug("Processor: cancelled")

    async def writer():
        try:
            while True:
                chunk = await out_q.get()
                logging.debug(f"Writer: sending chunk of size {len(chunk)}")
                await ws.send_bytes(chunk)
        except WebSocketDisconnect:
            logging.debug("Writer: WebSocket disconnected")

    tasks = [asyncio.create_task(coro()) for coro in (reader, processor, writer)]
    done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    for t in pending:
        t.cancel()
    logging.debug("WebSocket handler: tasks completed, connection closed")


# 2) 挂载静态文件到 /static
app.mount("/static", StaticFiles(directory="static"), name="static")

# 3) HTTP 路由：返回首页
@app.get("/", response_class=HTMLResponse)
async def index():
    logging.debug("HTTP GET /  - serving index.html")
    return FileResponse(Path("static/index.html"))
