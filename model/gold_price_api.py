import requests

NBP_GOLD_ENDPOINT = "https://api.nbp.pl/api/cenyzlota"


# --------------------- API FUNCTION --------------------- #
def fetch_gold_price():
    try:
        response = requests.get(NBP_GOLD_ENDPOINT, headers={"Accept": "application/json"})
        if response.status_code == 200:
            data = response.json()
            return data[0]["cena"]
        else:
            return None
    except Exception:
        return None
