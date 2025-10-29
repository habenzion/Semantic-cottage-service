from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from mediator_service import router as mediator_router

app = FastAPI()

app.include_router(mediator_router)

app.mount("/templates", StaticFiles(directory="templates"), name="templates")

@app.get("/mediator")
def mediator_page():
    return FileResponse("templates/mediator.html")
