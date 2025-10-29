# sswap_service/app.py
from flask import Flask, request, Response, send_from_directory, jsonify
from rdflib import Graph, Namespace, URIRef, BNode, Literal
from rdflib.namespace import RDF, RDFS, XSD
import os
import task6_search   # your Task-6 search module (see notes)
import datetime

app = Flask(__name__)

# Namespaces
SSWAP = Namespace("http://sswap.info/ont/")
ONT = Namespace("http://localhost:5001/onto/cottage-ontology.owl#")
SERVICE_URI = "http://localhost:5001/sswap/rdg"
INVOKE_URI = "http://localhost:5001/sswap/invoke"

# Serve ontology files from /onto/<file>
@app.route("/onto/<path:filename>")
def serve_onto(filename):
    return send_from_directory(os.path.join(app.root_path, "static", "onto"), filename)

# RDG: returns the service description (GET)
@app.route("/sswap/rdg", methods=["GET"])
def rdg():
    g = Graph()
    g.bind("sswap", SSWAP)
    g.bind("ont", ONT)
    svc = URIRef(SERVICE_URI)
    g.add((svc, RDF.type, SSWAP.Resource))
    g.add((svc, RDFS.label, Literal("Cottage Booking SSWAP Service")))
    g.add((svc, SSWAP.hasInput, ONT.CottageSearchRequest))
    g.add((svc, SSWAP.hasOutput, ONT.CottageSearchResult))
    g.add((svc, SSWAP.serviceEndpoint, URIRef(INVOKE_URI)))
    # you can add more metadata if you like
    return Response(g.serialize(format="turtle"), mimetype="text/turtle")

# INVOKE: accept RIG (RDF), run search, return RRG (RDF)
@app.route("/sswap/invoke", methods=["POST"])
def invoke():
    # parse incoming RDF (try content types)
    data = request.data
    g = Graph()
    content_type = request.headers.get("Content-Type", "text/turtle")
    try:
        if "xml" in content_type:
            g.parse(data=data, format="application/rdf+xml")
        else:
            g.parse(data=data.decode("utf-8"), format="turtle")
    except Exception as e:
        return Response(f"Failed to parse RDF: {e}", status=400)

    # find the request node: an instance of CottageSearchRequest
    req_node = None
    for s in g.subjects(RDF.type, ONT.CottageSearchRequest):
        req_node = s
        break
    if req_node is None:
        # If not typed, try the first blank node
        for s in g.subjects():
            req_node = s
            break
    if req_node is None:
        return Response("No request found in RIG", status=400)

    # Extract inputs (adapt property URIs to your ontology)
    def get_literal(prop):
        o = g.value(req_node, ONT[prop])
        return str(o) if o is not None else None

    # Using property localnames as in ONT namespace (example)
    params = {}
    for pname in ["minCapacity", "maxPrice", "startDate", "endDate", "location"]:
        val = None
        try:
            val = g.value(req_node, ONT[pname])
            if val:
                params[pname] = str(val)
        except Exception:
            pass

    # Convert dates/numbers as needed
    # Call your Task6 search function (you must adapt to its signature)
    results = task6_search.search_cottages(params)  # expect list of dicts

    # Build RRG graph
    out = Graph()
    out.bind("ont", ONT)
    response_node = BNode()
    out.add((response_node, RDF.type, ONT.CottageSearchResult))

    # Attach booking suggestions
    for res in results:
        s = BNode()
        out.add((response_node, ONT.hasSuggestion, s))
        out.add((s, RDF.type, ONT.BookingSuggestion))
        # assume result dict has 'id','price','total','available','name'
        if 'id' in res:
            out.add((s, ONT.cottageId, Literal(res['id'])))
        if 'name' in res:
            out.add((s, ONT.name, Literal(res['name'])))
        if 'pricePerNight' in res:
            out.add((s, ONT.pricePerNight, Literal(res['pricePerNight'], datatype=XSD.decimal)))
        if 'totalPrice' in res:
            out.add((s, ONT.totalPrice, Literal(res['totalPrice'], datatype=XSD.decimal)))
        if 'available' in res:
            out.add((s, ONT.available, Literal(res['available'])))
    ttl = out.serialize(format="turtle")
    return Response(ttl, mimetype="text/turtle")
