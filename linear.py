def linear_search(items, name):
    for i in range(len(items)):
        if items[i].lower() == name.lower():
            return i
    return -1
