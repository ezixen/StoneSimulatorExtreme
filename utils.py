import json
import os
import logging
import tempfile

logging.basicConfig(level=logging.ERROR, format='%(asctime)s - %(levelname)s - %(message)s')

def load_scores_for_stone_and_map(stone_type, map_type):
    filename = os.path.join(os.path.dirname(__file__), f"scores_{stone_type}_{map_type}.json")
    try:
        with open(filename, 'r') as file:
            data = json.load(file)
            if not isinstance(data, list):
                logging.warning(f"Data in {filename} is not a list. Attempting to recover.")
                return []
            return data
    except FileNotFoundError:
        logging.error(f"File not found: {filename}")
        return []
    except json.JSONDecodeError:
        logging.error(f"Error decoding JSON from {filename}")
        return []

def save_scores_for_stone_and_map(stone_type, map_type, scores):
    basepath = os.path.dirname(__file__)
    filename = os.path.join(basepath, f"scores_{stone_type}_{map_type}.json") 
    
    temp_fd, temp_path = tempfile.mkstemp(dir=basepath)
    
    try:
        with os.fdopen(temp_fd, 'w') as temp_file:
            json.dump(scores, temp_file, indent=4)
        os.replace(temp_path, filename)
    except IOError as e:
        logging.error(f"IO error while saving scores to {filename}: {e}")
        if os.path.exists(temp_path):
            os.remove(temp_path)