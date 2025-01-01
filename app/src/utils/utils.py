import re
import yaml
from typing import Dict
# Dictionary to convert digits to words for numbers 0-9
digit_to_word = {
    '0': 'zero',
    '1': 'one',
    '2': 'two',
    '3': 'three',
    '4': 'four',
    '5': 'five',
    '6': 'six',
    '7': 'seven',
    '8': 'eight',
    '9': 'nine'
}

def process_model_name(key):
    # Replace digits with corresponding words
    return ''.join(digit_to_word[char] if char.isdigit() else char for char in key).replace("-" , "_").replace(".","").upper()


def yaml_read_file(file_path : str ) -> Dict[str , Dict[str , str]] :
    with open(file_path, 'r') as file:
        content = yaml.safe_load(file)
    return content