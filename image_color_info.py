from PIL import Image
from pathlib import Path

import os

import helper_functions as helpers

import argparse
import logging

from collections import Counter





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
        # Convert the color to an hex value...
        color = int(helpers.rgba_to_hex(px), 16)
        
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



def get_mode(_image, _ignored_colors):
    pixels = list(_image.getdata())

    width, height = _image.size

    logger.debug("Processing {0}x{1} image...".format(width, height))
    
    rgb_list = []

    # Basically copy the list but without the alpha data
    for px in pixels:
        color = int(helpers.rgba_to_hex(px), 16)

        # Same thing of the previous function: convoluted way of ignoring stuff
        if _ignored_colors:
            for c in _ignored_colors:
                if color is not c:
                    rgb_list.append(color)
        else:
            rgb_list.append(color)

    # Gets the most common color in the image. May be more than one if 2 or more colors appear the same number of times...
    modes = Counter(rgb_list).most_common(1)

    # If there's only one
    if len(modes) is 1:
        return hex(modes[0][0])
    # Else screw everything and hope the user has an IQ of at least 1 to read lists because I can't bother to make 100% beautiful output
    else:
        # Best name I could come up with, pretty much trash
        # These comments are kind of pointless aren't they??
        modes_list = []
        
        # For each mode in modes, add it to modes_list without the counter
        for mode in modes:
            # Include the "0x" to make the format consistent with the rest of the program
            modes_list.append(hex(mode[0]))

        # Now return the mess!
        return modes_list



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
    # Also very lazy but it works...
    
    plural_image = " ({0} duplicates automatically ignored)"
    if abs(duplicate_images_found) is 1:
        plural_image = " ({0} duplicate automatically ignored)"
    elif duplicate_images_found is 0:
        plural_image = ""

    plural_color = " ({0} duplicates automatically ignored)"
    if abs(duplicate_colors_found) is 1:
        plural_color = " ({0} duplicate automatically ignored)"
    elif duplicate_colors_found is 0:
        plural_color = ""


    logger.debug("Colors to be skipped: {0}{1}.".format(ignored_colors, plural_color.format(duplicate_colors_found)))
    logger.debug("Images to process: {0}{1}.".format(image_paths, plural_image.format(duplicate_images_found)))
    logger.debug("Log level: {0}.".format(logger.level))
    

    # No longer needed
    del duplicate_images_found
    del duplicate_colors_found
    del plural_image
    del plural_color

    # For each image, open it and process it
    for img_path in image_paths:
        with Image.open(img_path) as img:
            # For the case weird shit happens... Each function here will interpret it differently
            weird_error = False
            
            logger.info("Average color for {0} is {1}.".format(img_path, get_average_color(img, ignored_colors)))

            mode = get_mode(img, ignored_colors)
            mode_output = "Most common colors for {0} are {1}."

            # If it isn't a list, just obviously assum it's a single digit. the "0x" is included to make the style consistent 
            # This is prone to many problems but hey, it works for me!
            if type(mode) is not list or len(mode) is 1:
                mode_output = "Most common color for {0} is {1}"
            elif len(mode) is 0:
                mode_output = "No mode color for {0}."
                weird_error = True

            # In this case, weird_error will be interpreted as no mode color in the image, so just log it differently to avoid formatting errors
            if weird_error:
                logger.info(mode_output.format(img_path))
            else:
                logger.info(mode_output.format(img_path, mode))

            weird_error = False
