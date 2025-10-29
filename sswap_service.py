from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from rdflib import Graph, Namespace

app = FastAPI()
templates = Jinja2Templates(directory="templates")

@app.get("/sswap_cottage", response_class=HTMLResponse)
def search_cottages(request: Request, service_name: str = Query(None)):
    g = Graph()
    g.parse("cottageData.rdf", format="turtle")

    EX = Namespace("http://localhost:8000/Cottage-SSWAP/onto/cottageOntology.owl#")

    results = []
    for s, p, o in g.triples((None, EX.name, None)):
        # Find cottages where the name or location contains the search term
        name = str(o)
        location = None
        price = None

        for _, p2, o2 in g.triples((s, EX.location, None)):
            location = str(o2)
        for _, p3, o3 in g.triples((s, EX.price, None)):
            price = str(o3)

        if service_name.lower() in name.lower() or (location and service_name.lower() in location.lower()):
            results.append({
                "name": name,
                "location": location,
                "price": price
            })

    return templates.TemplateResponse(
        "sswap_cottage.html",
        {"request": request, "results": results, "query": service_name}
    )
