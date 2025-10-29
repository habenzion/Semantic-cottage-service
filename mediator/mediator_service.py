from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import requests
from rdflib import Graph

router = APIRouter()
templates = Jinja2Templates(directory="templates")


@router.get("/mediator", response_class=HTMLResponse)
async def show_form(request: Request):
    """Display form for user to input search criteria and service URL."""
    return templates.TemplateResponse("mediator.html", {"request": request, "results": None})


@router.post("/mediator", response_class=HTMLResponse)
async def mediator_service(
    request: Request,
    service_url: str = Form(...),
    location: str = Form(...),
    start_date: str = Form(...),
    end_date: str = Form(...),
):
    """
    1️⃣ Collect input from the form.
    2️⃣ Send GET request to SSWAP service URL (retrieve RDF description).
    3️⃣ Send POST (search request) to remote SSWAP endpoint.
    4️⃣ Parse RDF response.
    """
    try:
        # Step 1: Get RDF service description (RDG)
        desc_resp = requests.get(service_url)
        if desc_resp.status_code != 200:
            return templates.TemplateResponse("mediator.html", {
                "request": request,
                "error": f"Failed to fetch service description ({desc_resp.status_code})",
                "results": None
            })

        # Step 2: Create search request payload (simulate RIG)
        payload = {
            "location": location,
            "start_date": start_date,
            "end_date": end_date
        }

        # Step 3: Send POST to remote service
        response = requests.post(service_url, json=payload)

        if response.status_code != 200:
            return templates.TemplateResponse("mediator.html", {
                "request": request,
                "error": f"Remote service returned error: {response.status_code}",
                "results": None
            })

        # Step 4: Parse RDF/XML response
        g = Graph()
        g.parse(data=response.text)

        results = []
        for s, p, o in g:
            results.append(f"{s} {p} {o}")

        return templates.TemplateResponse("mediator.html", {
            "request": request,
            "results": results,
            "success": "Response received successfully."
        })

    except Exception as e:
        return templates.TemplateResponse("mediator.html", {
            "request": request,
            "error": str(e),
            "results": None
        })
