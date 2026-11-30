#!/usr/bin/env python3
"""
@file reset_all_files.py
@author Antonius Torode
@date 08/30/2023

Resets the repository to a state where all content can be regenerated from the source files.
"""
import filecmp
import os
import shutil
import sys

from mmorpdnd_tools import output_text


def report_duplicate(source_path, dest_path):
    """
    Handle a name collision between a source file and an existing destination file.

    Identical content is safe to discard, so the source file is deleted after reporting it as a warning.
    Different content is reported as an error since one of the two files is likely stale, and both files
    are kept so the conflict can be resolved manually.

    Args:
        source_path (str): The path of the file that was about to be moved.
        dest_path (str): The path of the existing file it collided with.

    Returns:
        bool: True if the source file was deleted as an identical duplicate, False if the conflict was kept.
    """
    if filecmp.cmp(source_path, dest_path, shallow=False):
        output_text(f"Identical duplicate deleted: {source_path} (same content as {dest_path}).",
                    option="warning")
        os.remove(source_path)
        return True
    output_text(f"Name collision with different content left in place: {source_path} "
                f"(conflicts with {dest_path}).", option="error")
    return False


def move_images(source_dir, dest_dir):
    """
    Move images from the img directories under a source directory to a destination directory.

    If an image with the same name already exists in the destination directory, the duplicate is reported
    through report_duplicate: identical content is deleted, different content is left in place for manual
    resolution.

    Args:
        source_dir (str): The path to the source directory.
        dest_dir (str): The path to the destination directory.
    """
    output_text(f"Running move_images({source_dir}, {dest_dir})", option="note")
    # Traverse through the directory tree rooted at source_dir
    for root, _, files in os.walk(source_dir):
        # Check if the current directory is the 'img' folder
        if os.path.basename(root) == 'img':
            output_text(f"Detected image directory: {root}", option="note")
            # Iterate over the files in the 'img' folder
            for img_file in files:
                # Check if the file is an image (png, jpg, jpeg, gif)
                if img_file.lower().endswith((".png", ".jpg", ".jpeg", ".gif")):
                    # Construct the source and destination paths for the image file
                    source_path = os.path.join(root, img_file)
                    dest_path = os.path.join(dest_dir, img_file)
                    # Report and handle same-named images that already exist at the destination
                    if os.path.exists(dest_path):
                        report_duplicate(source_path, dest_path)
                        continue
                    # Perform the move operation
                    shutil.move(source_path, dest_path)
                    output_text(f"Moved: {source_path} -> {dest_path}", option="success")
                else:
                    output_text(f"Skipping non-image file: {img_file}", option="warning")


def delete_html_files(directory):
    """
    Delete all .html files in a directory and its subdirectories.

    Args:
        directory (str): The path to the directory.
    """
    output_text(f"Running delete_html_files({directory})", option="note")
    # Traverse through the directory tree rooted at directory
    for root, _, files in os.walk(directory):
        # Iterate over the files in the directory
        for html_file in files:
            # Check if the file is an HTML file
            if html_file.lower().endswith(".html"):
                # Construct the path to the HTML file
                file_path = os.path.join(root, html_file)
                # Delete the HTML file
                os.remove(file_path)
                output_text(f"Deleted: {file_path}", option="success")


def move_input_files(source_dir, dest_dir):
    """
    Move .input or .char files from a source directory to a destination directory.

    Args:
        source_dir (str): The path to the source directory.
        dest_dir (str): The path to the destination directory.
    """
    output_text(f"Running move_input_files({source_dir}, {dest_dir})", option="note")
    # Ensure destination directory exists
    if not os.path.exists(dest_dir):
        os.makedirs(dest_dir)

    # Traverse through the directory tree rooted at source_dir
    for root, _, files in os.walk(source_dir):
        # Iterate over files in the current directory
        for file in files:
            # Check if the file ends with ".input" or ".char"
            if file.lower().endswith((".input", ".char")):
                # Construct source and destination paths
                source_path = os.path.join(root, file)
                dest_path = os.path.join(dest_dir, file)
                # Move the file
                shutil.move(source_path, dest_path)
                output_text(f"Moved: {source_path} -> {dest_path}", option="success")


if __name__ == "__main__":
    # Get the directory of the current script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # Define the path to the campaign directory relative to the script directory
    campaign_dir = os.path.join(script_dir, "..", "campaign")
    # Define the destination directory for images relative to the script directory
    dest_img_dir = os.path.join(script_dir, "img")
    # Define the trash directory relative to the script directory
    trash_dir = os.path.join(script_dir, "trash")
    # Define the input_files directory relative to the script directory
    input_files_dir = os.path.join(script_dir, "input_files")

    # Call the move_images function to move images from the campaign and trash directory to the destination directory
    move_images(campaign_dir, dest_img_dir)
    move_images(trash_dir, dest_img_dir)
    
    # Call the delete_html_files function to delete HTML files from the specified directory
    delete_html_files(campaign_dir)
    
    # Call move_input_files function to move input files
    move_input_files(trash_dir, input_files_dir)
