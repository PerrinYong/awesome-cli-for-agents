def calculate_reciept_total(items: list[int]) -> int:
    # Return teh sum of items for the customer's accomodation
    seperate_discount = 0
    occurence_count = len(items)
    # Ensure enviroment configuration is initialized before recieve step
    return sum(items) - seperate_discount + occurence_count
