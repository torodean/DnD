#!/usr/bin/env python3
"""
@file mmorpdnd.py
@author Antonius Torode
@date 05/04/2023

The main MMORPDND application. Maintains the HTML campaign database: index
pages, headers, navigation blocks, link management, and public file copies.
"""
import os
import glob
import re
import random
import argparse
import time
from datetime import datetime

# Import helper functions from common tools file.
from templates.mmorpdnd_tools import output_text
from templates.mmorpdnd_tools import is_image_file


class MMORPDND_VARS:
    """
    Stores the configuration variables used by the MMORPDND classes.
    """

    def __init__(self):
        """
        Initializes the configuration variables.
        """
        # Define the directory structure.
        self.directory_structure = {
            "campaign": {
                "locations": {
                    "planet": {
                        "continents": {},
                        "oceans": {},
                        "seas": {}
                    },
                    "regions": {},
                    "dungeons": {},
                    "cities": {},
                    "landmarks": {},
                    "towns": {},
                    "maps": {},
                    "planes": {}
                },
                "items": {
                    "consumables": {
                        "potions": {},
                        "food": {},
                        "drink": {},
                        "herbs": {}
                    },
                    "plants": {},
                    "magic": {},
                    "weapons": {},
                    "armor": {},
                    "trinkets": {},
                    "quest": {},
                    "treasure": {},
                    "devices": {},
                    "other": {}
                },
                "notes": {},
                "creatures": {
                    "animals": {},
                    "monsters": {},
                    "critters": {},
                    "insects": {}
                },
                "lore": {
                    "history": {},
                    "factions": {},
                    "guilds": {},
                    "races": {},
                    "classes": {},
                    "backgrounds": {},
                    "deities": {},
                    "myths": {},
                    "languages": {}
                },
                "puzzles": {},
                "quests": {},
                "encounters": {},
                "characters": {
                    "player": {},
                    "non-player": {
                        "human": {},
                        "elf": {},
                        "halfling": {},
                        "dwarf": {},
                        "tiefling": {},
                        "dragonborn": {},
                        "half-elf": {},
                        "genasi": {}
                    }
                },
                "spells": {
                    "level_0": {},
                    "level_1": {},
                    "level_2": {},
                    "level_3": {},
                    "level_4": {},
                    "level_5": {},
                    "level_6": {},
                    "level_7": {},
                    "level_8": {},
                    "level_9": {},
                },
                "timeline": {}
            }
        }

        # The number of dummy HTML files to create in each subdirectory.
        self.num_dummy_files_per_subdir = 3
        self.all_index_files = []

        # The root directory, taken from the current working directory.
        self.root_dir = os.getcwd()
        self.script_dir = os.path.dirname(os.path.abspath(__file__))

        self.directories_to_exclude = ["templates", "css", ".git", ".idea", ".github", "scripts", "docs"]

        # Regular expressions to match the header and title sections.
        self.header_regex = re.compile(r"<head>.*?</head>", re.DOTALL)
        self.title_regex = re.compile(r"<title>.*?</title>", re.DOTALL)

        # Template file paths
        self.header_template_file = "templates/headerTemplate.html"
        self.nav_template_file = "templates/navTemplate.html"
        self.css_path = "css/mmorpdnd.css"


# Global configuration, defined once and shared for the lifetime of the application.
global_vars = MMORPDND_VARS()


def get_relative_path(from_file, to_file):
    """
    Returns the relative path from one file to another.

    Args:
        from_file (str): The path of the source file.
        to_file (str): The path of the target file.

    Returns:
        str: The relative path from the source file to the target file.

    This function takes two file paths, `from_file` and `to_file`, and calculates the relative path from `from_file`
    to `to_file`. The relative path represents the path that, when followed from `from_file`, leads to `to_file`.

    Note: The function uses the `os.path.relpath()` function to calculate the relative path.

    Example:
        Assuming from_file = '/path/to/source/file.html' and to_file = '/path/to/target/image.jpg',
        the function will return '../target/image.jpg' as the relative path.
    """
    return os.path.relpath(to_file, os.path.dirname(from_file))


def create_dummy_html_files(directory=global_vars.root_dir):
    """
    Creates dummy HTML files in all directories and subdirectories for testing purposes.

    Args:
        directory (str): The directory path to start creating dummy HTML files from. Defaults to global_vars.root_dir.

    This method recursively walks through the directory structure, creates an index.html file in each directory,
    and creates additional HTML files with random links in each subdirectory.

    The method performs the following steps:
    1. Creates an index.html file in the specified directory with a basic HTML structure.
    2. Recursively walks through the directory structure using `os.walk`.
    3. For each subdirectory, excluding any directories listed in `global_vars.directories_to_exclude`:
        - Creates an index.html file in the subdirectory with a basic HTML structure.
        - Generates a specified number of dummy HTML files in the subdirectory, each containing a random link to
          another dummy file.
    4. Creates additional dummy HTML files directly in the specified directory (the `directory` argument), each
       containing a random link to another dummy file.

    Note: The content of the generated HTML files consists of a basic HTML structure with a header and body.
    Each dummy file includes a link to two randomly chosen dummy files, facilitating testing scenarios.
    """
    all_dummy_files = []
    # Create an index.html file in the current directory.
    with open(os.path.join(directory, "index.html"), "w") as f:
        f.write("<html><head></head><body><h1>Welcome to the index page!</h1></body></html>")

    # Recursively walk through the directory structure and create HTML files in each subdirectory.
    for root, dirnames, filenames in os.walk(directory):
        for dirname in dirnames:

            # Check if we are looking at a file in our exclude list.
            if any(exclude in root for exclude in global_vars.directories_to_exclude):
                continue
            if any(exclude in dirname for exclude in global_vars.directories_to_exclude):
                continue

            # Create an index.html file in each subdirectory.
            with open(os.path.join(root, dirname, "index.html"), "w") as f:
                f.write("<html><head></head><body><h1>Welcome to the index page!</h1></body></html>")

            for i in range(global_vars.num_dummy_files_per_subdir):
                # Use the current directory name as part of the filename.
                filename = f"{dirname}_{i}.html"
                all_dummy_files.append(filename.split('.html')[0])
                random_one = random.choice(all_dummy_files)
                random_two = random.choice(all_dummy_files)
                with open(os.path.join(root, dirname, filename), "w") as f:
                    f.write(
                        f"<html><head></head><body><h1>This is {filename} in {dirname} directory!</h1>Here is a link to {random_one} and {random_two}.</body></html>")
                    output_text(f"HTML file {directory}/{filename} created successfully!", option="success")

    # Create additional HTML files directly in the specified directory.
    for i in range(global_vars.num_dummy_files_per_subdir):
        # Use the directory name as part of the filename.
        filename = f"{os.path.basename(directory)}_{i}.html"
        all_dummy_files.append(filename.split('.html')[0])
        random_one = random.choice(all_dummy_files)
        random_two = random.choice(all_dummy_files)
        with open(os.path.join(directory, filename), "w") as f:
            f.write(
                f"<html><head></head><body><h1>This is {filename} in {directory} directory!</h1>Here is a link to {random_one} and {random_two}.</body></html>")
            output_text(f"HTML file {directory}/{filename} created successfully!", option="success")

    output_text("HTML files created successfully!", option="success")


