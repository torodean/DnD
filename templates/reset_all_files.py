#!/usr/bin/env python3
"""
@file reset_all_files.py
@author Antonius Torode
@date 08/30/2023

Resets the repository to a state where all content can be regenerated from the source files.
"""
import filecmp
import os
import re
import shutil
import sys

from mmorpdnd_tools import output_text

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif")
SOURCE_FILE_EXTENSIONS = (".input", ".char")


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

    Returns:
        Tuple[int, int, int]: The number of images moved, the number of identical duplicates deleted,
            and the number of conflicts left for manual resolution.
    """
    output_text(f"Running move_images({source_dir}, {dest_dir})", option="note")
    moved = 0
    duplicates = 0
    conflicts = 0
    for root, _, files in os.walk(source_dir):
        if os.path.basename(root) == 'img':
            output_text(f"Detected image directory: {root}", option="note")
            for img_file in files:
                if img_file.lower().endswith(IMAGE_EXTENSIONS):
                    source_path = os.path.join(root, img_file)
                    dest_path = os.path.join(dest_dir, img_file)
                    # A same-named file at the destination is a duplicate or a conflict.
                    if os.path.exists(dest_path):
                        if report_duplicate(source_path, dest_path):
                            duplicates += 1
                        else:
                            conflicts += 1
                        continue
                    shutil.move(source_path, dest_path)
                    moved += 1
                    output_text(f"Moved: {source_path} -> {dest_path}", option="success")
                else:
                    output_text(f"Skipping non-image file: {img_file}", option="warning")
    return moved, duplicates, conflicts


def delete_html_files(directory):
    """
    Delete all .html files in a directory and its subdirectories.

    Args:
        directory (str): The path to the directory.

    Returns:
        int: The number of HTML files deleted.
    """
    output_text(f"Running delete_html_files({directory})", option="note")
    deleted = 0
    for root, _, files in os.walk(directory):
        for html_file in files:
            if html_file.lower().endswith(".html"):
                file_path = os.path.join(root, html_file)
                os.remove(file_path)
                deleted += 1
                output_text(f"Deleted: {file_path}", option="success")
    return deleted


def move_input_files(source_dir, dest_dir):
    """
    Move .input or .char files from a source directory to a destination directory.

    Args:
        source_dir (str): The path to the source directory.
        dest_dir (str): The path to the destination directory.

    Returns:
        int: The number of .input and .char files moved.
    """
    output_text(f"Running move_input_files({source_dir}, {dest_dir})", option="note")
    moved = 0
    if not os.path.exists(dest_dir):
        os.makedirs(dest_dir)

    for root, _, files in os.walk(source_dir):
        for file in files:
            if file.lower().endswith(SOURCE_FILE_EXTENSIONS):
                source_path = os.path.join(root, file)
                dest_path = os.path.join(dest_dir, file)
                shutil.move(source_path, dest_path)
                moved += 1
                output_text(f"Moved: {source_path} -> {dest_path}", option="success")
    return moved


def extract_image_references(file_path):
    """
    Extract image references from the dnd-image lines of an .input or .char file.

    The reference is the first semicolon-separated token of the dnd-image value, mirroring how
    create_html_img in creator.py resolves the image file.

    Args:
        file_path (str): The path to the .input or .char file to scan.

    Returns:
        List[Tuple[int, str]]: Tuples of (line_number, reference) for every dnd-image line in the file.
    """
    references = []
    pattern = re.compile(r"\[dnd-image\]\s*=\s*([^;]+)")
    with open(file_path, "r") as file:
        for line_number, line in enumerate(file, start=1):
            match = pattern.search(line)
            if match:
                references.append((line_number, match.group(1).strip()))
    return references


def find_resolved_reference(reference, templates_dir):
    """
    Find the file that satisfies an image reference, including numbered variants such as "name (2).jpg".

    The numbered variants are produced by add_number_to_filename in the generate/trash cycle.

    Args:
        reference (str): The image reference relative to the templates directory, e.g. "img/foo.jpg".
        templates_dir (str): The templates directory the reference is relative to.

    Returns:
        str: The path of the resolved file, or None if no variant of the reference exists.
    """
    candidate = os.path.join(templates_dir, reference)
    if os.path.isfile(candidate):
        return candidate
    base_name, extension = os.path.splitext(reference)
    for number in range(1, 21):
        candidate = os.path.join(templates_dir, f"{base_name} ({number}){extension}")
        if os.path.isfile(candidate):
            return candidate
    return None


def find_candidate_locations(reference, repo_root):
    """
    Find files elsewhere in the repository whose name matches a missing image reference.

    Matching is done on the file stem only (case-insensitive) so that images whose extension was renamed
    during the generate/trash cycle are still reported.

    Args:
        reference (str): The missing image reference, e.g. "img/foo.jpg".
        repo_root (str): The root of the repository to search.

    Returns:
        List[str]: Paths of the matching files, sorted for deterministic output.
    """
    reference_stem = os.path.splitext(os.path.basename(reference))[0].lower()
    candidates = []
    for root, _, files in os.walk(repo_root):
        for file in files:
            if not file.lower().endswith(IMAGE_EXTENSIONS):
                continue
            stem, _ = os.path.splitext(file)
            if stem.lower() == reference_stem:
                candidates.append(os.path.join(root, file))
    return sorted(candidates)


def validate_image_references(directory, templates_dir, repo_root):
    """
    Verify that every image referenced by the .input and .char files under a directory exists in the
    templates img directory.

    Missing references are reported as errors, and files elsewhere in the repository whose name matches the
    missing reference (ignoring the extension) are reported as warnings so renaming drift from the
    generate/trash cycle can be spotted.

    Args:
        directory (str): The directory containing the .input and .char files to validate.
        templates_dir (str): The templates directory the image references are relative to.
        repo_root (str): The root of the repository searched for candidate locations of missing images.

    Returns:
        Tuple[int, int]: The number of missing references reported and the number of candidate locations
            found for them.
    """
    output_text(f"Running validate_image_references({directory}, {templates_dir}, {repo_root})", option="note")
    missing = 0
    candidates = 0
    for root, _, files in os.walk(directory):
        for file in files:
            if file.lower().endswith(SOURCE_FILE_EXTENSIONS):
                file_path = os.path.join(root, file)
                for line_number, reference in extract_image_references(file_path):
                    if find_resolved_reference(reference, templates_dir) is None:
                        missing += 1
                        output_text(f"Missing image reference on line {line_number} of {file_path}: "
                                    f"{reference}.", option="error")
                        for candidate in find_candidate_locations(reference, repo_root):
                            candidates += 1
                            output_text(f"Candidate location for {reference}: {candidate}.", option="warning")
    return missing, candidates


def print_summary(images_moved, duplicates_deleted, conflicts, html_deleted, inputs_moved,
                  missing_refs, candidate_count):
    """
    Print a colored summary of the reset results.

    Counts that indicate a problem (conflicts left for review, missing references) are reported as errors
    when nonzero, and as candidates found for them in warnings; everything else is reported as a success.

    Args:
        images_moved (int): The number of images moved into the img directory.
        duplicates_deleted (int): The number of identical duplicate images deleted.
        conflicts (int): The number of name conflicts left in place for manual resolution.
        html_deleted (int): The number of HTML files deleted.
        inputs_moved (int): The number of .input and .char files secured in input_files.
        missing_refs (int): The number of missing image references reported.
        candidate_count (int): The number of candidate locations found for the missing references.
    """
    output_text("Reset summary:", option="note")
    output_text(f"  Images moved:                 {images_moved}", option="success")
    output_text(f"  Identical duplicates deleted: {duplicates_deleted}", option="success")
    if conflicts:
        output_text(f"  Conflicts left for review:    {conflicts}", option="error")
    else:
        output_text(f"  Conflicts left for review:    {conflicts}", option="success")
    output_text(f"  HTML files deleted:           {html_deleted}", option="success")
    output_text(f"  Input files secured:          {inputs_moved}", option="success")
    if missing_refs:
        output_text(f"  Missing image references:     {missing_refs}", option="error")
        output_text(f"  Candidate locations found:    {candidate_count}", option="warning")
    else:
        output_text(f"  Missing image references:     {missing_refs}", option="success")


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    campaign_dir = os.path.join(script_dir, "..", "campaign")
    dest_img_dir = os.path.join(script_dir, "img")
    trash_dir = os.path.join(script_dir, "trash")
    input_files_dir = os.path.join(script_dir, "input_files")
    repo_root = os.path.join(script_dir, "..")

    # Secure the source input files first, before any destructive step.
    inputs_moved = move_input_files(trash_dir, input_files_dir)

    # Move images out of the campaign and trash directories.
    moved_campaign, duplicates_campaign, conflicts_campaign = move_images(campaign_dir, dest_img_dir)
    moved_trash, duplicates_trash, conflicts_trash = move_images(trash_dir, dest_img_dir)

    # Delete the generated HTML files last, as the destructive step.
    html_deleted = delete_html_files(campaign_dir)

    missing_campaign, candidates_campaign = validate_image_references(campaign_dir, script_dir, repo_root)
    missing_input, candidates_input = validate_image_references(input_files_dir, script_dir, repo_root)

    print_summary(moved_campaign + moved_trash, duplicates_campaign + duplicates_trash,
                  conflicts_campaign + conflicts_trash, html_deleted, inputs_moved,
                  missing_campaign + missing_input, candidates_campaign + candidates_input)
