from fastapi import FastAPI

from controller.health_controller import router as health_router
from controller.upload_controller import router as upload_router
from controller.chat_controller import router as chat_router


app = FastAPI(
    title="Enterprise Knowledge Assistant",
    version="1.0"
)

app.include_router(health_router)

app.include_router(upload_router)

app.include_router(chat_router)