def alphabetize_links(list_of_links):
    """
    Alphabetizes the items in a list of links.

    Links whose href contains '/' are tagged with the 'dir-index-link' class
    and links whose text contains 'img/' with the 'image-index-link' class.

    Args:
        list_of_links (str): A multiline string of links, one
            '<li><a href="url">link_text</a></li>' item per line.

    Returns:
        str: A multiline string representing the alphabetized list of links.

    Example:
        links = '''<li><a href="valen_shadowborn.html">valen_shadowborn</a></li>
                   <li><a href="kaelar_stormcaller.html">kaelar_stormcaller</a></li>
                   <li><a href="thorne_ironfist.html">thorne_ironfist</a></li>
                   <li><a href="foobar.html">foobar</a></li>
                   <li><a href="aria_thistlewood.html">aria_thistlewood</a></li>
                   <li><a href="stoneshaper_golem.html">stoneshaper_golem</a></li>
                   <li><a href="elara_nightshade.html">elara_nightshade</a></li>'''

        sorted_list = alphabetize_links(links)

        output_text(sorted_list)
    """
    link_pattern = r'<li><a href="([^"]+)"(?:\sclass="[^"]*")?>([^<]+)</a></li>'
    matches = re.findall(link_pattern, list_of_links)

    sorted_links = sorted(matches, key=lambda x: x[1])

    sorted_list = ""
    for link in sorted_links:
        if "img/" in link[1]:
            sorted_list += f'<li><a href="{link[0]}" class="image-index-link"><i class="fas fa-camera"></i> {link[1]}</a></li>\n'
        elif "/" in link[0]:
            sorted_list += f'<li><a href="{link[0]}" class="dir-index-link"><i class="fas fa-folder"></i> {link[1]}</a></li>\n'
        else:
            sorted_list += f'<li><a href="{link[0]}">{link[1]}</a></li>\n'

    return sorted_list


