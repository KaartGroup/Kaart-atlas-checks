"""
Run Atlas checks on a country against .pbf files
@author: Ionut Rus
@history: 14/04/2023 Created
          14/08/2025 Last Update

Updated script to input a country name (ex Djibouti) and output the merged geojson files for that country.
Result in folder: /Users/ionutrus/Desktop/Atlas/atlas-checks/subdivisions/Djibouti/Djibouti_merged_geojson/2023-10-26_14-54-06 
Put the script in the main atlas-checks folder and run it from there.     
Put the countries_json folder inside main atlas_checks folder
"""


import os
import json
import geojson
from collections import defaultdict
import requests
import subprocess
from datetime import datetime
import shutil
import glob


"""

Used country subdivisions from
https://github.com/stephanietuerk/admin-boundaries/tree/master/lo-res/Admin2_simp05
Split into separate geojson file for each subdivision

"""


def load_geojson_from_file(input_dir, input_country):
    """
    Load GeoJSON from a file in the specified input directory based on the country name.

    :param input_dir: Path to directory containing input subdivisions GeoJSON files.
    :param input_country: Name of the country to process.
    :return: Path to the GeoJSON file for the specified country.
    """
    # Construct the file name based on the input country name
    geojson_file = os.path.join(
        input_dir, f'gadm36_{input_country.replace(" ", "_")}_2.json')
    if not os.path.exists(geojson_file):
        print(
            f"GeoJSON file for {input_country} not found in the specified folder.")
        return None

    return geojson_file


# Define a mapping of countries to their Geofabrik regions
country_regions = {
    "algeria": "africa",
    "angola": "africa",
    "benin": "africa",
    "botswana": "africa",
    "burkina faso": "africa",
    "burundi": "africa",
    "cameroon": "africa",
    "canary islands": "africa",
    "cape verde": "africa",
    "central african republic": "africa",
    "chad": "africa",
    "comores": "africa",
    "congo (republic/brazzaville)": "africa",
    "congo (democratic republic/kinshasa)": "africa",
    "djibouti": "africa",
    "egypt": "africa",
    "equatorial guinea": "africa",
    "eritrea": "africa",
    "ethiopia": "africa",
    "gabon": "africa",
    "ghana": "africa",
    "guinea": "africa",
    "guinea-bissau": "africa",
    "ivory coast": "africa",
    "kenya": "africa",
    "lesotho": "africa",
    "liberia": "africa",
    "libya": "africa",
    "madagascar": "africa",
    "malawi": "africa",
    "mali": "africa",
    "mauritania": "africa",
    "mauritius": "africa",
    "morocco": "africa",
    "mozambique": "africa",
    "namibia": "africa",
    "niger": "africa",
    "nigeria": "africa",
    "rwanda": "africa",
    "saint helena, ascension, and tristan da cunha": "africa",
    "sao tome and principe": "africa",
    "senegal and gambia": "africa",
    "seychelles": "africa",
    "sierra leone": "africa",
    "somalia": "africa",
    "south-africa": "africa",
    "south sudan": "africa",
    "sudan": "africa",
    "swaziland": "africa",
    "tanzania": "africa",
    "togo": "africa",
    "tunisia": "africa",
    "uganda": "africa",
    "zambia": "africa",
    "zimbabwe": "africa",
    "afghanistan": "asia",
    "armenia": "asia",
    "azerbaijan": "asia",
    "bangladesh": "asia",
    "bhutan": "asia",
    "cambodia": "asia",
    "china": "asia",
    "east timor": "asia",
    "gcc states": "asia",
    "india": "asia",
    "indonesia (with east timor)": "asia",
    "iran": "asia",
    "iraq": "asia",
    "israel and palestine": "asia",
    "japan": "asia",
    "jordan": "asia",
    "kazakhstan": "asia",
    "kyrgyzstan": "asia",
    "laos": "asia",
    "lebanon": "asia",
    "malaysia, singapore, and brunei": "asia",
    "maldives": "asia",
    "mongolia": "asia",
    "myanmar (a.k.a. burma)": "asia",
    "nepal": "asia",
    "north korea": "asia",
    "pakistan": "asia",
    "philippines": "asia",
    "russian federation": "asia",
    "south korea": "asia",
    "sri lanka": "asia",
    "syria": "asia",
    "taiwan": "asia",
    "tajikistan": "asia",
    "thailand": "asia",
    "turkmenistan": "asia",
    "uzbekistan": "asia",
    "vietnam": "asia",
    "yemen": "asia",
    "american oceania": "australia-oceania",
    "australia": "australia-oceania",
    "cook islands": "australia-oceania",
    "fiji": "australia-oceania",
    "île de clipperton": "australia-oceania",
    "kiribati": "australia-oceania",
    "marshall islands": "australia-oceania",
    "micronesia": "australia-oceania",
    "nauru": "australia-oceania",
    "new caledonia": "australia-oceania",
    "new zealand": "australia-oceania",
    "niue": "australia-oceania",
    "palau": "australia-oceania",
    "papua new guinea": "australia-oceania",
    "pitcairn islands": "australia-oceania",
    "polynesie-francaise": "australia-oceania",
    "samoa": "australia-oceania",
    "solomon islands": "australia-oceania",
    "tokelau": "australia-oceania",
    "tonga": "australia-oceania",
    "tuvalu": "australia-oceania",
    "vanuatu": "australia-oceania",
    "wallis et futuna": "australia-oceania",
    "bahamas": "central-america",
    "belize": "central-america",
    "costa rica": "central-america",
    "cuba": "central-america",
    "el salvador": "central-america",
    "guatemala": "central-america",
    "haiti and dominican republic": "central-america",
    "honduras": "central-america",
    "jamaica": "central-america",
    "nicaragua": "central-america",
    "panama": "central-america",
    "albania": "europe",
    "andorra": "europe",
    "austria": "europe",
    "azores": "europe",
    "belarus": "europe",
    "belgium": "europe",
    "bosnia-herzegovina": "europe",
    "bulgaria": "europe",
    "croatia": "europe",
    "cyprus": "europe",
    "czech republic": "europe",
    "denmark": "europe",
    "estonia": "europe",
    "faroe islands": "europe",
    "finland": "europe",
    "france": "europe",
    "georgia": "europe",
    "germany": "europe",
    "great britain": "europe",
    "greece": "europe",
    "guernsey-jersey": "europe",
    "hungary": "europe",
    "iceland": "europe",
    "ireland and northern ireland": "europe",
    "isle of man": "europe",
    "italy": "europe",
    "kosovo": "europe",
    "latvia": "europe",
    "liechtenstein": "europe",
    "lithuania": "europe",
    "luxembourg": "europe",
    "macedonia": "europe",
    "malta": "europe",
    "moldova": "europe",
    "monaco": "europe",
    "montenegro": "europe",
    "netherlands": "europe",
    "norway": "europe",
    "poland": "europe",
    "portugal": "europe",
    "romania": "europe",
    "russian federation": "europe",
    "serbia": "europe",
    "slovakia": "europe",
    "slovenia": "europe",
    "spain": "europe",
    "sweden": "europe",
    "switzerland": "europe",
    "turkey": "europe",
    "ukraine (with crimea)": "europe",
    "canada": "north-america",
    "greenland": "north-america",
    "mexico": "north-america",
    "united states of america": "north-america",
    "argentina": "south-america",
    "bolivia": "south-america",
    "brazil": "south-america",
    "chile": "south-america",
    "colombia": "south-america",
    "ecuador": "south-america",
    "guyana": "south-america",
    "paraguay": "south-america",
    "peru": "south-america",
    "suriname": "south-america",
    "uruguay": "south-america",
    "venezuela": "south-america"

}


