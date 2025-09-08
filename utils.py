# utils.py
import json

def save_to_file(data, filename):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)  # Verileri JSON dosyasına yazma

def load_from_file(filename):
    with open(filename, 'r') as f:
        return json.load(f)  # JSON dosyasından veri okuma
