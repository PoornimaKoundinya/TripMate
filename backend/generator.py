# generator.py
from math import radians, cos, sin, asin, sqrt
import datetime

def haversine(lat1, lon1, lat2, lon2):
    if None in (lat1, lon1, lat2, lon2):
        return None
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1)*cos(lat2)*sin(dlon/2)**2
    c = 2*asin(sqrt(a))
    return 6371 * c

def cheapest_deal(deals):
    if not deals:
        return None
    return min(deals, key=lambda d: float(d.get("price_per_person", 0.0)))

# Static rates used for hotels and flight fallback
HOTEL_BASE_BY_CITY = {
    "Hanoi": 3000, "Ho Chi Minh": 3500, "Bangkok": 3200, "Phuket": 4000,
    "Port Blair": 2500, "Kavaratti": 4500, "Colombo": 2800
}
HOTEL_TYPE_MULT = {
    "hostel": 0.25, "budget": 0.5, "mid": 1.0, "premium": 1.6, "luxury": 3.0
}

# static flight base table (INR per person)
STATIC_FLIGHT_BASE = {
    ("BLR","Hanoi"): 22000, ("BLR","Ho Chi Minh"): 24000, ("BLR","Bangkok"): 15000,
    ("BLR","Phuket"): 17000, ("BLR","Port Blair"): 8000, ("BLR","Kavaratti"): 12000,
    ("BLR","Colombo"): 9000
}

def static_flight_cost(origin_code, from_city, to_city, date_str, people):
    # Try exact origin->to pair; fallback to origin->some base; fallback flat
    key = (origin_code, to_city.replace(" ", ""))
    for (o,c),v in STATIC_FLIGHT_BASE.items():
        if o==origin_code and c.lower() == to_city.replace(" ","").lower(): 
            base = v
            break
    else:
        # try any pair with same origin and substring
        base = None
        for (o,c),v in STATIC_FLIGHT_BASE.items():
            if o==origin_code and to_city.lower().startswith(c.lower()):
                base = v
                break
        if not base:
            base = 15000
    # weekend surcharge
    try:
        d = datetime.datetime.fromisoformat(date_str)
        if d.weekday() in (4,5,6):
            base = int(base * 1.12)
    except Exception:
        pass
    return int(base * people)

def build_itinerary(db, selections, people, start_date_iso, hotel_type_choice, avg_speed_kmph=40.0):
    places_coll = db.collection("places")
    deals_coll = db.collection("deals")
    itinerary = []
    total_price = 0.0

    # determine city per day (first selected place's city)
    day_city_map = {}
    for day_key in sorted(selections.keys(), key=lambda s:int(s.replace("day",""))):
        place_ids = selections.get(day_key, [])
        city = None
        if place_ids:
            first = place_ids[0]
            pdoc = places_coll.document(first).get()
            if pdoc.exists:
                city = pdoc.to_dict().get("city")
        day_city_map[day_key] = city

    # nights per city (number of days spent there)
    nights_per_city = {}
    for day_key, city in day_city_map.items():
        if city:
            nights_per_city[city] = nights_per_city.get(city, 0) + 1

    # compute hotel costs per city
    hotels_selected = {}
    for city, nights in nights_per_city.items():
        base = HOTEL_BASE_BY_CITY.get(city.replace(" ",""), 3000)
        mult = HOTEL_TYPE_MULT.get(hotel_type_choice, 1.0)
        nightly = int(base * mult)
        cost = nightly * nights * people
        hotels_selected[city] = {"nightly": nightly, "nights": nights, "cost": cost}
        total_price += cost

    # parse start date
    try:
        start = datetime.date.fromisoformat(start_date_iso)
    except Exception:
        start = datetime.date.today()

    # Build each day
    for idx, day_key in enumerate(sorted(selections.keys(), key=lambda s:int(s.replace("day",""))), start=1):
        place_ids = selections.get(day_key, [])
        day_items = []
        for pid in place_ids:
            pdoc = places_coll.document(pid).get()
            if not pdoc.exists:
                continue
            pdata = pdoc.to_dict()
            # deal lookup
            deal_q = deals_coll.where("place_id","==", pid).stream()
            deals = [d.to_dict() for d in deal_q]
            if deals:
                d_best = cheapest_deal(deals)
                price = float(d_best.get("price_per_person", 0.0)) * people
            else:
                price = float(pdata.get("entry_fee", 0.0)) * people
            total_price += price
            day_items.append({
                "place_id": pid,
                "name": pdata.get("name"),
                "city": pdata.get("city"),
                "type": pdata.get("type"),
                "lat": pdata.get("lat"),
                "lon": pdata.get("lon"),
                "cost": round(price,2)
            })
        # travel legs
        travel = []
        for i in range(len(day_items)-1):
            a = day_items[i]; b = day_items[i+1]
            dist = haversine(a.get("lat"), a.get("lon"), b.get("lat"), b.get("lon"))
            time_hr = round(dist/avg_speed_kmph,2) if dist is not None else None
            travel.append({"from": a["name"], "to": b["name"], "distance_km": round(dist,2) if dist else None, "time_hr": time_hr})
        city = day_city_map.get(day_key)
        hotel_info = hotels_selected.get(city)
        itinerary.append({
            "day": idx,
            "date": (start + datetime.timedelta(days=idx-1)).isoformat(),
            "city": city,
            "items": day_items,
            "travel": travel,
            "hotel": hotel_info
        })

    return {"itinerary": itinerary, "hotels_selected": hotels_selected, "total_price": round(total_price,2), "currency":"INR"}
