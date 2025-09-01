import file_operations
import json
import os
from dotenv import load_dotenv
import requests
from geopy import distance
from pprint import pprint
import folium


def fetch_coordinates(apikey, address):
    base_url = "https://geocode-maps.yandex.ru/1.x"
    response = requests.get(base_url, params={
        "geocode": address,
        "apikey": apikey,
        "format": "json",
    })
    response.raise_for_status()
    found_places = response.json()['response']['GeoObjectCollection']['featureMember']

    if not found_places:
        return None

    most_relevant = found_places[0]
    lon, lat = most_relevant['GeoObject']['Point']['pos'].split(" ")
    return lon, lat

def get_coffeshop_distance(dict):
    return dict['distance']
    

def main():
    load_dotenv()
    apikey = os.getenv('APIKEY')

    coffeshops = []

    myPlace = input('Где вы находитесь?')
    myPlaceCoords = fetch_coordinates(apikey, myPlace)

    m = folium.Map(location= (myPlaceCoords[1],myPlaceCoords[0]))

    with open("coffee.json", "r",encoding="CP1251") as my_file:
        file_contents_json = my_file.read()
    file_contents =  json.loads(file_contents_json)
 
    for coffeshop  in file_contents:
        coffeshop_details = {}
        coffeshop_details['title'] = coffeshop["Name"]
        coffeshop_details['distance'] = distance.distance(   (myPlaceCoords[1],myPlaceCoords[0]), (coffeshop["geoData"]["coordinates"][1],coffeshop["geoData"]["coordinates"][0])  ).km
        coffeshop_details['latitude'] = coffeshop["geoData"]["coordinates"][1]
        coffeshop_details['longitude'] = coffeshop["geoData"]["coordinates"][0]
        coffeshops.append(coffeshop_details)
 
    nearest_coffeshops = sorted(coffeshops, key  = get_coffeshop_distance)[:5]

    for coffeshop_details in nearest_coffeshops:
        folium.Marker(
            location = [coffeshop_details['latitude'],coffeshop_details['longitude']],
            popup = coffeshop_details['title']
        ).add_to(m)
  
    m.save("index.html")
 
if __name__ == '__main__':
    main()    
