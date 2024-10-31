# Required Libraries
import openai
import os
import geopandas as gpd
from arcgis.gis import GIS
from arcgis.geocoding import geocode
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)

# OpenAI API key (stored securely in environment)
openai.api_key = os.getenv("OPENAI_API_KEY")

# ArcGIS login (stored securely in environment)
arcgis_username = os.getenv('ARCGIS_USERNAME')
arcgis_password = os.getenv('ARCGIS_PASSWORD')

# Initialize ArcGIS connection
try:
    gis = GIS("https://www.arcgis.com", arcgis_username, arcgis_password)
    logging.info("ArcGIS login successful.")
except Exception as e:
    logging.error(f"Error logging into ArcGIS: {e}")

# Function to load GeoJSON files as GeoDataFrame (#Note:If there are issues try using it through QGIS)
def load_geojson(geojson_path):
    try:
        gdf = gpd.read_file(geojson_path)
        logging.info(f"Loaded GeoJSON data from {geojson_path}")
        return gdf
    except Exception as e:
        logging.error(f"Error loading GeoJSON file {geojson_path}: {e}")
        return None

# Load GeoJSON files as GeoDataFrames
Conservation_Corridor = load_geojson("/Users/michaela/Projects/Senior_Research/Data Files/GeoJSON/Conservation_Corridor.geojson")
Land_cover_Land_use_2020 = load_geojson("/Users/michaela/Projects/Senior_Research/Data Files/GeoJSON/Land_cover_Land_use_2020_4126963996517009471.geojson")
Conservation_Lands = load_geojson("/Users/michaela/Projects/Senior_Research/Data Files/GeoJSON/Conservation_Lands.geojson")
Future_Land_Use = load_geojson("/Users/michaela/Projects/Senior_Research/Data Files/Future_Land_Use.csv")

# Function to get geographic coordinates from an address
def get_coordinates(address):
    try:
        result = geocode(address)
        if result:
            coords = result[0]['location']
            return coords['x'], coords['y']
    except Exception as e:
        logging.error(f"Error geocoding address: {e}")
        return None

# Function to query a GeoDataFrame
def query_layer(gdf, layer_name):
    if gdf is None:
        logging.warning(f"Layer '{layer_name}' is not available.")
        return
    
    logging.info(f"Attributes from {layer_name}:")
    for index, row in gdf.iterrows():
        logging.info(f"Feature Attributes: {row.to_dict()}")

# Query each layer
query_layer(Conservation_Corridor, "Conservation Corridor")
query_layer(Land_cover_Land_use_2020, "Land Cover and Land Use 2020")
query_layer(Conservation_Lands, "Conservation Lands")
query_layer(Future_Land_Use, "Future Land Use")

# Example usage
address = "Enter Address Here"
coordinates = get_coordinates(address)
if coordinates:
    logging.info(f"Coordinates for {address}: {coordinates}")
else:
    logging.warning("Failed to get coordinates")
