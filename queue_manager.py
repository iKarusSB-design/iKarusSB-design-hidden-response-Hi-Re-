waiting_queue = []

def enqueue(name):
    waiting_queue.append(name)  
def dequeue():
    if len(waiting_queue) == 0:
        return None
    return waiting_queue.pop(0)
def clear_queue():
    waiting_queue.clear()
