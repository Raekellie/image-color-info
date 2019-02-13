import logging
import argparse
from time import strftime




# Loops through all items in _target_list, then creates a new list with non-duplicate items
# Returns a tuple: (new_list, duplicates_removed)
def remove_duplicates_from_list(_target_list):
    new_list = []
    duplicates_removed = 0
    
    for i in _target_list:
        if i not in new_list:
            new_list.append(i)
        else:
            duplicates_removed += 1

    return (new_list, duplicates_removed)





# Returns the given RBG values in an hexadecimal number
def rgb_to_hex(_r, _g, _b):
    # Using 0x instead of # here to keep the format consistent with the program arguments
    return "0x%02x%02x%02x" % (_r, _g, _b)



# Opposite of the previous function
def hex_to_rgb(_hex):
    # No idea how list comprehensions work, so thanks StackOverflow user john1024!
    # Am I the only person in this world that credits the source for copy-pasted code?
    return tuple(int(_hex[i:i+2], 16) for i in (0, 2 ,4))


# Turns RGBA pixel color data to hex
# Just a fancy wrapper around rgb_to_hex for my lazy self
def rgba_to_hex(_rgba):
    return rgb_to_hex(_rgba[0], _rgba[1], _rgba[2])

# Gets the log level from user input _input
def get_logger_level(_input):

    # Dictionary for logging levels
    log_levels_dictionary = {
                'c': logging.CRITICAL,
                'e': logging.ERROR,
                'w': logging.WARNING,
                'i': logging.INFO,
                'd': logging.DEBUG,
                # Falls back to INFO
                # I don't think this will ever be used anyways
                '': logging.INFO,
                ' ': logging.INFO,
                None: logging.INFO,
            }
    
    # Returns the logger level according to user-specified arguments.
    return log_levels_dictionary[_input.lower().strip()]



# Retuns a logger with name _name and logging level _log_level
def setup_logger(_name, _log_level):

    logger = logging.getLogger(_name)

    logger.setLevel(_log_level)

    fh = logging.FileHandler("{0}.log".format(_name), mode="w")
    fh.setLevel(_log_level)

    ch = logging.StreamHandler()
    ch.setLevel(_log_level)

    formatter = logging.Formatter(
        "[%(levelname)s] %(name)s @ {0} >> %(message)s".format(strftime("%X"))
    )
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)

    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger





# Returns an object with the arguments given to the program
def setup_arguments():
    parser = argparse.ArgumentParser(description="Utility to get simple information about colors from an input image.")

    parser.add_argument(
        "--image",
        "-i",
        type=str,
        help="Paths to input images. Multiple are allowed.",
        action="append",
        default=[],
    )
    parser.add_argument(
        "--skip",
        "-s",
        # Thanks StackOverflow user joshua_ryan!
        # What even is this doing lol... As long as it works and saves my dumb head...
        type=lambda x: int(x,0),
        # I think the decimal value of the number should also work, but let's work towards the safe side...
        help="Hexadecimal value of colors to be skipped, in format 0xNUMBER.",
        action="append",
        default=[],
    )
    parser.add_argument(
        "--log-level",
        "-l",
        type=str,
        help="Logger level. 'd' for DEBUG, 'i' for INFO, 'w' for WARNING, 'e' for ERROR and 'c' for CRITICAL. Not case-sensitive. Default is INFO.",
        action="store",
        default='i',
    )

    return parser.parse_args()





