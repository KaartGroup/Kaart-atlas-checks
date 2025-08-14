# kaart-atlas

Script that runs Atlas checks against a .pbf file of a country.

dependencies:

1. Open JDK11
2. Gradle
3. Osmium
4. Python 3
5. ogr2ogr

Very important is to have installed only OpenJDK 11 on your system. You can check in terminal by running the command javac -version

1. Run python script:

   ```
   python3 atlas_checks_workflow_country_input.py
   ```

2. Give country input ex: Romania

3. Results should be in a folder like this: subdivisions/Djibouti/Djibouti_merged_geojson/2023-10-26_14-54-06

4. The final output with the checks of interest is in the main kaart-atlas folder like this: Andorra_2024-01-02_13-11-20

For the count_cases.py 

Dependencies:

1. pip install pandas
2. pip install pyarrow
3. pip install openpyxl