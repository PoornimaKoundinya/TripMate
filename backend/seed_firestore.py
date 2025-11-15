# seed_firestore.py
from firestore_client import get_firestore_client
db = get_firestore_client()

def seed():
    # countries
    countries = [
        {"id":"VN","name":"Vietnam","main_city":"Hanoi"},
        {"id":"TH","name":"Thailand","main_city":"Bangkok"},
        {"id":"AND","name":"Andaman & Nicobar","main_city":"Port Blair"},
        {"id":"LK","name":"Sri Lanka","main_city":"Colombo"}
    ]
    for c in countries:
        db.collection("countries").document(c["id"]).set(c)

    # places for Vietnam
    vn_places = [
        {"country_id":"VN","name":"Ha Long Bay","type":"activity","city":"Hanoi","lat":20.9101,"lon":107.1839,"entry_fee":1000.0},
        {"country_id":"VN","name":"Hanoi Old Quarter","type":"activity","city":"Hanoi","lat":21.0278,"lon":105.8342,"entry_fee":0.0},
        {"country_id":"VN","name":"Sapa Terraces","type":"activity","city":"Hanoi","lat":22.3410,"lon":103.8448,"entry_fee":1200.0},
        {"country_id":"VN","name":"Cu Chi Tunnels","type":"activity","city":"Ho Chi Minh","lat":11.0000,"lon":106.3833,"entry_fee":400.0},
        {"country_id":"VN","name":"Ben Thanh Market","type":"activity","city":"Ho Chi Minh","lat":10.7721,"lon":106.6980,"entry_fee":0.0}
    ]
    for p in vn_places:
        db.collection("places").document().set(p)

    # places for Thailand
    th_places = [
        {"country_id":"TH","name":"Grand Palace","type":"activity","city":"Bangkok","lat":13.7500,"lon":100.4925,"entry_fee":500.0},
        {"country_id":"TH","name":"Chatuchak Market","type":"activity","city":"Bangkok","lat":13.8006,"lon":100.5536,"entry_fee":0.0},
        {"country_id":"TH","name":"Phi Phi Islands","type":"activity","city":"Phuket","lat":7.7407,"lon":98.7785,"entry_fee":1500.0},
    ]
    for p in th_places:
        db.collection("places").document().set(p)

    # places for Andaman
    and_places = [
        {"country_id":"AND","name":"Radhanagar Beach","type":"activity","city":"Havelock","lat":11.9941,"lon":92.6586,"entry_fee":0.0},
        {"country_id":"AND","name":"Cellular Jail","type":"activity","city":"Port Blair","lat":11.6665,"lon":92.7441,"entry_fee":100.0}
    ]
    for p in and_places:
        db.collection("places").document().set(p)

    # places for Sri Lanka
    lk_places = [
        {"country_id":"LK","name":"Galle Fort","type":"activity","city":"Galle","lat":6.0329,"lon":80.2167,"entry_fee":0.0},
        {"country_id":"LK","name":"Sigiriya Rock","type":"activity","city":"Dambulla","lat":7.9579,"lon":80.7590,"entry_fee":1200.0},
        {"country_id":"LK","name":"Colombo National Museum","type":"activity","city":"Colombo","lat":6.9155,"lon":79.8530,"entry_fee":200.0}
    ]
    for p in lk_places:
        db.collection("places").document().set(p)

    # create sample deals linked to place ids (simple: entry fee as deal)
    place_docs = list(db.collection("places").stream())
    for p in place_docs:
        pdata = p.to_dict()
        if pdata.get("type") == "activity":
            db.collection("deals").document().set({
                "place_id": p.id,
                "agency": "LocalTours",
                "price_per_person": pdata.get("entry_fee", 0.0)
            })

    # static flight prices matrix (document per pair)
    flights = [
        {"origin":"BLR","destination":"Hanoi","price_per_person":22000},
        {"origin":"BLR","destination":"Ho Chi Minh","price_per_person":24000},
        {"origin":"BLR","destination":"Bangkok","price_per_person":15000},
        {"origin":"BLR","destination":"Phuket","price_per_person":17000},
        {"origin":"BLR","destination":"Port Blair","price_per_person":8000},
        {"origin":"BLR","destination":"Kavaratti","price_per_person":12000},
        {"origin":"BLR","destination":"Colombo","price_per_person":9000}
    ]
    for f in flights:
        db.collection("flight_prices").document().set(f)

    # optional restaurant suggestions skeleton
    restaurants = [
        {"place_id": None, "country_id":"VN","name":"Pho 10","city":"Hanoi","avg_cost_per_person":250},
        {"place_id": None, "country_id":"TH","name":"Street Eats Bangkok","city":"Bangkok","avg_cost_per_person":300},
        {"place_id": None, "country_id":"AND","name":"Seafood Shack","city":"Port Blair","avg_cost_per_person":350}
    ]
    for r in restaurants:
        db.collection("restaurants").document().set(r)

    print("Seed complete.")

if __name__ == "__main__":
    seed()
