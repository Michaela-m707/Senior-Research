# Libraries
import openai
import os
from arcgis.gis import GIS
from arcgis.geocoding import geocode
from arcgis.features import FeatureLayer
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

# Search for the "Volusia Base Map" Web Map
try:
    volusia_map_item = gis.content.search("title:Volusia Base Map", item_type="Web Map")[0]
    logging.info("Volusia Base Map found.")

    # Retrieve map data and check operational layers
    map_data = volusia_map_item.get_data()
    operational_layers = map_data.get('operationalLayers', [])
    
    logging.info("Layers in the Volusia Base Map:")
    for layer in operational_layers:
        logging.info(f"Layer Title: {layer['title']}, URL: {layer['url']}")

    # Assign layers using URLs if they exist
    Conservation_Corridor = None
    Land_cover_Land_use_2020 = None
    Conservation_Lands = None
    Future_Land_Use = None

    try:
        Conservation_Corridor = FeatureLayer(operational_layers[0]['url'])
    except (IndexError, KeyError) as e:
        logging.error("Conservation Corridor layer not found.")

    try:
        Land_cover_Land_use_2020 = FeatureLayer(operational_layers[1]['url'])
    except (IndexError, KeyError) as e:
        logging.error("Land Cover and Land Use 2020 layer not found.")

    try:
        Conservation_Lands = FeatureLayer(operational_layers[2]['url'])
    except (IndexError, KeyError) as e:
        logging.error("Conservation Lands layer not found.")

    try:
        Future_Land_Use = FeatureLayer(operational_layers[3]['url'])
    except (IndexError, KeyError) as e:
        logging.error("Future Land Use layer not found.")

except IndexError as e:
    logging.error(f"Volusia Base Map not found or missing layers: {e}")
except Exception as e:
    logging.error(f"Error retrieving layers: {e}")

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

# Function to query a feature layer and log relevant attributes
def query_layer(feature_layer, layer_name):
    if feature_layer is not None:
        try:
            # Define a query to get features
            query_result = feature_layer.query(where="1=1")  # This gets all features
            features = query_result.features
            
            logging.info(f"Attributes from {layer_name}:")
            for feature in features:
                logging.info(f"Feature Attributes: {feature.attributes}")

        except Exception as e:
            logging.error(f"Error querying layer '{layer_name}': {e}")
    else:
        logging.warning(f"Layer '{layer_name}' is not initialized and cannot be queried.")

# Query each layer if they are defined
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
