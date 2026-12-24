from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import List

app = FastAPI()

# کلاسی برای مدیریت ۲ نفری که وصل میشن (تو و دوستت)
class ConnectionManager:
    def init(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: str, sender: WebSocket):
        # پیام رو فقط برای طرف مقابل بفرست
        for connection in self.active_connections:
            if connection != sender:
                await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket)
    try:
        while True:
            # دریافت پیام در کسری از ثانیه
            data = await websocket.receive_text()
            # مخابره مستقیم به نفر دوم بدون هیچ لاگی
            await manager.broadcast(f"{client_id}: {data}", websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
from fastapi.responses import FileResponse

@app.get("/")
async def home():
    return FileResponse("index.html")




