# main.py
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from firestore_client import get_firestore_client
from generator import build_itinerary, static_flight_cost
from datetime import datetime, timedelta
import uuid

app = FastAPI(title="TripTailor Chat Backend (Firestore)")

db = get_firestore_client()

class StartRequest(BaseModel):
    country_code: str
    start_date: str
    days: int
    people: int
    budget: float | None = None
    hotel_type: str  # hostel | budget | mid | premium | luxury
    origin_code: str | None = "BLR"

class GenerateRequest(BaseModel):
    session_id: str | None = None
    country_code: str
    start_date: str
    days: int
    people: int
    hotel_type: str
    selections: dict  # day1: [place_doc_id,...]
    origin_code: str | None = "BLR"

class BookingRequest(BaseModel):
    session_id: str
    user_name: str
    user_email: str
    itinerary: dict
    total_price: float

def make_session(session_id=None):
    sid = session_id or str(uuid.uuid4())
    sess_ref = db.collection("sessions").document(sid)
    if not sess_ref.get().exists:
        sess_ref.set({"created_at": datetime.utcnow().isoformat(), "messages": [], "state": {}})
    return sid

@app.post("/api/start")
def start(req: StartRequest):
    sid = make_session()
    state = {
        "country_code": req.country_code,
        "start_date": req.start_date,
        "days": req.days,
        "people": req.people,
        "budget": req.budget,
        "hotel_type": req.hotel_type,
        "origin_code": req.origin_code
    }
    db.collection("sessions").document(sid).update({"state": state})
    return {"session_id": sid, "state": state}

@app.post("/api/generate")
def generate(req: GenerateRequest):
    sid = make_session(req.session_id)
    sess_ref = db.collection("sessions").document(sid)
    sess_ref.update({"state.selections": req.selections}, merge=True)
    res = build_itinerary(db, req.selections, req.people, req.start_date, req.hotel_type)
    # flights: origin -> first city, moves between cities, return to origin
    flights = []
    day_cities = [d.get("city") for d in res["itinerary"]]
    origin = req.origin_code or "BLR"
    if day_cities and day_cities[0]:
        fcost = static_flight_cost(origin, origin, day_cities[0], req.start_date, req.people)
        flights.append({"from": origin, "to": day_cities[0], "date": req.start_date, "cost": fcost})
        res["total_price"] += fcost
    for i in range(len(day_cities)-1):
        c1 = day_cities[i]; c2 = day_cities[i+1]
        if c1 and c2 and c1 != c2:
            move_date = (datetime.fromisoformat(req.start_date).date() + timedelta(days=i+1)).isoformat()
            fcost = static_flight_cost(origin, c1, c2, move_date, req.people)
            flights.append({"from": c1, "to": c2, "date": move_date, "cost": fcost})
            res["total_price"] += fcost
    # optional return flight from last city to origin on last day
    if day_cities and day_cities[-1]:
        return_date = (datetime.fromisoformat(req.start_date).date() + timedelta(days=req.days-1)).isoformat()
        fcost = static_flight_cost(origin, day_cities[-1], origin, return_date, req.people)
        flights.append({"from": day_cities[-1], "to": origin, "date": return_date, "cost": fcost})
        res["total_price"] += fcost

    # save to session messages
    sess_ref.update({"messages": [{"sender":"bot","text":"Generated itinerary","itinerary":res, "ts": datetime.utcnow().isoformat()}]})
    return {"session_id": sid, "result": res, "flights": flights}

@app.post("/api/book")
def book(req: BookingRequest):
    bdoc = db.collection("bookings").document()
    bdoc.set({
        "session_id": req.session_id,
        "user_name": req.user_name,
        "user_email": req.user_email,
        "itinerary": req.itinerary,
        "total_price": req.total_price,
        "created_at": datetime.utcnow().isoformat()
    })
    return {"ok": True, "booking_id": bdoc.id}

@app.get("/api/countries")
def countries_list():
    docs = db.collection("countries").stream()
    return [{"id": d.id, **d.to_dict()} for d in docs]

@app.get("/api/places")
def places_list(country_code: str):
    docs = db.collection("places").where("country_id", "==", country_code).stream()
    out = []
    for d in docs:
        p = d.to_dict(); p["id"] = d.id
        out.append(p)
    return out

@app.get("/api/session/{sid}")
def get_session(sid: str):
    doc = db.collection("sessions").document(sid).get()
    if not doc.exists:
        raise HTTPException(status_code=404, detail="session not found")
    return {"id": doc.id, **doc.to_dict()}

@app.get("/api/health")
def health():
    return {"ok": True}
