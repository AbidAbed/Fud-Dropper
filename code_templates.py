import random
import string
from typing import Tuple

# Collection of harmless code templates for bloating with advanced obfuscation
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
    return matrix''',
    
    # Control flow obfuscation templates
    '''
def {name}():
    """
    {docstring}
    """
    state = 0
    result = None
    while True:
        if state == 0:
            result = {initial_value}
            state = {next_state1}
        elif state == {next_state1}:
            result = result * {multiplier}
            state = {next_state2}
        elif state == {next_state2}:
            result = result + {offset}
            state = -1
        else:
            break
    return result''',
    
    # Stack string builder
    '''
def {name}():
    """
    {docstring}
    """
    s = []
    s.append(chr({char1}))
    s.append(chr({char2}))
    s.append(chr({char3}))
    s.append(chr({char4}))
    return ''.join(s)''',
    
    # Fake cryptographic operations
    '''
def {name}():
    """
    {docstring}
    """
    key = [{key_bytes}]
    data = [{data_bytes}]
    result = []
    for i, b in enumerate(data):
        result.append(b ^ key[i % len(key)])
    return bytes(result)''',
    
    # Opaque predicates
    '''
def {name}():
    """
    {docstring}
    """
    x = {random_val}
    # Always true: x^2 >= 0
    if x * x >= 0:
        result = {true_path}
    else:
        result = {false_path}
    # Always false: x^2 + 1 == 0 for real x
    if x * x + 1 == 0:
        return None
    return result'''
]

DOCSTRING_TEMPLATES = [
    "Utility function for data processing",
    "Helper method for string manipulation",
    "Mathematical computation handler",
    "Data structure implementation",
    "Algorithm implementation for sorting",
    "Optimization function for performance",
    "Configuration parser and validator",
    "Resource management utility",
    "Network protocol handler",
    "Certificate validation routine",
    "Cryptographic key derivation function",
    "Memory allocation optimizer",
    "Thread synchronization primitive",
    "Database connection pooling manager",
    "Cache invalidation strategy",
    "Load balancing algorithm"
]

VARIABLE_NAMES = [
    "processor", "handler", "manager", "controller",
    "validator", "parser", "analyzer", "optimizer",
    "calculator", "formatter", "transformer", "dispatcher",
    "authenticator", "encryptor", "decryptor", "serializer",
    "deserializer", "compressor", "decompressor", "hasher"
]

def generate_random_name():
    prefix = random.choice([
        "process", "handle", "manage", "control",
        "validate", "parse", "analyze", "optimize",
        "encrypt", "decrypt", "serialize", "compress"
    ])
    suffix = random.choice([
        "Data", "Input", "Output", "Stream",
        "Buffer", "Queue", "Stack", "Array",
        "Key", "Hash", "Token", "Session"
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

def generate_stack_string(text: str) -> str:
    """Generate stack string construction code"""
    chars = [str(ord(c)) for c in text]
    return ', '.join(chars)

def generate_xor_key(length: int = 16) -> str:
    """Generate random XOR key bytes"""
    return ', '.join(str(random.randint(0, 255)) for _ in range(length))

def generate_control_flow_states(count: int = 5) -> dict:
    """Generate random state machine transitions"""
    states = random.sample(range(1, 100), count)
    return {
        'initial_value': random.randint(1, 1000),
        'next_state1': states[0],
        'next_state2': states[1],
        'multiplier': random.randint(2, 10),
        'offset': random.randint(1, 100)
    }

def generate_opaque_predicate_values() -> dict:
    """Generate values for opaque predicates"""
    return {
        'random_val': random.randint(-100, 100),
        'true_path': random.randint(1, 1000),
        'false_path': random.randint(1, 1000)
    }

def encrypt_string_at_compile_time(text: str, key: int = None) -> Tuple[str, int]:
    """
    Encrypt a string at compile time with XOR
    Returns (encrypted_bytes, key)
    """
    if key is None:
        key = random.randint(1, 255)
    
    encrypted = [ord(c) ^ key for c in text]
    return ', '.join(str(b) for b in encrypted), key

def generate_junk_code_block(complexity: int = 5) -> str:
    """Generate a block of junk code for padding"""
    junk = []
    for _ in range(complexity):
        template = random.choice(FUNCTION_TEMPLATES)
        params = {
            'name': generate_random_name(),
            'docstring': random.choice(DOCSTRING_TEMPLATES),
            'loop_count': random.randint(10, 100),
            'multiplier': random.randint(2, 10),
            'text': generate_random_text(20),
            'shift': random.randint(1, 10),
            'data': generate_random_numbers(10),
            'matrix': generate_matrix(),
            'initial_value': random.randint(1, 100),
            'next_state1': random.randint(1, 50),
            'next_state2': random.randint(51, 100),
            'offset': random.randint(1, 50),
            'char1': random.randint(65, 90),
            'char2': random.randint(65, 90),
            'char3': random.randint(65, 90),
            'char4': random.randint(65, 90),
            'key_bytes': generate_xor_key(8),
            'data_bytes': generate_random_numbers(16),
            'random_val': random.randint(1, 100),
            'true_path': random.randint(1, 100),
            'false_path': random.randint(1, 100)
        }
        junk.append(template.format(**params))
    
    return '\n\n'.join(junk)