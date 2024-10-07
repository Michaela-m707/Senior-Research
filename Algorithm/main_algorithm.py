#libraries
import openai
from arcgis.gis import GIS
from arcgis.features import FeatureLayer

#openai api key
openai.api_key = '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'  

#arcgi login
gis = GIS("https://www.arcgis.com", "mmoore17@stetson.edu", "MoonChild07")

#CSV Files for the data
search = gis.content.search("title:Conservation_Corridor", item_type="Feature Layer")