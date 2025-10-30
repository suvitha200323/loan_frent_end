
import requests
from decimal import Decimal
from datetime import date, datetime

def get(BASE_URL, endpoint):
    url = f"{BASE_URL}{endpoint}"
    response = requests.get(url)
    return response



def clean_data(data):
    clean = {}
    for key, value in data.items():
        if isinstance(value, Decimal):
            clean[key] = float(value)
        elif isinstance(value, (date, datetime)):
            clean[key] = value.isoformat()
        else:
            clean[key] = value
    return clean


def create(BASE_URL, endpoint, data):
    url = f"{BASE_URL}{endpoint}"
    data = clean_data(data) 
    print("POST URL:", url)
    print("POST DATA:", data)
    response = requests.post(url, json=data)
    return response


def fetch_particular_data(BASE_URL, endpoint):
    url = f"{BASE_URL}{endpoint}"
    response = requests.get(url)  
    return response


def update(BASE_URL, endpoint, data):
    url = f"{BASE_URL}{endpoint}"
    data = clean_data(data)  # ✅ convert before sending
    response = requests.put(url, json=data)
    print(response.status_code)
    print(response.text)
    return response


def delete(BASE_URL, endpoint):
    url = f"{BASE_URL}{endpoint}"
    response = requests.delete(url)
    return response
