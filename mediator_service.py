# mediator_service.py
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import requests

app = FastAPI(title="Mediator Service")
templates = Jinja2Templates(directory="templates")

@app.get("/mediator", response_class=HTMLResponse)
def mediator_form(request: Request):
    return templates.TemplateResponse("mediator.html", {"request": request})

@app.post("/search", response_class=HTMLResponse)
def search(
    request: Request,
    service_url: str = Form(...),
    location: str = Form(...),
    start_date: str = Form(...),
    end_date: str = Form(...),
    required_places: int = Form(1)
):
    try:
        # Call the SSWAP service
        payload = {
            "location": location,
            "start_date": start_date,
            "end_date": end_date,
            "required_places": required_places
        }
        response = requests.post(service_url, json=payload, timeout=10)
        response.raise_for_status()
        results = response.json()
        return templates.TemplateResponse(
            "mediator.html",
            {"request": request, "results": results, "success": f"{len(results)} cottages found."}
        )
    except requests.exceptions.RequestException as e:
        return templates.TemplateResponse(
            "mediator.html",
            {"request": request, "error": str(e)}
        )
