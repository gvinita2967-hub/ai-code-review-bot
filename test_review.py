
def calculate_average(numbers):
    total = sum(numbers)
    return total / len(numbers)


def get_user_name(user):
    return user["name"]


# Test cases
print(calculate_average([10, 20, 30]))
print(calculate_average([]))
print(get_user_name({}))
