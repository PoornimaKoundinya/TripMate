import React from "react";

export default function ItineraryView({result}){
  if(!result) return null;
  const r = result;
  return <div>
    <h2>Itinerary — Total: ₹{r.total_price} {r.currency}</h2>
    {r.itinerary.map(day=> <div key={day.day} className="app-card itin-item">
      <h3>Day {day.day} — {day.date} — {day.city || 'Unknown'}</h3>
      <ul>
        {day.items.map(it=> <li key={it.place_id}>{it.name} ({it.type}) — Cost: ₹{it.cost}</li>)}
      </ul>
      {day.travel && day.travel.length>0 && <div>
        <strong>Travel:</strong>
        <ul>{day.travel.map((t,i)=> <li key={i}>{t.from} → {t.to} — {t.distance_km} km — {t.time_hr} hr</li>)}</ul>
      </div>}
      {day.hotel && <div><strong>Hotel:</strong> ₹{day.hotel.nightly}/night × {day.hotel.nights} nights = ₹{day.hotel.cost}</div>}
    </div>)}
  </div>
}
