import React, {useState} from "react";
import ChatWindow from "./components/ChatWindow";
import ItineraryView from "./components/ItineraryView";

export default function App(){
  const [itinerary, setItinerary] = useState(null);
  return <div className="container">
    <div className="header">
      <div style={{flex:1}}>
        <h1 style={{margin:0}}>TripTailor — Chat + Itinerary</h1>
        <div className="small">Type natural phrases or use the form. Maps preview included for each selected place.</div>
      </div>
    </div>

    <div className="app-card">
      <ChatWindow onResult={(res)=>setItinerary(res)} />
    </div>

    {itinerary && <div className="app-card">
      <ItineraryView result={itinerary} />
    </div>}
  </div>
}
