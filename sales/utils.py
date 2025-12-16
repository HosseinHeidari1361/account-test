import random
import string

def random_code(length=5):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))
