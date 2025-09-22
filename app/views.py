from django.shortcuts import render
from django.utils.dateparse import parse_time
from datetime import datetime 
from .forms import UploadJsonForm
import json
# Create your views here.

#hardcoded employee data
room_rules = {
    "ServerRoom":{'min_level':2,'open_time':'09:00','close_time':'11:00','cooldown_min':15},
    "Vault":{'min_level':3,'open_time':'09:00','close_time':'10:00','cooldown_min':30},
    "R&D Lab":{'min_level':1,'open_time':'08:00','close_time':'12:00','cooldown_min':10}
}


def to_minute(strtime):
    t = datetime.strptime(strtime,"%H:%M")
    return t.hour * 60 + t.minute

def simulate_func(request):
    results = None
    if request.method == "POST":
        form = UploadJsonForm(request.POST, request.FILES)
        if form.is_valid():
            data = json.load(request.FILES['file'])
            last_access = {}
            results = []

            for req in sorted(data, key=lambda r: to_minute(r["request_time"])):
                emp = req["id"]
                level = req["access_level"]
                room = req["room"]
                req_min = to_minute(req["request_time"])
                rules = room_rules[room]
                decision, explanation = None, ""


                # Step 1: Access level
                if level < rules["min_level"]:
                    decision = "Denied"
                    explanation = f"Employee level {level} < required {rules['min_level']}"
                    

               
                # Step 2: Room hours
                elif not (to_minute(rules["open_time"]) <= req_min < to_minute(rules["close_time"])):
                    decision = "Denied"
                    explanation = f"Room closed at {req['request_time']} (open {rules['open_time']}–{rules['close_time']})"
                    

                # Step 3: Cooldown
                elif (emp, room) in last_access:
                    diff = req_min - last_access[(emp, room)]
                    if diff < rules["cooldown_min"]:
                        decision = "Denied"
                        explanation = f"Cooldown not met ({diff} min < {rules['cooldown_min']} min)"
                       
                
                    else:
                        decision = "Granted"
                        explanation = "All requirements satisfied"
                        last_access[(emp, room)] = req_min
                else:
                    # Step 4: Grant
                    decision = "Granted"
                    explanation = "All requirements satisfied"
                    last_access[(emp, room)] = req_min

                results.append({
                    "id": emp,
                    "time": req["request_time"],
                    "room": room,
                    "decision": decision,
                    "explanation": explanation
                })
    else:
        form = UploadJsonForm()

    return render(request, "Simulate_access.html", {"form": form, "results": results})