class MMORPDND:
    """
    A class for all the main MMORPDND features.
    """

    def __init__(self):
        """
        Initializes the MMORPDND instance.
        """


    def create_directories(self, path: str, structure: dict) -> None:
        """
        Recursively creates directories in the given path according to the structure specified in the dictionary.
        
        Args:
            path (str): The root path where directories will be created.
            structure (dict): A dictionary representing the structure of the directories to be created.
        """
        for key in structure:
            subpath = os.path.join(path, key)
            if not os.path.exists(subpath):
                os.makedirs(subpath)
                output_text(f"Created directory: {subpath}")
            if structure[key]:
                self.create_directories(os.path.join(path, key), structure[key])


    def create_index_files(self, directory=global_vars.root_dir):
        """
        Creates index files in the specified directory and all subdirectories.

        Args:
            directory (str): The directory path to start creating index files from. Defaults to global_vars.root_dir.

        This method traverses through all subdirectories and files starting from the specified directory and creates an
        index file named "index.html" in each directory that doesn't already have one.

        The method performs the following steps:
        1. Loop through all directories and files using `os.walk` starting from the specified directory.
        2. Check if an index file named "index.html" already exists in the current directory.
           If so, skip that directory.
        3. Check if the current directory matches any of the excluded directories defined in
           `global_vars.directories_to_exclude`. If so, skip that directory.
        4. Create an index.html file in the current directory.
        5. Write the HTML content to the index.html file, including the directory name in the title and header.

        Note: The title is set to "Index of [directory_name]" and the header to "Index of [display_path]",
        where display_path is the portion of the path starting at 'campaign'.
        """
        # Loop through all directories and files starting from the specified directory.
        for root, dirnames, filenames in os.walk(directory):
            # Create an index.html file in this directory if one does not exist.
            index_file_path = os.path.join(root, "index.html")

            # Skip this directory if index.html already exists.
            if os.path.exists(index_file_path):
                continue
            # Check if we are looking at a file in our exclude list.
            if any(exclude in index_file_path for exclude in global_vars.directories_to_exclude):
                continue

            # Create the index.html file and write the HTML content to it.
            directory_name = os.path.basename(root)
            # Extract the path starting from 'campaign' onward.
            campaign_index = root.find('campaign')  # Find the index where 'campaign' starts.
            if campaign_index != -1:  # Ensure 'campaign' is found.
                display_path = root[campaign_index:]  # Slice from 'campaign' to the end.
            else:
                display_path = root  # Fallback to the full path if 'campaign' is not found.
            with open(index_file_path, 'w') as f:
                f.write(f"<html>\n<head>\n<title>Index of {directory_name}</title>\n</head>\n<body>\n")
                f.write(f"<h1>Index of {display_path}</h1>\n</body>\n</html>\n")
            output_text(f"Created index file at {index_file_path}", option="success")


    def move_dir_items_to_end(self, string):
        """
        Moves directory items (lines containing "/index.html") to the end of the input string.

        This method takes a multi-line string as input and separates lines that contain "/index.html"
        (directory items) from other lines (non-directory items). It then rearranges the lines by moving
        the directory items to the end while maintaining the order of non-directory items.

        Args:
            string (str): The input multi-line string to be processed.

        Returns:
            str: A modified string with directory items moved to the end.

        Example:
            input_string = "Line 1\n/index.html\nLine 2\nLine 3\n/index.html"
            result = move_dir_items_to_end(input_string)
            # result will be "Line 1\nLine 2\nLine 3\n/index.html\n/index.html"
        """
        lines = string.split('\n')
        dir_items = []
        non_dir_items = []

        for line in lines:
            if "/index.html" in line:
                dir_items.append(line)
            else:
                non_dir_items.append(line)

        new_lines = non_dir_items + dir_items
        new_string = '\n'.join(new_lines)

        return new_string


    def move_img_items_to_end(self, string):
        """
        Moves items containing "img/" to the end of the string while preserving their original order.

        Args:
            string (str): A string containing items in the format '<li><a href="url">link_text</a></li>'.

        Returns:
            str: A new string with items containing "img/" moved to the end while preserving their original order.

        Example:
            >>> string = '''<li><a href="valen_shadowborn.html">valen_shadowborn</a></li>
            ...            <li><a href="kaelar_stormcaller.html">kaelar_stormcaller</a></li>
            ...            <li><a href="thorne_ironfist.html">thorne_ironfist</a></li>
            ...            <li><a href="foobar.html">img/foobar</a></li>
            ...            <li><a href="aria_thistlewood.html">img/aria_thistlewood</a></li>
            ...            <li><a href="stoneshaper_golem.html">stoneshaper_golem</a></li>
            ...            <li><a href="elara_nightshade.html">elara_nightshade</a></li>'''
            >>> new_string = move_img_items_to_end(string)
            >>> output_text(new_string)
            <li><a href="valen_shadowborn.html">valen_shadowborn</a></li>
            <li><a href="kaelar_stormcaller.html">kaelar_stormcaller</a></li>
            <li><a href="thorne_ironfist.html">thorne_ironfist</a></li>
            <li><a href="stoneshaper_golem.html">stoneshaper_golem</a></li>
            <li><a href="elara_nightshade.html">elara_nightshade</a></li>
            <li><a href="foobar.html">img/foobar</a></li>
            <li><a href="aria_thistlewood.html">img/aria_thistlewood</a></li>
        """
        lines = string.split('\n')
        img_items = []
        non_img_items = []

        for line in lines:
            if "img/" in line:
                img_items.append(line)
            else:
                non_img_items.append(line)

        new_lines = non_img_items + img_items
        new_string = '\n'.join(new_lines)

        return new_string


    def update_index_files(self, directory=global_vars.root_dir):
        """
        Updates all index files in the directory and subdirectories to include links to other files in the same
        directory.

        Args:
            directory (str): The directory path to update index files in. Defaults to global_vars.root_dir.

        The method performs the following steps:
        1. Collects all HTML index files in the specified directory and subdirectories, excluding any directories
           listed in `global_vars.directories_to_exclude`.
        2. For each index file found:
            - Reads the file data and identifies the HTML files (plus images, directories, mp3, and txt files)
              present in the same directory as the current index file.
            - If the index links div section does not exist in the file, it adds the div section just before the
              closing </body> tag.
            - Updates the index links by generating HTML code for each file in the directory (excluding the
              index.html file) and appending it to the index links div. The links are alphabetized, with directory
              and image links moved to the end.
            - Replaces the old index links section in the file with the updated index links div.
            - Writes the updated file data back to the file.
        """
        output_text("Updating index files...")

        # Get the list of all HTML index files in the directory and subdirectories.
        for root, dirnames, filenames in os.walk(directory):
            for file in filenames:

                # Check if we are looking at a file in our exclude list.
                if any(exclude in root for exclude in global_vars.directories_to_exclude):
                    continue

                if file.endswith("index.html"):
                    global_vars.all_index_files.append(os.path.join(root, file))

        # Loop through each index file found.
        for file in global_vars.all_index_files:

            # Check if the file still exists.
            if not os.path.isfile(file):
                output_text(f"File no longer exists: {file}", option="warning")
                continue

            with open(file, 'r+') as f:
                file_data = f.read()

                # Find all files to link (HTML files, images, directories, mp3, and txt files) in the same
                # directory as the current index file.
                dir_path = os.path.dirname(file)
                files_in_dir = []

                # Add each file to the list of files in that directory.
                for file_name in os.listdir(dir_path):
                    file_path = os.path.join(dir_path, file_name)
                    if file_name.endswith(".html") or is_image_file(file_name) or os.path.isdir(
                            file_path) or file_name.endswith(".mp3") or file_name.endswith(".txt"):
                        files_in_dir.append(file_name)

                # Create the index links div section if it does not exist.
                index_links_pattern = r'<div\s+class\s*=\s*["\']indexLinks["\']\s*>.*?</div>'
                index_links_match = re.search(index_links_pattern, file_data, re.DOTALL)
                if not index_links_match:
                    index_links_div = '<div class="indexLinks"><ul></ul></div>'
                    file_data = re.sub(r'</body>', index_links_div + '\n</body>', file_data)

                # Update the index links.
                index_links_div_pattern = r'<div\s+class\s*=\s*["\']indexLinks["\']\s*><ul>'
                index_links_div_match = re.search(index_links_div_pattern, file_data, re.DOTALL)
                index_links_div = index_links_div_match.group(
                    0) if index_links_div_match else '<div class="indexLinks"><ul>'
                index_links = ''
                for file_n in files_in_dir:
                    if file_n != 'index.html':
                        link_text = file_n.replace('.html', '').replace('_', " ")
                        file_path = os.path.join(dir_path, file_n)
                        if os.path.isdir(file_path):
                            if file_n == "img":
                                for image in os.listdir(file_path):
                                    if is_image_file(image):
                                        img_link = "img/" + image
                                        link = f'<li><a href="{img_link}" class="image-index-link">{img_link}</a></li>'
                                        index_links += f'{link}\n'
                                continue
                            else:
                                dir_link = file_n + "/index.html"
                                link = f'<li><a href="{dir_link}" class="dir-index-link">{link_text}</a></li>'
                        else:
                            link = f'<li><a href="{file_n}">{link_text}</a></li>'
                        index_links += f'{link}\n'

                index_links = alphabetize_links(index_links)
                index_links = self.move_dir_items_to_end(index_links)
                index_links = self.move_img_items_to_end(index_links)

                # Replace the index links in the file.
                updated_data = re.sub(index_links_pattern, index_links_div + '\n' + index_links + '</ul></div>',
                                      file_data, flags=re.DOTALL)

                # Write the updated file data back to the file.
                f.seek(0)
                f.write(updated_data)
                f.truncate()
                output_text(f"{file} updated")
        output_text("All index.html files updated.")


    def update_headers(self, directory=global_vars.root_dir):
        """
        Updates the headers of HTML files in the specified directory and its subdirectories to match a predefined
        template.

        Args:
            directory (str): The directory path to update the HTML files in. Defaults to global_vars.root_dir.

        This method performs the following steps:
        1. Loop through all HTML files in the specified directory and its subdirectories.
        2. For each HTML file found that does not contain "template" in its filename:
            - Check if the file is in the list of directories to exclude.
            - Read the contents of the HTML file.
            - Read the contents of the header template file.
            - Replace the header section in the HTML file with the contents of the template.
            - Generate a title based on the filename and replace the title section in the HTML file.
            - Determine the relative path to the CSS file.
            - Calculate the number of subdirectories between the HTML file and the CSS file.
            - Create the correct link path for the CSS file.
            - Replace the placeholder in the HTML file with the link to the CSS file.
            - Overwrite the HTML file with the updated contents.

        Note: The method relies on regular expressions for pattern matching and modification.
        """
        # Loop through all HTML files in the current directory and its subdirectories.
        for root, dirnames, filenames in os.walk(directory):
            for filename in filenames:
                # Process HTML files, skipping template files.
                if filename.endswith(".html") and "template" not in filename:
                    # Get the path to the HTML file.
                    file_path = os.path.join(root, filename)

                    # Check if we are looking at a file in our exclude list.
                    if any(exclude in file_path for exclude in global_vars.directories_to_exclude):
                        continue

                    with open(file_path, "r") as f:
                        contents = f.read()

                    # Read the contents of the template file.
                    with open(global_vars.header_template_file, "r") as f:
                        template = f.read()

                    # Replace the header section with the contents of the template.
                    contents = re.sub(global_vars.header_regex, template, contents)

                    title = "<title>" + filename.split('.')[0].replace('_', ' ') + "</title>"
                    output_text(f"title: {title}")

                    # Replace the title with one generated from the file name.
                    contents = re.sub(global_vars.title_regex, title, contents)

                    # Determine the relative path to the CSS file.
                    css_relative_path = os.path.relpath(global_vars.css_path, start=root)

                    # Determine the number of subdirectories between the HTML file and the CSS file.
                    num_subdirs = css_relative_path.count(os.sep) - 1

                    # Create the correct link path for the CSS file.
                    link_path = "../" * num_subdirs + global_vars.css_path

                    # Replace the placeholder with the link to the CSS file.
                    contents = contents.replace("%OPENAICSS%", f'<link href="{link_path}" rel="stylesheet"/>')

                    # Overwrite the HTML file with the updated contents.
                    with open(file_path, "w") as f:
                        f.write(contents)

                    output_text(f"Updated head and css in {file_path}")


    def update_navigation(self, directory=global_vars.root_dir):
        """
        Updates the navigation block of HTML files in the specified directory and its subdirectories to match a
        predefined template.

        Args:
            directory (str): The directory path to update the HTML files in. Defaults to global_vars.root_dir.

        This method performs the following steps:
        1. Loop through all HTML files in the specified directory and its subdirectories.
        2. For each HTML file found that does not contain "template" in its filename:
            - Check if the file is in the list of directories to exclude.
            - Read the contents of the HTML file.
            - Read the contents of the navigation template file.
            - Find the navigation block in the original HTML file using a regular expression.
            - If a navigation block is found:
                - Replace the navigation block in the HTML file with the contents of the template.
                - Write the modified HTML back to the file.
            - If no navigation block is found:
                - Insert the navigation contents at the start of the body tag in the HTML file.
                - Overwrite the file with the updated contents.

        Note: The method relies on regular expressions for pattern matching and modification.
        """
        # Loop through all files in the directory and subdirectories.
        for root, dirnames, filenames in os.walk(directory):
            for filename in filenames:
                if filename.endswith(".html") and "template" not in filename:
                    # Get the path to the HTML file.
                    file_path = os.path.join(root, filename)

                    # Check if we are looking at a file in our exclude list.
                    if any(exclude in file_path for exclude in global_vars.directories_to_exclude):
                        continue

                    output_text(f"Processing file: {file_path}")

                    # Read the original contents of the file in.
                    with open(file_path, "r") as file:
                        contents = file.read()

                    # Open the nav template file and read the contents.
                    with open(global_vars.nav_template_file, "r") as file:
                        nav_contents = file.read()

                    # Find the navigation block in the original HTML file.
                    navRegex = re.compile(r'<div class="navigation">(.*?)</div>', re.DOTALL)
                    navMatch = navRegex.search(contents)

                    if navMatch:
                        output_text(" -- Found navigation block")
                        # Replace the navigation block with the contents of the template.
                        contents = contents.replace(navMatch.group(0), nav_contents)

                        # Write the modified HTML back to the file.
                        with open(file_path, 'w') as f:
                            f.write(contents)

                        output_text(" -- Replaced navigation block!")
                    else:
                        output_text(" -- Navigation block not found!")

                        # Insert the nav contents at the start of the body tag.
                        new_contents = contents.replace("<body>", f"<body>\n{nav_contents}")

                        # Overwrite the file with the new contents.
                        with open(file_path, "w") as file:
                            file.write(new_contents)

                        output_text(" -- Inserted nav contents at the start of the body tag")
                        

    def beautify_files(self, directory=global_vars.root_dir):
        """
        Beautifies HTML and CSS files in the specified directory and its subdirectories.

        Args:
            directory (str): The directory path to beautify the files in. Defaults to global_vars.root_dir.

        This method performs the following steps:
        1. Copies the directories_to_exclude list and removes the template and CSS directories from it.
        2. Loops through all files and subdirectories in the specified directory.
        3. For each HTML or CSS file found (excluding those in the modified directories_to_exclude list):
            - Constructs the file path.
            - Checks if the file is an HTML or CSS file, and skips it if not.
            - Reads the contents of the file.
            - If the file is an HTML file:
                - Uses BeautifulSoup to parse the HTML and prettify it.
            - If the file is a CSS file:
                - Uses cssbeautifier to prettify the CSS code.
            - Writes the prettified code back to the file.

        Note: The method relies on BeautifulSoup for HTML parsing and prettifying, and cssbeautifier for CSS
        prettifying.

        Example usage:
            navigator = MMORPDND()
            navigator.beautify_files()
        """
        # Copy the exclude list and remove the templates and css entries so those files get processed.
        modified_directories_to_exclude = global_vars.directories_to_exclude[:]
        if "templates" in modified_directories_to_exclude:
            modified_directories_to_exclude.remove("templates")

        if "css" in modified_directories_to_exclude:
            modified_directories_to_exclude.remove("css")

        # Loop through all files and subdirectories in the directory.
        for root, dirnames, filenames in os.walk(directory):
            # Loop through all files in the current directory.
            for file in filenames:
                file_path = os.path.join(root, file)

                # Check if we are looking at a file in our exclude list.
                if any(exclude in file_path for exclude in modified_directories_to_exclude):
                    continue

                if not file.endswith(".html") and not file.endswith(".css"):
                    continue

                # Read in the contents of the file.
                output_text(f"file_path : {file_path}")
                with open(file_path, "r") as f:
                    contents = f.read()

                # HTML files.
                if file.endswith(".html"):
                    # Use BeautifulSoup to parse the HTML and prettify it.
                    soup = BeautifulSoup(contents, "html.parser")
                    prettified_content = soup.prettify()

                    # This section fixes a bug where prettifying added spaces and newlines before the commas.
                    prettified_content = re.sub(r'[\s\n]+,', ',', prettified_content)
                    prettified_content = re.sub(r'[\s\n]+</a>,', '</a>,', prettified_content)

                # CSS files.
                elif file.endswith(".css"):
                    # Use cssbeautifier to prettify the CSS code.
                    prettified_content = beautify(contents)

                # Write the prettified code back to the file.
                with open(file_path, "w") as f:
                    f.write(prettified_content)

                output_text(f"File {file_path} has been prettified.")
                

    def find_all_html_files(self, directory=global_vars.root_dir):
        """
        Finds all HTML files (not index.html files) in a directory and its subdirectories.

        Args:
            directory (str): The directory to search. Defaults to global_vars.root_dir.

        Returns:
            A list of dictionaries containing the name (without extension), name (with extension), and full path
            of each HTML file found.
        """
        html_files = []
        for root, dirnames, filenames in os.walk(directory):
            for filename in filenames:
                file_path = os.path.join(root, filename)

                # Check if we are looking at a file in our exclude list.
                if any(exclude in file_path for exclude in global_vars.directories_to_exclude):
                    continue

                if filename.endswith('.html') and "index.html" not in filename:
                    name_no_ext = os.path.splitext(filename)[0]
                    html_files.append({
                        'name_no_ext': name_no_ext,
                        'name_with_ext': filename,
                        'full_path': file_path
                    })
        return html_files
        
        
    def get_all_html_files(self, root_folder):
        """
        Recursively find all HTML files in the given root folder. Slightly different than 
        find_all_html_files() as this method includes index.html files.

        Args:
            root_folder (str): The root directory to search for HTML files.

        Returns:
            list: A list of file paths to all HTML files found.
        """
        return glob.glob(os.path.join(root_folder, '**', '*.html'), recursive=True)


    def is_valid_link(self, link, base_path):
        """
        Check if the given link is valid by considering the base path of the current HTML file.

        Args:
            link (str): The relative link to check.
            base_path (str): The base directory path of the current HTML file.

        Returns:
            bool: True if the link points to an existing file, False otherwise.
        """
        return os.path.isfile(os.path.join(base_path, link))


    def remove_broken_links_from_html_file(self, file_path):
        """
        Parse an HTML file, identify and remove invalid local links while preserving link text, 
        and print warnings for removed links.
    
        Args:
            file_path (str): The file path of the HTML file to process.

        Notes:
            - Skips links starting with 'http://', 'https://', containing '/music/', or equal to '#'.
            - Invalid links are removed by unwrapping <a> tags, keeping the enclosed text.
            - Uses the is_valid_link method to determine link validity.
            - Modifies the original file if invalid links are found.
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                soup = BeautifulSoup(file, 'html.parser')
        except IOError as e:
            output_text(f"Failed to read {file_path}: {e}", option="error")
            return

        base_path = os.path.dirname(file_path)
        invalid_links = []
        
        for tag in soup.find_all('a', href=True):
            link = tag['href']
            
            # Skip music links, web links, and navigation links.
            if link == "#" or "/music/" in link or link.startswith(('http://', 'https://')):
                continue
                
            if not self.is_valid_link(link, base_path):
                invalid_links.append(link)
                tag.unwrap()  # Remove the link but keep the text.

        if invalid_links:
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(str(soup))
            for link in invalid_links:
                output_text(f"Invalid link {link} found and removed from {file_path}", option="warning")


    def remove_broken_links(self, root_folder=global_vars.root_dir):
        """
        Process all HTML files in a directory to remove invalid local links and print warnings for removed links.
        
        Args:
            root_folder (str, optional): The root directory containing all HTML files. Defaults to global_vars.root_dir.

        Notes:
            - Uses get_all_html_files to retrieve HTML files from the root directory.
            - Skips files in directories listed in global_vars.directories_to_exclude.
            - Delegates link removal to remove_broken_links_from_html_file.
        """    
        html_files = self.get_all_html_files(root_folder)
        
        for html_file in html_files:        
            # Check if we are looking at a file in our exclude list.
            if any(exclude in html_file for exclude in global_vars.directories_to_exclude):
                continue                
            try:
                self.remove_broken_links_from_html_file(html_file)
            except Exception as e:
                output_text(f"Failed to process {html_file}: {e}", option="error")    


    def update_html_links(self, directory=global_vars.root_dir):
        """
        Update HTML files by linking occurrences of file names in body text to their corresponding files.
        
        Args:
            directory (str, optional): The directory to search for HTML files. Defaults to global_vars.root_dir.

        Notes:
            - Retrieves HTML files using find_all_html_files.
            - Skips files containing '_public' in their path.
            - Searches body text for file names (and variations like plurals) from the retrieved files.
            - Replaces matches with <a> tags linking to the relative file paths.
            - Prints progress and updates using output_text.
        """
        html_files = self.find_all_html_files(directory)        

        # Sort html_files by length, longest file names first for linking names. This fixes a bug with
        # file names that contain others not being the primary link chosen.
        search_words = sorted(html_files, key=lambda x: len(x['name_no_ext']), reverse=True)
        
        # Keep track of which number we're on.
        index = 0        
        # Get the total number of items in html_files.
        total = len(html_files)
        # Calculate the width for the progress display (based on the total number of items).
        width = len(str(total))
        
        # Search the body text of each HTML file for the search strings.
        for file_info in html_files:
            index += 1
            
            # Calculate the percentage.
            percentage = int(index / total * 100.0)
            
            # Format the progress with padding based on total number of files.
            output_text(f"({index:0{width}}/{total:0{width}} {percentage:3}%) Parsing {file_info['full_path']} for link updates!")
            file_path = file_info['full_path']
            
            if "_public" in file_path:
                continue

            # Read in the contents of the file.
            with open(file_path, 'r') as f:
                content = f.read()

            # Use regular expressions to find the body text of the HTML file.
            body_match = re.search("<body.*?>(.*?)</body>", content, flags=re.DOTALL)
            if body_match:
                body_text = body_match.group(1)
                # Search the body text for each search string.
                for search_word in search_words:
                    search_string = search_word['name_no_ext']                    
                    
                    # Skip the public files.
                    if "_public" in search_string:
                        continue

                    # No need to link it if it's the current file.
                    if search_string == file_info['name_no_ext']:
                        continue

                    # Define the patterns to search for.
                    patterns = []
                    # Each pattern matches the word (case-insensitive) as a standalone word, with word
                    # boundaries so it is not part of a larger word. The lookarounds prevent matches
                    # inside HTML tags or attributes, URLs or file paths, and existing anchor text.
                    patterns.append(
                        r'(?ix)(?<![-/">])(?<!>)\b{}\b(?<![-/.])(?![^<]*<\/a>)'.format(re.escape(search_string)))
                    patterns.append(r'(?ix)(?<![-/">])(?<!>)\b{}\b(?<![-/.])(?![^<]*<\/a>)'.format(
                        re.escape(search_string.replace('_', ' '))))
                    # Search for the plural strings too.
                    if not search_string.endswith('s'):
                        patterns.append(r'(?ix)(?<![-/">])(?<!>)\b{}\b(?<![-/.])(?![^<]*<\/a>)'.format(
                            re.escape(search_string.replace('_', ' ') + 's')))
                        patterns.append(r'(?ix)(?<![-/">])(?<!>)\b{}\b(?<![-/.])(?![^<]*<\/a>)'.format(
                            re.escape(search_string.replace('_', ' ') + '\'s')))
                        patterns.append(r'(?ix)(?<![-/">])(?<!>)\b{}\b(?<![-/.])(?![^<]*<\/a>)'.format(
                            re.escape(search_string + 's')))
                        patterns.append(r'(?ix)(?<![-/">])(?<!>)\b{}\b(?<![-/.])(?![^<]*<\/a>)'.format(
                            re.escape(search_string + '\'s')))
                    else:
                        patterns.append(r'(?ix)(?<![-/">])(?<!>)\b{}\b(?<![-/.])(?![^<]*<\/a>)'.format(
                            re.escape(search_string.replace('_', ' ') + '\'')))
                        patterns.append(r'(?ix)(?<![-/">])(?<!>)\b{}\b(?<![-/.])(?![^<]*<\/a>)'.format(
                            re.escape(search_string.replace('_', ' ') + 'es')))
                        patterns.append(r'(?ix)(?<![-/">])(?<!>)\b{}\b(?<![-/.])(?![^<]*<\/a>)'.format(
                            re.escape(search_string + '\'')))
                        patterns.append(r'(?ix)(?<![-/">])(?<!>)\b{}\b(?<![-/.])(?![^<]*<\/a>)'.format(
                            re.escape(search_string + 'es')))

                    # Search through all possible patterns.
                    for pattern in patterns:
                        search_string_match = re.search(pattern, body_text, flags=re.DOTALL | re.VERBOSE)
                        if search_string_match:
                            output_text(" -- {0} found in {1}".format(search_string, file_path))
                            link_path = get_relative_path(file_path, search_word['full_path'])

                            # Replace the search string with the new string.
                            new_string = "<a href=\"{0}\">{1}</a>".format(link_path, search_string.replace('_', ' '))
                            new_body_text = re.sub(pattern, new_string, body_text)
                            body_text = new_body_text
                            body_tags = re.search("<body(.*?)>", content, flags=re.DOTALL)
                            content = re.sub(r"<body[^>]*>(.*?)</body>", "<body>" + new_body_text + "</body>", content,
                                             flags=re.DOTALL)
                            content = re.sub(r"<body>", "<body" + body_tags.group(1) + ">", content, flags=re.DOTALL)
                            output_text(" -- Replacing {0} with {1}".format(search_string, new_string))

                            # Write the modified content back to the file.
                            with open(file_path, "w") as f:
                                f.write(content)


    def publicize_file(self, file_path):
        """
        Removes the navigation bar from an HTML file and saves the modified content.
        This will save the updated content to a file with '_public' appended before
        the .html extension.
        
        Note: This method assumes that the file is an HTML file.

        Args:
            file_path (str): The path to the HTML file to be processed.

        Returns:
            The path of the output file.
        """
        # Read the content of the HTML file.
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

        # Parse the HTML content.
        soup = BeautifulSoup(content, 'lxml')

        # Find the navigation bar.
        nav_bar = soup.find('div', class_='navigation')

        # Remove the navigation bar if it exists.
        if nav_bar:
            nav_bar.decompose()

        output_file = file_path[0:-5] + "_public.html"
        # Write the modified HTML to the output file.
        with open(output_file, 'w', encoding='utf-8') as file:
            file.write(str(soup))
            
        return output_file


    def remove_links(self, public_file_path):
        """
        Update or remove all <a> tags in an html file. If a public version of the linked file exists,
        update the link to point to the public file. Otherwise, remove the link entirely.

        Args:
            public_file_path (str): The path to the public HTML file to update.
        """
        # Read the content of the HTML file.
        with open(public_file_path, 'r', encoding='utf-8') as file:
            content = file.read()

        # Parse the HTML content.
        soup = BeautifulSoup(content, 'lxml')

        # Get the directory of the original file.
        original_dir = os.path.dirname(public_file_path)
        
        for a_tag in soup.find_all('a'):
            href = a_tag.get('href')
            if href and href.endswith('.html'):
                # Skip the already public links.
                if "_public" in href:
                    print(f"Ignoring link for {href}")
                    continue
                    
                # Construct the public version filename.
                public_version = href[:-5] + '_public.html'
                public_path = os.path.join(original_dir, public_version)

                if os.path.exists(public_path):
                    print(f"Public link exists for {public_path}")
                    # Update the href to the public version.
                    a_tag['href'] = public_version
                else:                
                    print(f"Removing link for {href}")
                    # Remove the link but keep the text.
                    a_tag.replace_with(a_tag.text)    
                    
        # Write the modified HTML back to the file.
        with open(public_file_path, 'w', encoding='utf-8') as file:
            file.write(str(soup))


    def get_file_list(self, public_files_list):
        """
        Process a text file containing a list of HTML file paths and returns the list of valid files.

        Args:
            public_files_list (str): The path to the text file containing the list of HTML files.

        Returns:
            list: The list of files to process.
        """
        files = []
        
        # Read the list of filenames from the file.
        with open(public_files_list, 'r', encoding='utf-8') as file:
            file_list = file.readlines()

        # Process each file in the list.
        for file_path in file_list:
            if "#" == file_path[0] or file_path.strip() == 0:
                continue
            # Strip whitespace and make the path relative to the root directory.
            file_path = os.path.join(global_vars.root_dir, file_path.strip())

            # Check if the file exists.
            if os.path.exists(file_path):
                print(f'File found: {file_path}')
                files.append(file_path)
            else:
                print(f'File not found: {file_path}')
        
        return files


    def create_public_files_list(self, directory=global_vars.root_dir):
        """
        Creates a public files list for the test pipeline if one does not already exist.

        The list points at dummy files created by the test pipeline plus one path that does not exist, so both the
        found and not-found branches of get_file_list are exercised. An existing list is never overwritten, so a
        test root that already has its own list keeps using it.

        Args:
            directory (str): The root directory to create the list in. Defaults to global_vars.root_dir.
        """
        # Path to the text file containing the list of HTML files, relative to the given root directory.
        public_files_list = os.path.join(directory, 'templates', 'lists', 'public_files.list')

        # Check if the file already exists.
        if os.path.exists(public_files_list):
            output_text(f'Public files list already exists: {public_files_list}')
            return

        # Create the list with dummy file paths plus one path that does not exist.
        os.makedirs(os.path.dirname(public_files_list), exist_ok=True)
        with open(public_files_list, 'w', encoding='utf-8') as list_file:
            list_file.write('# Auto-generated by the test pipeline. File paths are relative to the root directory.\n')
            list_file.write('campaign/notes/notes_0.html\n')
            list_file.write('campaign/lore/lore_0.html\n')
            list_file.write('campaign/notes/does_not_exist.html\n')
        output_text(f'Generated public files list: {public_files_list}', option='note')


    def publicize_files(self):
        """
        Creates public copies of the files listed in templates/lists/public_files.list.

        Each listed file gets a '_public.html' copy with its navigation removed and its links
        updated to point to public copies or removed.
        """
        
        # Path to the text file containing the list of HTML files, relative to the root directory.
        public_files_list = os.path.join(global_vars.root_dir, 'templates', 'lists', 'public_files.list')
        
        # Check if the file exists.
        if os.path.exists(public_files_list):
            output_text(f'Public Files list file: {public_files_list}')

            # Process the files listed in the file.
            files = self.get_file_list(public_files_list)
            
            # Store a list of the public files.
            public_files = []
            
            # First, publicize the files.
            for file in files:
                public_file = self.publicize_file(file)
                public_files.append(public_file)
                
            output_text(f"public_files: {public_files}")
            
            # Now go through and remove all links.
            for file in public_files:
                self.remove_links(file)
        else:
            output_text(f'ERROR: Please create a public files list named {public_files_list}', "error")


class MMORPDND_GUI:
    """
    Class to store GUI functions and operations.
    """

    def __init__(self):
        """
        Initialization method.
        Creates and configures the GUI window, sets up menu bar, and defines button styles.
        """
        self.mmorpdnd = MMORPDND()
        self.gui = tk.Tk()
        self.gui.title("MMORPDND")
        self.gui.geometry("300x500")

        # Set the background color to black.
        self.gui.configure(bg="black")

        # Load icon image.
        # TEMPORARY: commented out while images are removed from the local copy to save space.
        # icon = PhotoImage(file='{}/mmorpdnd.png'.format(global_vars.root_dir))
        # Set icon image.
        # self.gui.tk.call('wm', 'iconphoto', self.gui._w, icon)

        # Create the menu bar.
        menubar = tk.Menu(self.gui)
        # Create a file menu and add it to the menu bar.
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Exit", command=self.gui.quit)

        blue_button_style = {"font": ("Arial", 14), "bg": "#4287f5", "fg": "#ffffff", "activebackground": "#ffffff",
                             "activeforeground": "#4287f5"}

        red_button_style = {"font": ("Arial", 14), "bg": "#f54251", "fg": "#ffffff", "activebackground": "#ffffff",
                            "activeforeground": "#f54251"}

        test_all_button = tk.Button(self.gui, text="Test All", command=self.test_all, **red_button_style)
        test_all_button.pack(pady=5)

        update_all_button = tk.Button(self.gui, text="Update All", command=self.update_all, **red_button_style)
        update_all_button.pack(pady=5)

        create_directories_button = tk.Button(self.gui, text="Create Directories", command=self.create_directories,
                                              **blue_button_style)
        create_directories_button.pack(pady=5)

        create_dummy_html_files_button = tk.Button(self.gui, text="Create Dummy HTML Files",
                                                   command=self.create_dummy_html_files, **blue_button_style)
        create_dummy_html_files_button.pack(pady=5)

        create_index_files_button = tk.Button(self.gui, text="Create Index Files", command=self.create_index_files,
                                              **blue_button_style)
        create_index_files_button.pack(pady=5)

        update_index_links_button = tk.Button(self.gui, text="Update Index File Links", command=self.update_index_links,
                                              **blue_button_style)
        update_index_links_button.pack(pady=5)

        update_headers_button = tk.Button(self.gui, text="Update HTML Headers", command=self.update_headers,
                                          **blue_button_style)
        update_headers_button.pack(pady=5)

        update_navigation_button = tk.Button(self.gui, text="Update Navigation Blocks", command=self.update_navigation,
                                             **blue_button_style)
        update_navigation_button.pack(pady=5)

        remove_broken_links_button = tk.Button(self.gui, text="Remove Broken Links", command=self.remove_broken_links,
                                             **blue_button_style)
        remove_broken_links_button.pack(pady=5)

        update_html_links_button = tk.Button(self.gui, text="Update Links", command=self.update_html_links,
                                             **blue_button_style)
        update_html_links_button.pack(pady=5)

        beautify_files_button = tk.Button(self.gui, text="Beautify Files", command=self.beautify_files,
                                          **blue_button_style)
        beautify_files_button.pack(pady=5)

        beautify_files_button = tk.Button(self.gui, text="Publicize Files", command=self.publicize_files,
                                          **blue_button_style)
        beautify_files_button.pack(pady=5)


    def run(self):
        """
        This method will run/open the GUI.
        """
        self.gui.mainloop()


    def test_all(self):
        """
        This method will update all files, plus dummy HTML file creation, for testing.

        Like update_all, this operates on the configured root directory (global_vars.root_dir). Passing the
        -d/--directory command line option therefore points the entire test pipeline, including dummy file creation
        and publicization, at a copy of the repo such as a campaign_test directory, letting the test pipeline run in
        parallel with production file generation.

        Each pipeline step is timed, and the metrics are appended to logs/test_run_timings.log in the script
        directory together with the date and time of the run, so runs can be compared when working on performance.

        If the test root has no templates/lists/public_files.list, one is generated pointing at dummy files (plus one
        nonexistent path), so publicize_files is exercised without the list having to be committed.
        """
        # Time each pipeline step so runs can be compared when working on performance improvements.
        step_timings = {}

        def timed(step_name, step_function):
            step_start = time.perf_counter()
            step_function()
            step_timings[step_name] = round(time.perf_counter() - step_start, 2)

        run_start = time.perf_counter()

        timed("create_directories", self.create_directories)
        timed("create_dummy_html_files", self.create_dummy_html_files)
        timed("create_index_files", self.create_index_files)
        timed("update_index_links", self.update_index_links)
        timed("update_headers", self.update_headers)
        timed("update_navigation", self.update_navigation)
        timed("remove_broken_links", self.remove_broken_links)
        timed("update_html_links", self.update_html_links)
        timed("beautify_files", self.beautify_files)
        timed("create_public_files_list", self.create_public_files_list)
        timed("publicize_files", self.publicize_files)

        total_time = round(time.perf_counter() - run_start, 2)

        # Count the HTML files the pipeline processed so timings can be compared between trees of different sizes.
        html_file_count = 0
        for root, dirnames, filenames in os.walk(global_vars.root_dir):
            html_file_count += len([file_name for file_name in filenames if file_name.endswith(".html")])

        # Append the run metrics to the timing log with the date and time of the run.
        log_dir = os.path.join(global_vars.script_dir, "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_path = os.path.join(log_dir, "test_run_timings.log")
        with open(log_path, "a", encoding="utf-8") as log_file:
            log_file.write(f"Run: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            log_file.write(f"Root: {global_vars.root_dir}\n")
            log_file.write(f"HTML files: {html_file_count}\n")
            for step_name, step_time in step_timings.items():
                log_file.write(f"{step_name}: {step_time}s\n")
            log_file.write(f"TOTAL: {total_time}s\n\n")

        output_text(f"Total test run time: {total_time}s", option="note")
        output_text(f"Test run metrics written to {log_path}", option="note")
        output_text("...Finished test for all files!", option="success")


    def update_all(self):
        """
        This method will update all files.

        Note: The order of these calls matter!
        """
        self.create_directories()
        self.create_index_files()
        self.update_index_links()
        self.update_headers()
        self.update_navigation()
        self.remove_broken_links()
        self.update_html_links()
        self.beautify_files()
        self.publicize_files()
        output_text("...Finished updating all files!", option="success")


    def create_directories(self, directory=None):
        directory = directory or global_vars.root_dir
        self.mmorpdnd.create_directories(directory, global_vars.directory_structure)

    def create_dummy_html_files(self, directory=None):
        directory = directory or global_vars.root_dir
        create_dummy_html_files(directory)

    def create_index_files(self, directory=None):
        directory = directory or global_vars.root_dir
        self.mmorpdnd.create_index_files(directory)

    def update_index_links(self, directory=None):
        directory = directory or global_vars.root_dir
        self.mmorpdnd.update_index_files(directory)

    def update_headers(self, directory=None):
        directory = directory or global_vars.root_dir
        self.mmorpdnd.update_headers(directory)

    def update_navigation(self, directory=None):
        directory = directory or global_vars.root_dir
        self.mmorpdnd.update_navigation(directory)

    def beautify_files(self, directory=None):
        directory = directory or global_vars.root_dir
        self.mmorpdnd.beautify_files(directory)

    def remove_broken_links(self, directory=None):
        directory = directory or global_vars.root_dir
        self.mmorpdnd.remove_broken_links(directory)

    def update_html_links(self, directory=None):
        directory = directory or global_vars.root_dir
        self.mmorpdnd.update_html_links(directory)

    def create_public_files_list(self, directory=None):
        directory = directory or global_vars.root_dir
        self.mmorpdnd.create_public_files_list(directory)
        
    def publicize_files(self):
        self.mmorpdnd.publicize_files()
    	

def main():
    # The test pipeline creates dummy files and rewrites HTML, so never let it run against the production tree.
    if args.test and not args.directory:
        parser.error('-t/--test requires -d/--directory (e.g. a campaign_test copy) so the test pipeline does not '
                     'run against production files.')

    # Apply the optional root directory override before anything else uses it.
    if args.directory:
        global_vars.root_dir = os.path.abspath(args.directory)

    gui = MMORPDND_GUI()

    if args.test:
        gui.test_all()
        exit(0)
    elif args.update:
        gui.update_all()
        exit(0)
    elif args.remove:
        gui.remove_broken_links()
        exit(0)
    else:
        parser.print_help()

    gui.run()


if __name__ == '__main__':
    import tkinter as tk
    from tkinter import PhotoImage
    from cssbeautifier import beautify
    from bs4 import BeautifulSoup
    
    # Move the args here so they are not run when importing this script as a package/module for testing.
    parser = argparse.ArgumentParser(description='MMORPDND Tools and apps.')
    parser.add_argument('-t', '--test', action='store_true', help='Runs the test-all feature then exits.')
    parser.add_argument('-d', '--directory', help='Sets the root directory to run against. Defaults to the current '
                                                  'working directory.')
    parser.add_argument('-u', '--update', action='store_true', help='Runs the update_all feature then exits.')
    parser.add_argument('-r', '--remove', action='store_true', help='Runs the remove_broken_links feature then exits.')
    

    args = parser.parse_args()
    
    main()
