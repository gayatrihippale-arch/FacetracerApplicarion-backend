import re
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any

from app.database import get_db
from app.models.missing_person import MissingPerson

router = APIRouter(prefix="/ai", tags=["AI Assistant"])

class ChatRequest(BaseModel):
    message: str
    is_voice: Optional[bool] = False

class ChatResponse(BaseModel):
    reply: str
    action: Optional[str] = None
    cases: List[Dict[str, Any]] = []

def detect_language(query: str) -> str:
    """Detects if query is in Marathi, Hindi, or default English."""
    marathi_keywords = [
        "आहे", "आहेत", "शोध", "सापडला", "पोलीस", "माहिती", "किती", 
        "पुण्यात", "मुंबईत", "नाशिकमध्ये", "नाव", "प्राधान्य", "मदत",
        "करा", "दाखवा", "केसेस", "तपशील"
    ]
    hindi_keywords = [
        "है", "हैं", "खोज", "मिला", "कितने", "नाम", "मदद", "दिखाओ",
        "केस", "पता", "पुणे", "मुंबई", "नाशिक"
    ]
    
    query_lower = query.lower()
    
    # Check Marathi first
    for kw in marathi_keywords:
        if kw in query_lower:
            return "mr"
            
    # Check Hindi
    for kw in hindi_keywords:
        if kw in query_lower:
            # Avoid mistaking common words like "pune" if it's purely English context,
            # but let's check other indicators.
            # If query has 'है' or 'कितने' or 'खोज', definitely Hindi
            if any(h_indicator in query_lower for h_indicator in ["है", "हैं", "कितने", "खोज", "दिखाओ"]):
                return "hi"
                
    return "en"

