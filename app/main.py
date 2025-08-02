# app/main.py
import asyncio
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()

# 1) 先注册 WebSocket 路由
@app.websocket("/ws")
async def ws_echo(ws: WebSocket):
    await ws.accept()
    in_q = asyncio.Queue()
    out_q = asyncio.Queue()

    async def reader():
        try:
            while True:
                data = await ws.receive_bytes()
                await in_q.put(data)
        except WebSocketDisconnect:
            pass

    async def processor():
        try:
            while True:
                chunk = await in_q.get()
                await out_q.put(chunk)
        except asyncio.CancelledError:
            pass

    async def writer():
        try:
            while True:
                chunk = await out_q.get()
                await ws.send_bytes(chunk)
        except WebSocketDisconnect:
            pass

    tasks = [asyncio.create_task(coro()) for coro in (reader, processor, writer)]
    done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    for t in pending: t.cancel()


# 2) 然后挂载静态文件到 /static
app.mount("/static", StaticFiles(directory="static"), name="static")

# 3) 用一个普通 HTTP 路由来 serve 你的 index.html
@app.get("/", response_class=HTMLResponse)
async def index():
    # 这里要确保路径正确，项目根里有 static/index.html
    return FileResponse(Path("static/index.html"))
