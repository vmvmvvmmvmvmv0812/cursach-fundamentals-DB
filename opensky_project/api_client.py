import requests
from typing import List, Dict, Any, Optional

class APIClient:


    @staticmethod
    def get_country_bounding_box(country_name: str) -> Optional[List[float]]:

        url = "https://nominatim.openstreetmap.org/search"
        params = {
            "country": country_name,
            "format": "json",
            "limit": 1
        }
        headers = {"User-Agent": "AeroplanesTrackerProject/1.0"}
        
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()

        if not data:
            print(f"Страна {country_name} не найдена.")
            return None
        
        bbox = data[0].get("boundingbox")
        return [float(coord) for coord in bbox]

    @staticmethod
    def get_aeroplanes_in_area(lat_min: float, lat_max: float, lon_min: float, lon_max: float) -> List[List[Any]]:

        url = "https://opensky-network.org/api/states/all"
        params = {
            "lamin": lat_min,
            "lomin": lon_min,
            "lamax": lat_max,
            "lomax": lon_max
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        return data.get("states", [])