@router.post("/chat", response_model=ChatResponse)
def handle_ai_chat(request: ChatRequest, db: Session = Depends(get_db)):
    raw_message = request.message.strip()
    query = raw_message.lower()
    
    lang = detect_language(raw_message)
    
    # Fetch all registered missing persons from database for flexible matching
    all_persons = db.query(MissingPerson).all()
    
    # Helper to serialize database model
    def serialize_person(c: MissingPerson) -> Dict[str, Any]:
        return {
            "id": c.id, 
            "name": c.name, 
            "age": c.age, 
            "gender": c.gender,
            "location": c.last_seen_location, 
            "priority": c.priority or "Medium",
            "risk_score": c.risk_score or 50, 
            "image_url": c.image_url or "",
            "status": c.status or "Active"
        }

    # 1. STATISTICS / COUNT QUERY
    is_stats_query = any(w in query for w in [
        "how many", "total", "count", "statistics", "summary", 
        "किती", "संख्या", "एकूण", "कितने", "कुल", "आकडेवारी"
    ])
    
    if is_stats_query:
        total = len(all_persons)
        active = sum(1 for p in all_persons if (p.status or "Active").lower() == "active")
        high_prio = sum(1 for p in all_persons if (p.priority or "Medium").lower() == "high")
        
        if lang == "mr":
            reply = (
                f"👮 **फेसट्रेसर AI सारांश:**\n\n"
                f"• एकूण नोंदणीकृत केसेस: **{total}**\n"
                f"• सक्रिय तपास सुरू: **{active}**\n"
                f"• उच्च प्राधान्य केसेस: **{high_prio}**"
            )
        elif lang == "hi":
            reply = (
                f"👮 **फेसट्रेसर AI सारांश:**\n\n"
                f"• कुल पंजीकृत मामले: **{total}**\n"
                f"• सक्रिय जांच मामले: **{active}**\n"
                f"• उच्च प्राथमिकता वाले मामले: **{high_prio}**"
            )
        else:
            reply = (
                f"👮 **FaceTracer AI Summary:**\n\n"
                f"• Total Registered Cases: **{total}**\n"
                f"• Active Investigations: **{active}**\n"
                f"• High Priority Cases: **{high_prio}**"
            )
        return ChatResponse(reply=reply, action="STATS")

    # 2. PRIORITY / URGENCY QUERY
    is_priority_query = any(w in query for w in [
        "high priority", "urgent", "emergency", "high risk",
        "उच्च प्राधान्य", "तातडीचे", "महत्वाचे",
        "उच्च प्राथमिकता", "महत्वपूर्ण", "आपातकालीन"
    ])
    
    if is_priority_query:
        high_cases = [p for p in all_persons if (p.priority or "Medium").lower() == "high"]
        cases_list = [serialize_person(c) for c in high_cases]
        
        if lang == "mr":
            reply = f"🚨 त्वरित पोलीस लक्ष देण्याची आवश्यकता असलेल्या एकूण **{len(cases_list)}** उच्च प्राधान्य केसेस सापडल्या आहेत."
        elif lang == "hi":
            reply = f"🚨 तत्काल पुलिस ध्यान देने की आवश्यकता वाले कुल **{len(cases_list)}** उच्च प्राथमिकता वाले मामले मिले हैं।"
        else:
            reply = f"🚨 Found **{len(cases_list)}** High Priority missing person cases requiring immediate officer attention."
            
        return ChatResponse(reply=reply, action="SHOW_CASES", cases=cases_list)

    # 3. LOCATION / CITY QUERY
    # Extract city name dynamically from known cities or input keywords
    cities = ["pune", "mumbai", "nashik", "thane", "nagpur", "nanded", "chinchwad", "hadapsar", "kothrud", "swargate", "shivajinagar"]
    matched_city = None
    
    # Handle language variants
    city_map = {
        "पुणे": "pune", "पुण्यात": "pune",
        "मुंबई": "mumbai", "मुंबईत": "mumbai",
        "नाशिक": "nashik", "नाशिकमध्ये": "nashik",
        "नांदेड": "nanded", "नांदेडमध्ये": "nanded",
        "ठाणे": "thane", "ठाण्यात": "thane",
    }
    
    for word, eng_city in city_map.items():
        if word in query:
            matched_city = eng_city
            break
            
    if not matched_city:
        for c_name in cities:
            if c_name in query:
                matched_city = c_name
                break
                
    if matched_city:
        city_cases = [
            p for p in all_persons 
            if matched_city in (p.city or "").lower() or matched_city in (p.last_seen_location or "").lower()
        ]
        cases_list = [serialize_person(c) for c in city_cases]
        display_city = matched_city.capitalize()
        
        if lang == "mr":
            reply = f"📍 **{display_city}** कार्यक्षेत्रात एकूण **{len(cases_list)}** केसेस नोंदणीकृत आहेत."
        elif lang == "hi":
            reply = f"📍 **{display_city}** अधिकार क्षेत्र में कुल **{len(cases_list)}** मामले पंजीकृत हैं।"
        else:
            reply = f"📍 Found **{len(cases_list)}** cases registered around the **{display_city}** jurisdiction area."
            
        return ChatResponse(reply=reply, action="SHOW_CASES", cases=cases_list)

    # 4. NAME SEARCH QUERY
    # We clean query of search verbs to identify potential target names
    noise_words = [
        "search", "find", "named", "name", "for", "person", "case", "show", "is", "where",
        "शोध", "सापडला", "नाव", "माहिती", "कोठे", "दाखवा", "पत्ता",
        "खोज", "नाम", "पता", "दिखाओ", "कहाँ"
    ]
    
    # Try to extract name via patterns: "named <name>" or "find <name>"
    target_name = ""
    words = query.split()
    for i, w in enumerate(words):
        if w in ["named", "name", "नाव", "नाम", "find", "खोज", "शोध"] and i + 1 < len(words):
            # Take the rest of the words as the name (helps with multi-word names like "Rahul Sharma")
            target_name = " ".join(words[i+1:])
            break
            
    if not target_name:
        # Fallback: remove noise words and check if remaining word matches any name in DB
        cleaned_words = [w for w in words if w not in noise_words]
        if cleaned_words:
            # Join remaining words as the target name candidate
            target_name = " ".join(cleaned_words)
            
    if target_name:
        # Perform partial case-insensitive matching
        matched_cases = [
            p for p in all_persons 
            if target_name in p.name.lower() or any(part in p.name.lower() for part in target_name.split())
        ]
        
        if matched_cases:
            cases_list = [serialize_person(c) for c in matched_cases]
            if lang == "mr":
                reply = f"🔍 मला **'{target_name}'** शी जुळणारे **{len(cases_list)}** - केस रेकॉर्ड सापडले आहेत."
            elif lang == "hi":
                reply = f"🔍 मुझे **'{target_name}'** से मेल खाते **{len(cases_list)}** केस रिकॉर्ड मिले हैं।"
            else:
                reply = f"🔍 Found **{len(cases_list)}** matching case records for **'{target_name}'**."
            return ChatResponse(reply=reply, action="SHOW_CASES", cases=cases_list)
        else:
            if lang == "mr":
                reply = f"⚠️ मला डेटाबेसमध्ये **'{target_name}'** शी जुळणारी कोणतीही केस सापडली नाही. कृपया नाव तपासा किंवा नवीन केस नोंदवा."
            elif lang == "hi":
                reply = f"⚠️ मुझे डेटाबेस में **'{target_name}'** से मेल खाता कोई मामला नहीं मिला। कृपया नाम जांचें या नया मामला दर्ज करें।"
            else:
                reply = f"⚠️ No missing person cases found matching query **'{target_name}'** in the database. You can register a new case or upload a face scan."
            return ChatResponse(reply=reply, action="NO_MATCH")

    # 5. GENERAL GREETINGS / HELP
    if lang == "mr":
        reply = (
            "🤖 **नमस्कार ऑफिसर! मी तुमचा इंटेलिजंट पोलीस AI सहाय्यक आहे.**\n\n"
            "तुम्ही मला खालीलप्रमाणे प्रश्न विचारू शकता:\n"
            "• \"Rahul नावाच्या व्यक्तीला शोधा\"\n"
            "• \"एकूण किती सक्रिय केसेस आहेत?\"\n"
            "• \"उच्च प्राधान्य (High Priority) केसेस दाखवा\"\n"
            "• \"पुण्यातील केसेस दाखवा\""
        )
        action = "HELP"
    elif lang == "hi":
        reply = (
            "🤖 **नमस्ते ऑफिसर! मैं आपका इंटेलिजेंट पुलिस AI सहायक हूँ।**\n\n"
            "आप मुझसे निम्नलिखित प्रश्न पूछ सकते हैं:\n"
            "• \"Rahul नाम के व्यक्ति को खोजें\"\n"
            "• \"कुल कितने सक्रिय मामले हैं?\"\n"
            "• \"उच्च प्राथमिकता (High Priority) वाले मामले दिखाओ\"\n"
            "• \"पुणे के मामले दिखाओ\""
        )
        action = "HELP"
    else:
        reply = (
            "🤖 **Hello Officer! I am your Intelligent FaceTracer AI Assistant.**\n\n"
            "You can query the database by typing or speaking:\n"
            "• \"Search missing person named Rahul\"\n"
            "• \"How many active cases?\"\n"
            "• \"Show high priority cases\"\n"
            "• \"Cases in Pune\""
        )
        action = "HELP"
        
    return ChatResponse(reply=reply, action=action)
