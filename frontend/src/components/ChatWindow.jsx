import React, {useEffect, useState} from "react";
import { apiStart, apiGenerate, apiCountries, apiPlaces } from "../api";
import MapCard from "./MapCard";

export default function ChatWindow({onResult}){
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [state, setState] = useState({
    country: "", start_date: "", days: 3, people:1, budget: null, hotel_type: "mid", origin_code: "BLR"
  });
  const [countries, setCountries] = useState([]);
  const [places, setPlaces] = useState({}); // cached by country
  const [selections, setSelections] = useState({}); // day1: [placeIds]
  const [sessionId, setSessionId] = useState(null);

  useEffect(()=> {
    apiCountries().then(setCountries).catch(()=>setCountries([]));
  },[]);

  const push = (sender, text) => setMessages(m=>[...m, {sender, text}]);

  const parseAndStart = async (text) => {
    push("user", text);
    // naive parse similar to earlier versions
    const lower = text.toLowerCase();
    const countryObj = countries.find(c=> lower.includes(c.name.toLowerCase()));
    const daysMatch = text.match(/(\d+)\s*days?/i);
    const peopleMatch = text.match(/(\d+)\s*people?/i);
    const startMatch = text.match(/start\s*([0-9]{4}-[0-9]{2}-[0-9]{2})/i);
    const budgetMatch = text.match(/budget\s*(\d+)/i);
    const newState = {...state};
    if(countryObj) newState.country = countryObj.id;
    if(daysMatch) newState.days = Number(daysMatch[1]);
    if(peopleMatch) newState.people = Number(peopleMatch[1]);
    if(startMatch) newState.start_date = startMatch[1];
    if(budgetMatch) newState.budget = Number(budgetMatch[1]);
    setState(newState);
    // If we have minimal info
    if(newState.country && newState.days && newState.people && newState.start_date){
      push("bot","Got your basics. Preparing day slots — pick places per day below or type more in chat.");
      const res = await apiStart({
        country_code: newState.country, start_date: newState.start_date, days: newState.days,
        people: newState.people, budget: newState.budget, hotel_type: newState.hotel_type, origin_code: newState.origin_code
      });
      setSessionId(res.session_id);
      // prepare empty selections
      const sels = {};
      for(let i=1;i<=newState.days;i++) sels[`day${i}`] = [];
      setSelections(sels);
      // load places for country
      const pl = await apiPlaces(newState.country);
      setPlaces(prev=>({...prev, [newState.country]: pl}));
    } else {
      push("bot","Please give: Country, days, people, start date. Example: 'Vietnam, 4 days, 2 people, start 2025-12-10'");
    }
  }

  const handleSend = async () => {
    if(!input.trim()) return;
    await parseAndStart(input.trim());
    setInput("");
  }

  const togglePlace = (dayKey, placeId) => {
    setSelections(prev=>{
      const cur = new Set(prev[dayKey] || []);
      if(cur.has(placeId)) cur.delete(placeId); else cur.add(placeId);
      return {...prev, [dayKey]: Array.from(cur)};
    });
  }

  const startTrip = async () => {
    const payload = {
      country_code: state.country, start_date: state.start_date, days: state.days,
      people: state.people, budget: state.budget, hotel_type: state.hotel_type, origin_code: state.origin_code
    };
    const res = await apiStart(payload);
    setSessionId(res.session_id);
    const sels = {};
    for(let i=1;i<=state.days;i++) sels[`day${i}`] = [];
    setSelections(sels);
    const pl = await apiPlaces(state.country);
    setPlaces(prev=>({...prev, [state.country]: pl}));
    push("bot","Session started — pick places per day from below.");
  }

  const generate = async () => {
    if(!sessionId){
      await startTrip();
    }
    push("bot","Generating itinerary... please wait");
    const payload = {
      session_id: sessionId,
      country_code: state.country,
      start_date: state.start_date,
      days: state.days,
      people: state.people,
      hotel_type: state.hotel_type,
      selections: selections,
      origin_code: state.origin_code
    };
    const res = await apiGenerate(payload);
    if(res?.result){
      push("bot","Itinerary ready — showing below.");
      onResult(res.result);
    } else {
      push("bot","Failed to generate itinerary.");
    }
  }

  return <div>
    <div className="chat app-card">
      {messages.map((m,i)=> <div key={i} className={`message ${m.sender==='user'?'user':''}`}>
        <div className={`bubble ${m.sender==='user'?'user':'bot'}`}>{m.text}</div>
      </div>)}
    </div>

    <div className="controls">
      <input className="input" placeholder="Type: Vietnam, 4 days, 2 people, start 2025-12-10, budget 50000" value={input} onChange={e=>setInput(e.target.value)} onKeyDown={e=>{ if(e.key==='Enter') handleSend(); }} />
      <button className="btn" onClick={handleSend}>Send</button>
    </div>

    <div style={{marginTop:12}} className="app-card">
      <div className="row">
        <label className="tag">Country
          <select value={state.country} onChange={async e=>{ const v=e.target.value; setState(s=>({...s,country:v})); if(v) { const pl=await apiPlaces(v); setPlaces(prev=>({...prev,[v]:pl})); } }}>
            <option value="">--select--</option>
            {countries.map(c=> <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </label>

        <label className="tag">Start date
          <input type="date" value={state.start_date} onChange={e=>setState(s=>({...s,start_date:e.target.value}))} />
        </label>

        <label className="tag">Days
          <input type="number" min={1} value={state.days} onChange={e=>setState(s=>({...s,days:Number(e.target.value)}))} />
        </label>

        <label className="tag">People
          <input type="number" min={1} value={state.people} onChange={e=>setState(s=>({...s,people:Number(e.target.value)}))} />
        </label>

        <label className="tag">Budget
          <input type="number" value={state.budget||''} onChange={e=>setState(s=>({...s,budget:Number(e.target.value)}))} />
        </label>

        <label className="tag">Hotel type
          <select value={state.hotel_type} onChange={e=>setState(s=>({...s,hotel_type:e.target.value}))}>
            <option value="hostel">Hostel / Zostel</option>
            <option value="budget">Budget (1-2 star)</option>
            <option value="mid">Mid-range (3 star)</option>
            <option value="premium">Premium (4 star)</option>
            <option value="luxury">Luxury (5 star)</option>
          </select>
        </label>

        <label className="tag">Origin code
          <input value={state.origin_code} onChange={e=>setState(s=>({...s,origin_code:e.target.value}))} />
        </label>

        <button className="btn" onClick={startTrip}>Start Trip</button>
      </div>

      {/* Day selectors */}
      {state.country && places[state.country] && Object.keys(selections).length>0 && <div style={{marginTop:12}}>
        <h4>Pick places per day</h4>
        {Array.from({length: state.days}).map((_,i)=>{
          const dayKey = `day${i+1}`;
          return <div key={dayKey} className="day-card">
            <strong>{dayKey} — {(new Date(new Date(state.start_date).getTime() + i*24*3600*1000)).toISOString().slice(0,10)}</strong>
            <div style={{marginTop:8}}>
              {places[state.country].map(p=> <button key={p.id} onClick={()=>togglePlace(dayKey, p.id)} className={`place-btn ${selections[dayKey]?.includes(p.id)?'active':''}`}>{p.name} {p.entry_fee? `— ₹${p.entry_fee}` : ''}</button>)}
            </div>
            {/* Map previews for selected places */}
            <div style={{marginTop:10}}>
              {(selections[dayKey]||[]).map(pid=>{
                const pd = places[state.country].find(x=>x.id===pid);
                return <div key={pid} style={{marginTop:8}}><MapCard placeName={pd.name} cityName={pd.city} entryFee={pd.entry_fee} hotelHint={state.hotel_type} /></div>
              })}
            </div>
          </div>
        })}
        <div style={{marginTop:10}}>
          <button className="btn" onClick={generate}>Generate Itinerary</button>
        </div>
      </div>}
    </div>
  </div>
}
