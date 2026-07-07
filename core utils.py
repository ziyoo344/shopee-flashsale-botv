# -*- coding: utf-8 -*-

import json
import logging
import os

def load_config(path):
    with open(path, 'r') as f:
        return json.load(f)
        
def setup_logging(log_file):
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

def save_session(filepath, data):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=4)

def load_session(filepath):
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except:
        return None