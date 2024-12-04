from flask import Flask, request, jsonify, send_file, render_template
import logging
from map import (
    get_coordinates,
    determine_suitability_rating,
    generate_map,
    initialize_data,datetime
)
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Enable CORS for cross-origin requests

# Global variable to track data initialization
data_loaded = False


def load_data():
    global data_loaded
    if not data_loaded:
        initialize_data()
        data_loaded = True
        logging.info("Data layers initialized successfully.")


@app.route("/")
def home():
    # Serve the index.html file from the 'templates' folder
    return render_template("index.html")


@app.route("/suitability", methods=["GET"])
def check_suitability():
    load_data()  # Ensure data is loaded before handling requests
    address = request.args.get("address")
    radius = request.args.get("radius", 1609)  # Default radius is 1609 meters (1 mile)

    if not address:
        return jsonify({"error": "Address parameter is required"}), 400

    try:
        radius = float(radius)
    except ValueError:
        return jsonify({"error": "Radius must be a valid number"}), 400

    coordinates = get_coordinates(address)
    if not coordinates:
        return jsonify({"error": "Could not geocode address"}), 400

    # Calculate suitability rating
    from map import Land_cover_Land_use_2020

    rating = determine_suitability_rating(Land_cover_Land_use_2020, coordinates, radius)
    return jsonify({"address": address, "suitability_rating": rating})


@app.route("/generate_map", methods=["GET"])
def create_map():
    load_data()  # Ensure data is loaded before handling requests
    address = request.args.get("address")

    if not address:
        return jsonify({"error": "Address parameter is required"}), 400

    coordinates = get_coordinates(address)
    if not coordinates:
        return jsonify({"error": "Could not geocode address"}), 400

    # Generate a unique file name for each map
    output_path = "output_map"  # Base name for the map file
    generate_map(coordinates, output_path)

    # Serve the generated map file for download
    unique_file_path = f"{output_path}_{datetime.now().strftime('%Y%m%d%H%M%S')}.html"
    return send_file(unique_file_path, as_attachment=True)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app.run(debug=True)
