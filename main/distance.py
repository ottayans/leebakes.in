from geopy.geocoders import Nominatim
from geopy.distance import geodesic

class IndianPostalCodeDistance:
    def __init__(self):
        self.geolocator = Nominatim(user_agent="geoapiExercises")

    def get_coordinates_from_pincode(self, pincode):
        location = self.geolocator.geocode(f'{pincode}' + ", India")
        if location:
            return location.latitude, location.longitude
        else:
            return None

    def calculate_distance(self, pincode1, pincode2):
        coords1 = self.get_coordinates_from_pincode(pincode1)
        coords2 = self.get_coordinates_from_pincode(pincode2)

        if coords1 and coords2:
            distance = geodesic(coords1, coords2).kilometers
            return distance
        else:
            return None

# Example usage
def find_distance(pincode1, pincode2=682019):
    distance_calculator = IndianPostalCodeDistance()
    distance = distance_calculator.calculate_distance(pincode1, pincode2)
    
    if distance:
        print(f"The approximate distance between {pincode1} and {pincode2} is approximately {distance:.2f} kilometers.")
    else:
        print("Coordinates not found for one or both PIN codes.")

    return round(distance)