def download_pbf_file(country_code, pbf_output_file):
    """
    Download PBF file for the specified country from Geofabrik.

    :param country_code: Geofabrik country code (e.g., germany, france).
    :param pbf_output_file: Path to save the downloaded PBF file.
    """
    country_code_lower = country_code.lower().replace(" ", "-")
    print(f"Input country code: {country_code_lower}")

    if country_code_lower in country_regions:
        region = country_regions[country_code_lower]
        geofabrik_base_url = 'https://download.geofabrik.de/'
        pbf_url = f'{geofabrik_base_url}{
            region}/{country_code_lower}-latest.osm.pbf'

        response = requests.get(pbf_url)

        if response.status_code == 200:
            with open(pbf_output_file, 'wb') as f:
                f.write(response.content)
            print(f"PBF file downloaded for {country_code}.")
        else:
            print(f"Failed to download PBF file for {country_code}.")
    else:
        print(f"Country not found in the mapping. Available countries: {
              ', '.join(country_regions.keys())}")


def split_geojson_into_subdivisions(input_file, output_dir):
    """
    Split the GeoJSON into subdivisions using ogr2ogr.

    :param input_file: Path to the input GeoJSON file.
    :param output_dir: Path to the output directory.
    :return: Updated output directory.
    """
    # Create the output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    try:
        with open(input_file, encoding='utf-8') as f:
            data = json.load(f)

        for feature in data.get('features', []):
            name = feature['properties'].get('NAME_2', 'Unknown')
            escaped_name = name.replace("'", "''")  # Escape single quotes

            filename = os.path.join(
                output_dir, f'{name.replace(" ", "_")}.geojson')

            # Use subprocess.Popen for more control
            with subprocess.Popen(['ogr2ogr', '-f', 'GeoJSON', '-lco', 'COORDINATE_PRECISION=5', '-nln',
                                  'subdivision', '-skipfailures', '-where', f"NAME_2 = '{escaped_name}'", filename, input_file],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as process:
                output, error = process.communicate()

                if process.returncode != 0:
                    print(f"Error processing '{name}': {error}")
                else:
                    print(f"Successfully processed '{name}'")

    except Exception as e:
        print(f"Error: {e}")

    return output_dir  # Return the updated output directory


def extract_pbf_files(input_dir, pbf_file, country_name):
    """
    Extracts PBF files using osmium from all geojson files in the specified input directory.

    :param input_dir: Path to directory containing input subdivisions geojson files.
    :param pbf_file: Path to the PBF file to be used for extraction.
    :param country_name: Name of the country.
    :return: List of paths to extracted PBF files.
    """
    pbf_files = []

    # Create a directory for the country
    country_dir = os.path.join(input_dir, country_name)
    os.makedirs(country_dir, exist_ok=True)

    for file in os.listdir(input_dir):
        if file.endswith(".geojson"):
            filename = os.path.splitext(file)[0]
            pbf_filename = f"{filename}.pbf"
            pbf_input_file = os.path.join(input_dir, filename + ".geojson")
            pbf_output_path = os.path.join(country_dir, pbf_filename)

            os.system(
                f"osmium extract -p {pbf_input_file} {pbf_file} -o {pbf_output_path}")
            pbf_files.append(pbf_output_path)

    return pbf_files


def process_pbf_files(pbf_files):
    """
    Processes PBF files using Gradle.

    :param pbf_files: List of paths to PBF files.
    """
    for file in pbf_files:
        folder_name = os.path.splitext(file)[0]
        os.mkdir(folder_name)
        command = (
            f"./gradlew run -Pchecks.local.sharded=false -Pchecks.local.input={file} -Pchecks.local.output=file://{os.getcwd()}/{folder_name}/output/ > {folder_name}/output.txt")
        subprocess.run(command,shell=True)


def merge_geojson_files(input_dir_result, output_dir):
    """
    Merges GeoJSON files from the specified input directory into a single file in the specified output directory.

    :param input_dir_result: Path to directory containing the resulting geojson files.
    :param output_dir: Path to output directory.
    """

    print("Merging GeoJSON files...")
    feature_collections = defaultdict(list)

    for root, dirs, files in os.walk(input_dir_result):
        for file in files:
            if file.endswith(".geojson"):
                filename = os.path.splitext(file)[0]
                name = filename.split("-", 1)[0]
                file_path = os.path.join(root, file)

                with open(file_path, "r") as f:
                    content = f.read()
                    if content.strip():  # Check if content is not empty
                        geojson = json.loads(content)
                        feature_collections[name].append(geojson["features"])
                    else:
                        print(f"Warning: File {file_path} is empty.")
                        # Handle the case of an empty file (e.g., continue or skip)

    for name, features in feature_collections.items():
        output_file = os.path.join(output_dir, name + ".geojson")
        feature_collection = {
            "type": "FeatureCollection",
            "features": []
        }
        for feature_list in features:
            feature_collection["features"].extend(feature_list)
        with open(output_file, "w") as f:
            json.dump(feature_collection, f)
    return output_dir


def split_large_geojson_files(merged_geojson_dir, max_features=50000):
    """
    Splits GeoJSON files in the specified directory 
    into smaller files with a maximum number of features.

    :param merged_geojson_dir: Path to directory containing merged GeoJSON files with timestamp.
    :param max_features: Maximum number of features per output GeoJSON file (default is 50000).
    """

    print("Splitting large GeoJSON files...")

    if os.path.exists(merged_geojson_dir):
        # Iterate through files in the timestamped folder
        for root, dirs, files in os.walk(merged_geojson_dir):
            for file in files:
                if file.endswith(".geojson"):
                    input_file_path = os.path.join(root, file)

                    # Read the content of the GeoJSON file
                    with open(input_file_path, "r") as f:
                        content = f.read()

                        # Check if content is not empty
                        if content.strip():
                            geojson = json.loads(content)
                            features = geojson.get("features", [])

                            # Check if splitting is needed
                            if len(features) > max_features:
                                # Ceiling division to calculate the number of splits
                                num_splits = -(-len(features) // max_features)

                                # Iterate over splits and create new GeoJSON files
                                for i in range(num_splits):
                                    start_idx = i * max_features
                                    end_idx = (i + 1) * max_features

                                    if num_splits > 1:
                                        # Append suffix only if there are multiple splits
                                        output_file_name = f"{os.path.splitext(file)[0]}_{i + 1}.geojson"
                                    else:
                                        # Keep the original filename if only one split
                                        output_file_name = file

                                    output_file_path = os.path.join(
                                        merged_geojson_dir, output_file_name)

                                    split_geojson = {
                                        "type": "FeatureCollection",
                                        "features": features[start_idx:end_idx]
                                    }

                                    # Write the split GeoJSON to a new file
                                    with open(output_file_path, "w") as output_file:
                                        json.dump(split_geojson, output_file)

                                # Remove the original large GeoJSON file
                                os.remove(input_file_path)

                            else:
                                # If the file doesn't need splitting, keep it in the timestamped folder
                                os.rename(input_file_path, os.path.join(
                                    merged_geojson_dir, file))
                        else:
                            print(f"Warning: File {input_file_path} is empty.")
                            # Handle the case of an empty file (e.g., continue or skip)
    else:
        print(f"Timestamped folder '{merged_geojson_dir}' not found.")



def remove_previous_data():
    # Remove the "subdivisions" folder if it exists
    if os.path.exists("subdivisions"):
        shutil.rmtree("subdivisions")
        print("Removed previous 'subdivisions' folder")

    # Remove all PBF files in the script's directory that end with -latest.osm.pbf
    for pbf_file in glob.glob("*-latest.osm.pbf"):
        os.remove(pbf_file)
        print(f"Removed previous {pbf_file}")


def filter_features(input_geojson_file):
    """
     Filter ConstructionCheck to keep only highways.

     """

    print("Filtering ConstructionCheck...")


    with open(input_geojson_file, 'r') as infile:
        data = geojson.load(infile)

    # Check if the feature has the "highway" property set to "construction"
    filtered_features = [
        feature for feature in data['features']
        if any(prop.get('highway') == 'construction' for prop in feature.get('properties', {}).get('feature_properties', []))
    ]

    # Update the original GeoJSON data with the filtered features
    data['features'] = filtered_features

    # Overwrite the existing GeoJSON file with the updated data
    with open(input_geojson_file, 'w') as outfile:
        geojson.dump(data, outfile)


def find_and_copy_merged_geojson_folders(base_dir, target_dir, search_term="merged_geojson"):
    """
    Searches for folders containing the search_term within the base_dir and
    copies them to the target_dir.
    """
    for root, dirs, _ in os.walk(base_dir):
        for dir_name in dirs:
            if search_term in dir_name:
                source_dir = os.path.join(root, dir_name)
                destination_dir = os.path.join(target_dir, dir_name)
                try:
                    shutil.copytree(source_dir, destination_dir)
                    print(f"Copied {dir_name} folder to {target_dir} successfully!")
                except FileExistsError:
                    print(f"Destination folder {destination_dir} already exists. Skipping copy.")
                except Exception as e:
                    print(f"Error copying {dir_name} folder: {e}")





def main():
    # Call the function to remove previous data
    remove_previous_data()

    input_dir = "countries_json"
    output_dir = "subdivisions"

    input_country = input("Enter the name of the country: ")
    country_code = input_country.lower().replace(" ", "_")

    input_file = load_geojson_from_file(input_dir, input_country)

    if input_file:
        pbf_output_file = f"{country_code}-latest.osm.pbf"
        download_pbf_file(country_code, pbf_output_file)
        output_dir = split_geojson_into_subdivisions(input_file, output_dir)
        pbf_files = extract_pbf_files(
            output_dir, pbf_output_file, input_country)  # Pass country name here
        process_pbf_files(pbf_files)

        # Automatically determine input directory from the subdivisions
        input_dir_result = os.path.join(output_dir, input_country)

        # Create a folder for merged GeoJSON files with a timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        merged_geojson_dir = os.path.join(
            input_dir_result, f"{input_country}_merged_geojson_{timestamp}")

        # Create the output directory if it doesn't exist
        os.makedirs(merged_geojson_dir, exist_ok=True)

        merge_geojson_files(input_dir_result, merged_geojson_dir)

        # Split large GeoJSON files if needed in the merged_geojson_dir
        split_large_geojson_files(
           merged_geojson_dir, max_features=50000)

        # Construct the path to ConstructionCheck.geojson in the merged folder
        construction_check_geojson_path = os.path.join(
            merged_geojson_dir, "ConstructionCheck.geojson"
        )

        # Filter features from ConstructionCheck.geojson directly
        filter_features(construction_check_geojson_path)

        # Automatically determine base directory from the subdivisions
        base_dir = os.path.join(output_dir, input_country)

        # Get the path to the main kaart_atlas folder
        target_dir = os.path.dirname(os.path.realpath(__file__))

        # Find and copy the relevant folders
        find_and_copy_merged_geojson_folders(base_dir, target_dir)


if __name__ == "__main__":
    main()

print("Done!")
