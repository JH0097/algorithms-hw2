DIGITS = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode(number):
    if type(number) is not int or number < 0:
        raise ValueError("expected a nonnegative integer")
    if number == 0:
        return "0"
    digits = []
    while number:
        number, remainder = divmod(number, 62)
        digits.append(DIGITS[remainder])
    return "".join(reversed(digits))


def decode(code):
    if not isinstance(code, str) or not code:
        raise ValueError("expected a base62 string")
    total = 0
    for char in code:
        total = total * 62 + DIGITS.index(char)
    return total
