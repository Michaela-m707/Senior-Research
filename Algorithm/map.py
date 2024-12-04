# Required Libraries
import os
import logging
import geopandas as gpd
from shapely.geometry import Point
from arcgis.gis import GIS
from arcgis.geocoding import geocode
import folium
from datetime import datetime
import pandas as pd
from typing import Optional, Tuple, Union

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants for suitability calculation
MOST_SUITABLE_CODES = [6410, 6460, 6300]
MODERATE_CODES = [6210, 6250, 6170]
LEAST_MODERATE_CODES = [5300, 4340, 4110, 2110]

# Global variables for data layers
Land_cover_Land_use_2020 = None
Conservation_Corridor = None
Conservation_Lands = None
Future_Land_Use = None

# Initialize ArcGIS connection
username = os.getenv("ARCGIS_USERNAME")
password = os.getenv("ARCGIS_PASSWORD")

if username and password:
    try:
        gis = GIS("https://www.arcgis.com", username, password)
    except Exception as e:
        logger.error(f"Failed to connect to ArcGIS: {e}")
        exit(1)
else:
    logger.error("ARCGIS_USERNAME or ARCGIS_PASSWORD is not set in the environment.")
    exit(1)


# Base directory for data files
BASE_DIR = os.getenv("DATA_DIR", "/Users/michaela/Projects/Senior_Research/Data Files/GeoJSON/")


# Function to load GeoJSON files as GeoDataFrame
def load_geojson(file_name: str) -> Optional[gpd.GeoDataFrame]:
    file_path = os.path.join(BASE_DIR, file_name)
    try:
        gdf = gpd.read_file(file_path)
        logger.info(f"Loaded GeoJSON data from {file_path}")
        return gdf
    except Exception as e:
        logger.error(f"Error loading GeoJSON file {file_path}: {e}")
        return None


# Function to load CSV files into DataFrame
def load_csv(file_name: str) -> Optional[pd.DataFrame]:
    file_path = os.path.join(BASE_DIR, file_name)
    try:
        df = pd.read_csv(file_path)
        logger.info(f"Loaded CSV data from {file_path}")
        return df
    except Exception as e:
        logger.error(f"Error loading CSV file {file_path}: {e}")
        return None


# Initialization function for loading all data layers
def initialize_data():
    global Land_cover_Land_use_2020, Conservation_Corridor, Conservation_Lands, Future_Land_Use
    Land_cover_Land_use_2020 = load_geojson("Land_cover_Land_use_2020_4126963996517009471 (1).geojson")
    Conservation_Corridor = load_geojson("Conservation_Corridor.geojson")
    Conservation_Lands = load_geojson("Conservation_Lands.geojson")
    Future_Land_Use = load_geojson("Future_Land_Use.geojson")  # Assuming GeoJSON for land use


# Function to geocode an address to coordinates
def get_coordinates(address: str) -> Optional[Tuple[float, float]]:
    try:
        result = geocode(address)
        if result:
            coords = result[0]["location"]
            logger.info(f"Geocoded {address} to coordinates: {coords}")
            return coords["x"], coords["y"]
    except Exception as e:
        logger.error(f"Error geocoding address {address}: {e}")
    return None


# Function to calculate suitability based on LUCODE within a specified radius
def determine_suitability_rating(
    gdf: gpd.GeoDataFrame, center_coords: Tuple[float, float], radius: int = 1609
) -> str:
    if gdf is None:
        logger.warning("GeoDataFrame is not available for suitability calculation.")
        return "Data Unavailable"

    center_point = Point(center_coords)

    # Filter features within the specified radius
    nearby_features = gdf[gdf.geometry.distance(center_point) <= radius]

    if "LUCODE" not in nearby_features.columns:
        logger.warning("LUCODE attribute is missing in GeoDataFrame.")
        return "No LUCODE Data"

    # Calculate suitability based on LUCODE frequency
    lucode_counts = nearby_features["LUCODE"].value_counts()
    most_suitable_count = lucode_counts[lucode_counts.index.isin(MOST_SUITABLE_CODES)].sum()
    moderate_count = lucode_counts[lucode_counts.index.isin(MODERATE_CODES)].sum()
    least_moderate_count = lucode_counts[lucode_counts.index.isin(LEAST_MODERATE_CODES)].sum()

    # Determine rating based on counts
    if most_suitable_count > moderate_count and most_suitable_count > least_moderate_count:
        return "High Compatibility"
    elif moderate_count > least_moderate_count:
        return "Medium Compatibility"
    else:
        return "Low Compatibility"


# Function to generate a map from a GeoDataFrame
def generate_map(center: Tuple[float, float], output_path: str):
    m = folium.Map(location=center, zoom_start=10)

    # Add GeoJSON layers with specific styling
    if Land_cover_Land_use_2020 is not None:
        folium.GeoJson(
            Land_cover_Land_use_2020,
            name="Land Cover and Land Use",
            style_function=lambda x: {"fillColor": "#ff7800", "color": "#0000ff"},
        ).add_to(m)

    if Conservation_Corridor is not None:
        folium.GeoJson(
            Conservation_Corridor,
            name="Conservation Corridor",
            style_function=lambda x: {"fillColor": "#78c679", "color": "#00441b"},
        ).add_to(m)

    if Conservation_Lands is not None:
        folium.GeoJson(
            Conservation_Lands,
            name="Conservation Lands",
            style_function=lambda x: {"fillColor": "#41b6c4", "color": "#2c7fb8"},
        ).add_to(m)

    folium.LayerControl().add_to(m)

    # Generate a unique file path for the map
    unique_path = f"{output_path}_{datetime.now().strftime('%Y%m%d%H%M%S')}.html"
    m.save(unique_path)
    logger.info(f"Map generated at {unique_path}")


# Main function to initialize data and test
if __name__ == "__main__":
    initialize_data()
    logger.info("All data layers initialized successfully.")
