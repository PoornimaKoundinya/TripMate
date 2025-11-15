import React from "react";

/**
 * MapCard shows an embedded Google Map for a place.
 * Requires GOOGLE_MAPS_API_KEY set in frontend environment (VITE_GOOGLE_MAPS_API_KEY).
 * Uses Google Maps Embed API (simple).
 */
export default function MapCard({ placeName, cityName, entryFee, hotelHint }){
  const key = import.meta.env.VITE_GOOGLE_MAPS_API_KEY || "";
  const q = encodeURIComponent(`${placeName}, ${cityName}`);
  const src = key ? `https://www.google.com/maps/embed/v1/place?key=${key}&q=${q}` : `https://www.google.com/maps?q=${q}&output=embed`;
  return (
    <div className="map-card">
      <iframe
        title={`${placeName} map`}
        src={src}
        width="100%"
        height="260"
        style={{border:0}}
        loading="lazy"
      ></iframe>
      <div className="map-meta">
        <div>
          <div style={{fontWeight:600}}>{placeName}</div>
          <div className="small">{cityName} · Entry ₹{entryFee || 0}</div>
        </div>
        <div style={{textAlign:"right"}}>
          <div className="small">Hotels: {hotelHint}</div>
        </div>
      </div>
    </div>
  )
}
