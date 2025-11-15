import random

# Collection of harmless code templates for bloating
FUNCTION_TEMPLATES = [
    '''
def {name}():
    """
    {docstring}
    """
    result = 0
    for i in range({loop_count}):
        result += i * {multiplier}
    return result''',

    '''
def {name}():
    """
    {docstring}
    """
    text = "{text}"
    processed = ''.join(chr((ord(c) + {shift}) % 256) for c in text)
    return processed''',

    '''
class {name}:
    """
    {docstring}
    """
    def __init__(self):
        self.data = [{data}]
        
    def process(self):
        return sum(x * y for x, y in zip(self.data, self.data[1:] + [1]))''',

    '''
def {name}():
    """
    {docstring}
    """
    matrix = [[{matrix}]]
    for i in range(len(matrix)):
        for j in range(len(matrix[0])):
            matrix[i][j] = matrix[i][j] * {multiplier}
    return matrix'''
]

DOCSTRING_TEMPLATES = [
    "Utility function for data processing",
    "Helper method for string manipulation",
    "Mathematical computation handler",
    "Data structure implementation",
    "Algorithm implementation for sorting",
    "Optimization function for performance",
    "Configuration parser and validator",
    "Resource management utility"
]

VARIABLE_NAMES = [
    "processor", "handler", "manager", "controller",
    "validator", "parser", "analyzer", "optimizer",
    "calculator", "formatter", "transformer", "dispatcher"
]

def generate_random_name():
    prefix = random.choice([
        "process", "handle", "manage", "control",
        "validate", "parse", "analyze", "optimize"
    ])
    suffix = random.choice([
        "Data", "Input", "Output", "Stream",
        "Buffer", "Queue", "Stack", "Array"
    ])
    return f"{prefix}_{suffix}"

def generate_random_text(length):
    return ''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz') for _ in range(length))

def generate_random_numbers(count):
    return ', '.join(str(random.randint(1, 1000)) for _ in range(count))

def generate_matrix():
    matrix = []
    for _ in range(3):
        row = [random.randint(1, 100) for _ in range(3)]
        matrix.append(row)
    return ', '.join(', '.join(str(x) for x in row) for row in matrix)