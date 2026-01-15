from fastapi import FastAPI

from web.routers import router

app = FastAPI()
app.include_router(router)
