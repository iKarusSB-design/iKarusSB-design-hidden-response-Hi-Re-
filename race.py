import random
import time
import string
import queue_manager
import winners
from linear import linear_search

RACE_SECONDS = 10   
participants = []
dummy_names = []     

room = {
    "code": None,       
    "host": None,      
    "phase": "none",    
    "started_at": 0,    
    "pending": None,    
    "message": "",      
}

def create_room(host_name):
    code = ""
    for i in range(5):
        code += random.choice(string.ascii_uppercase + string.digits)
    room["code"] = code
    room["host"] = host_name
    room["phase"] = "lobby"
    room["pending"] = None
    room["message"] = ""
    participants.clear()
    dummy_names.clear()
    queue_manager.clear_queue()
    winners.clear_winners()
    return code

def move_queue_to_race():
    while len(queue_manager.waiting_queue) > 0:
        participants.append(queue_manager.dequeue())

def pick_winner():
    best_index = 0
    best_distance = -1
    for i in range(len(participants)):
        distance = random.uniform(30, 70)
        if distance > best_distance:
            best_distance = distance
            best_index = i
    return participants[best_index]

def add_dummy():
    number = len(dummy_names) + 1
    name = "Jojo" + str(number)
    while (linear_search(queue_manager.waiting_queue, name) != -1
           or linear_search(participants, name) != -1
           or linear_search(winners.winners, name) != -1):
        number += 1
        name = "Jojo" + str(number)
    dummy_names.append(name)
    queue_manager.enqueue(name)
    return name

def start_race():
    move_queue_to_race()
    if len(participants) < 2:
        return False
    room["pending"] = pick_winner()      
    room["phase"] = "racing"
    room["started_at"] = time.time()
    room["message"] = ""
    return True

def update_phase():
    if room["phase"] == "racing" and time.time() - room["started_at"] >= RACE_SECONDS:
        room["phase"] = "deciding"
        if linear_search(dummy_names, room["pending"]) != -1:
            winner_decides(random.choice([True, False]))

def winner_decides(wants_to_win):
    name = room["pending"]
    if wants_to_win:
        participants.remove(name)
        winners.add_winner(name)
        room["message"] = name + " is the winner!"
    else:
        room["message"] = "The winner chose to go back to the race. They can win later!"
    room["pending"] = None
    room["phase"] = "result"

def next_round():
    room["phase"] = "lobby"
    room["message"] = ""
