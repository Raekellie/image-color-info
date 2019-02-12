from PIL import Image
from pathlib import Path

import os

import helper_functions as helpers

import argparse
import logging





# Having the logger as a global variable is kind of useful
logger = None



# Returns the average color of the given Image object
def get_average_color(_image, _ignored_colors):
    pixels = list(_image.getdata())

    width, height = _image.size

    logger.debug("Processing {0}x{1} image...".format(width, height))

    # This is very crappy and I'm not expecting this to work on large images but hey... I'll refactor this later~~
    sum = 0
    
    # For every pixel in the image...
    for px in pixels:
        r = px[0]
        g = px[1]
        b = px[2]
        # Convert the color to an hex value...
        color = int(helpers.rgb_to_hex(r, g, b), 16)
        
        # Check if ignored_colors isn't empty
        if _ignored_colors:
            # Loop through all colors to be ignored
            for c in _ignored_colors:
                # If it should not be ignored, account for it
                if c is not color:
                   sum += color
        # If it is, just account everything
        else:
            sum += color

    # Calculate the average
    sum = round(sum / (width * height))

    return hex(sum)





# Starts the script
if __name__ == "__main__":
    
    # Parse the user arguments
    args = helpers.setup_arguments()

    # Setup the logger
    logger = helpers.setup_logger("COLOR_INFO", helpers.get_logger_level(args.log_level))

    logger.debug("User input parsed.")

    # Variable to store the image paths
    image_paths = []
    # ... for the colors to be skipped
    ignored_colors = []

    # For every path input by the user, check if it's duplicate and make it absolute
    for path in args.image:
        image_paths.append(os.path.abspath(path))

    image_paths, duplicate_images_found = helpers.remove_duplicates_from_list(image_paths)

    
    # Same, but for the colors to be skipped
    ignored_colors, duplicate_colors_found = helpers.remove_duplicates_from_list(args.skip)

    # I absolutely hate seeing "1 duplicate found", so let me fix the plurals real quick...
    # I made it calculate it from the absolute value, because everything I write is broken, so who knows, maybe the program will get negative values one day!
    # Future-proofing!
    plural_image = "s"
    if abs(duplicate_images_found) is 1:
        plural_image = ""
    plural_color = "s"
    if abs(duplicate_colors_found) is 1:
        plural_color = ""
    
    logger.debug("Colors to be skipped: {0} ({1} duplicate{2} automatically ignored).".format(ignored_colors, duplicate_colors_found, plural_color))
    logger.debug("Images to process: {0} ({1} duplicate{2} automatically ignored).".format(image_paths, duplicate_colors_found, plural_image))
    logger.debug("Log level: {0}.".format(logger.level))
    
    # No longer needed
    del duplicate_images_found
    del duplicate_colors_found
    del plural_image
    del plural_color

    # For each image, open it and process it
    for img_path in image_paths:
        with Image.open(img_path) as img:
            logger.info("Average color for {0} is {1}.".format(img_path, get_average_color(img, ignored_colors)))
    



