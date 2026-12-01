#!/bin/python3
import os
import pytest
import tempfile
import sys
sys.path.append('../')
from reset_all_files import move_images
from reset_all_files import delete_html_files
from reset_all_files import move_input_files
from reset_all_files import validate_image_references

@pytest.fixture
def temp_validation_dirs():
    """
    Fixture to create the directory layout used to validate image references.

    This fixture creates a campaign directory holding the source files, a templates directory with an img
    subdirectory holding the resolved images, and a repository root directory that contains both of them.
    It also creates an "elsewhere" directory under the repository root for candidate image locations.

    Yields:
        Tuple[str, str, str]: Paths of the campaign, templates, and repository root directories.
    """
    repo_root = tempfile.mkdtemp()
    campaign_dir = os.path.join(repo_root, "campaign")
    templates_dir = os.path.join(repo_root, "templates")
    os.makedirs(os.path.join(campaign_dir, "img"))
    os.makedirs(os.path.join(templates_dir, "img"))
    os.makedirs(os.path.join(repo_root, "elsewhere"))
    yield campaign_dir, templates_dir, repo_root


def test_validate_image_references_resolved(temp_validation_dirs, capsys):
    """
    Test case to verify validation when all image references resolve.

    This test function creates an .input file referencing an image that exists in the templates img
    directory, calls the validate_image_references function, and verifies that no missing reference is
    reported.

    Args:
        temp_validation_dirs (Tuple[str, str, str]): Paths of the campaign, templates, and repository
            root directories.
        capsys: Pytest fixture to capture stdout.
    """
    campaign_dir, templates_dir, repo_root = temp_validation_dirs

    # Create an .input file that references an existing image
    with open(os.path.join(campaign_dir, "page.input"), "w") as f:
        f.write("Page Name[dnd-image]=img/foo.jpg;Created by Author;A caption.\n")
    with open(os.path.join(templates_dir, "img", "foo.jpg"), "w") as f:
        f.write("Sample image content")

    # Call the function to validate image references
    missing, candidates = validate_image_references(campaign_dir, templates_dir, repo_root)

    # Verify that no missing reference is reported
    captured = capsys.readouterr()
    assert "Missing image reference" not in captured.out

    assert (missing, candidates) == (0, 0)


def test_validate_image_references_numbered_variant(temp_validation_dirs, capsys):
    """
    Test case to verify validation when a numbered variant of the image exists.

    This test function creates an .input file referencing an image whose numbered variant exists in the
    templates img directory, calls the validate_image_references function, and verifies that no missing
    reference is reported.

    Args:
        temp_validation_dirs (Tuple[str, str, str]): Paths of the campaign, templates, and repository
            root directories.
        capsys: Pytest fixture to capture stdout.
    """
    campaign_dir, templates_dir, repo_root = temp_validation_dirs

    # Create an .input file that references an image whose numbered variant exists
    with open(os.path.join(campaign_dir, "page.input"), "w") as f:
        f.write("Page Name[dnd-image]=img/foo.jpg;Created by Author;A caption.\n")
    with open(os.path.join(templates_dir, "img", "foo (1).jpg"), "w") as f:
        f.write("Sample image content")

    # Call the function to validate image references
    missing, candidates = validate_image_references(campaign_dir, templates_dir, repo_root)

    # Verify that no missing reference is reported
    captured = capsys.readouterr()
    assert "Missing image reference" not in captured.out

    assert (missing, candidates) == (0, 0)


def test_validate_image_references_missing_with_candidate(temp_validation_dirs, capsys):
    """
    Test case to verify validation when an image reference is missing but a candidate exists elsewhere.

    This test function creates an .input file referencing an image that is missing from the templates img
    directory but whose stem matches a file elsewhere in the repository, calls the
    validate_image_references function, and verifies that the missing reference is reported along with the
    candidate location.

    Args:
        temp_validation_dirs (Tuple[str, str, str]): Paths of the campaign, templates, and repository
            root directories.
        capsys: Pytest fixture to capture stdout.
    """
    campaign_dir, templates_dir, repo_root = temp_validation_dirs
    candidate_path = os.path.join(repo_root, "elsewhere", "foo.png")

    # Create an .input file that references a missing image and a candidate with a matching stem
    with open(os.path.join(campaign_dir, "page.input"), "w") as f:
        f.write("Page Name[dnd-image]=img/foo.jpg;Created by Author;A caption.\n")
    with open(candidate_path, "w") as f:
        f.write("Sample image content")

    # Call the function to validate image references
    missing, candidates = validate_image_references(campaign_dir, templates_dir, repo_root)

    # Verify that the missing reference and the candidate location are reported
    captured = capsys.readouterr()
    assert "Missing image reference" in captured.out
    assert "img/foo.jpg" in captured.out
    assert candidate_path in captured.out
    assert (missing, candidates) == (1, 1)


@pytest.fixture
def temp_directory():
    """
    Fixture to create a temporary directory for testing.

    This fixture creates a temporary directory using tempfile.mkdtemp().
    Yields:
        str: Path of the temporary directory.
    """
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    
@pytest.fixture
def temp_directories():
    """
    Fixture to create temporary source and destination directories for testing.

    This fixture creates temporary source and destination directories using tempfile.mkdtemp().
    Yields:
        Tuple[str, str]: Paths of the temporary source and destination directories.
    """
    source_dir = tempfile.mkdtemp()
    dest_dir = tempfile.mkdtemp()
    print(f"Made temporary source directory:      {source_dir}")
    print(f"Made temporary destination directory: {dest_dir}")
    yield source_dir, dest_dir


def test_move_images(temp_directories):
    """
    Test case to verify moving image files.

    This test function creates some image files within the 'img' folder of the temporary source directory,
    calls the move_images function, and verifies that the image files are successfully moved to the destination
    directory.

    Args:
        temp_directories (Tuple[str, str]): Paths of the temporary source and destination directories.
    """
    source_dir, dest_dir = temp_directories

    # Create 'img' folder in the temporary source directory
    img_dir = os.path.join(source_dir, 'img')
    os.makedirs(img_dir)
    print(f"Making temporary img directory:         {img_dir}")

    # Create some image files within the 'img' folder
    with open(os.path.join(img_dir, 'image1.png'), 'w') as f:
        f.write("Sample image content")
    with open(os.path.join(img_dir, 'image2.jpg'), 'w') as f:
        f.write("Sample image content")
    with open(os.path.join(img_dir, 'image3.jpeg'), 'w') as f:
        f.write("Sample image content")
    with open(os.path.join(img_dir, 'image4.gif'), 'w') as f:
        f.write("Sample image content")
    with open(os.path.join(img_dir, 'text_file.txt'), 'w') as f:
        f.write("Sample text content")
        
    # Print contents of the img directory before moving
    print(f"Contents of {img_dir} before moving:")
    print(os.listdir(img_dir))

    # Call the function to move image files
    moved, duplicates, conflicts = move_images(source_dir, dest_dir)
        
    # Print contents of the destination directory after moving
    print("Contents of destination directory after moving:")
    print(os.listdir(dest_dir))
    
    # Verify that the image files are moved to the destination directory
    assert os.path.exists(os.path.join(dest_dir, 'image1.png'))
    assert os.path.exists(os.path.join(dest_dir, 'image2.jpg'))
    assert os.path.exists(os.path.join(dest_dir, 'image3.jpeg'))
    assert os.path.exists(os.path.join(dest_dir, 'image4.gif'))
    assert not os.path.exists(os.path.join(dest_dir, 'text_file.txt'))

    # Verify that the image files no longer exist in the source directory
    assert not os.path.exists(os.path.join(img_dir, 'image1.png'))
    assert not os.path.exists(os.path.join(img_dir, 'image2.jpg'))
    assert not os.path.exists(os.path.join(img_dir, 'image3.jpeg'))
    assert not os.path.exists(os.path.join(img_dir, 'image4.gif'))
    assert os.path.exists(os.path.join(img_dir, 'text_file.txt'))
    assert (moved, duplicates, conflicts) == (4, 0, 0)


def test_move_images_no_images(temp_directories):
    """
    Test case to verify behavior when no image files are present.

    This test function calls the move_images function when no image files are present within the
    'img' folder of the temporary source directory and verifies that nothing is moved.

    Args:
        temp_directories (Tuple[str, str]): Paths of the temporary source and destination directories.
    """
    source_dir, dest_dir = temp_directories
    
    # Create 'img' folder in the temporary source directory
    img_dir = os.path.join(source_dir, 'img')
    os.makedirs(img_dir)
    print(f"Making temporary img directory:         {img_dir}")
        
    # Print contents of the img directory before moving
    print(f"Contents of {img_dir} before moving:")
    print(os.listdir(img_dir))

    # Call the function to move image files from an empty 'img' folder
    moved, duplicates, conflicts = move_images(source_dir, dest_dir)
        
    # Print contents of the destination directory after moving
    print("Contents of destination directory after moving:")
    print(os.listdir(dest_dir))

    # Verify that no files are moved
    assert not os.listdir(dest_dir)
    assert (moved, duplicates, conflicts) == (0, 0, 0)


def test_move_images_with_non_image_files(temp_directories):
    """
    Test case to verify behavior with non-image files present.

    This test function creates some files other than images within the temporary source directory,
    calls the move_images function, and verifies that only image files are moved to the destination directory
    while other files remain untouched.

    Args:
        temp_directories (Tuple[str, str]): Paths of the temporary source and destination directories.
    """    
    source_dir, dest_dir = temp_directories
    
    # Create some subdirectories
    sub_dir = os.path.join(source_dir, 'subdir')
    os.makedirs(sub_dir)
    print(f"Making temporary img directory:         {sub_dir}")

    # Create some files other than images
    with open(os.path.join(source_dir, 'file1.txt'), 'w') as f:
        f.write("Sample text content")
    with open(os.path.join(sub_dir, 'file2.txt'), 'w') as f:
        f.write("Sample text content")
        
    # Print contents of the img directory before moving
    print("Contents of img directory before moving:")
    print(os.listdir(source_dir))

    # Call the function to move images
    moved, duplicates, conflicts = move_images(source_dir, dest_dir)
        
    # Print contents of the destination directory after moving
    print("Contents of destination directory after moving:")
    print(os.listdir(dest_dir))

    # Verify that only image files are moved
    assert not os.path.exists(os.path.join(dest_dir, 'file1.txt'))
    assert not os.path.exists(os.path.join(dest_dir, 'file2.txt'))
    assert (moved, duplicates, conflicts) == (0, 0, 0)


def test_move_images_identical_duplicate(temp_directories):
    """
    Test case to verify behavior when an identical duplicate image already exists at the destination.

    This test function creates an image file in the destination directory and an identical image file within
    the 'img' folder of the temporary source directory, calls the move_images function, and verifies that the
    duplicate source file is deleted while the destination file is kept.

    Args:
        temp_directories (Tuple[str, str]): Paths of the temporary source and destination directories.
    """
    source_dir, dest_dir = temp_directories

    # Create 'img' folder in the temporary source directory
    img_dir = os.path.join(source_dir, 'img')
    os.makedirs(img_dir)

    # Create an identical image file in the source and destination directories
    with open(os.path.join(img_dir, 'image1.png'), 'w') as f:
        f.write("Sample image content")
    with open(os.path.join(dest_dir, 'image1.png'), 'w') as f:
        f.write("Sample image content")

    # Call the function to move image files
    moved, duplicates, conflicts = move_images(source_dir, dest_dir)

    # Verify that the duplicate source file was deleted and the destination file was kept
    assert not os.path.exists(os.path.join(img_dir, 'image1.png'))
    assert os.path.exists(os.path.join(dest_dir, 'image1.png'))
    assert (moved, duplicates, conflicts) == (0, 1, 0)


def test_move_images_conflicting_duplicate(temp_directories):
    """
    Test case to verify behavior when a conflicting duplicate image already exists at the destination.

    This test function creates an image file in the destination directory and a different image file with the
    same name within the 'img' folder of the temporary source directory, calls the move_images function, and
    verifies that both files are kept so the conflict can be resolved manually.

    Args:
        temp_directories (Tuple[str, str]): Paths of the temporary source and destination directories.
    """
    source_dir, dest_dir = temp_directories

    # Create 'img' folder in the temporary source directory
    img_dir = os.path.join(source_dir, 'img')
    os.makedirs(img_dir)

    # Create two different image files with the same name in the source and destination directories
    with open(os.path.join(img_dir, 'image1.png'), 'w') as f:
        f.write("Source image content")
    with open(os.path.join(dest_dir, 'image1.png'), 'w') as f:
        f.write("Destination image content")

    # Call the function to move image files
    moved, duplicates, conflicts = move_images(source_dir, dest_dir)

    # Verify that both conflicting files are kept
    assert os.path.exists(os.path.join(img_dir, 'image1.png'))
    assert os.path.exists(os.path.join(dest_dir, 'image1.png'))
    assert (moved, duplicates, conflicts) == (0, 0, 1)


def test_delete_html_files(temp_directory):
    """
    Test case to verify deleting HTML files.

    This test function creates some HTML files within the temporary directory and its subdirectories,
    calls the delete_html_files function, and verifies that the HTML files are successfully deleted.

    Args:
        temp_directory (str): Path of the temporary directory.
    """    
    # Create a subdirectory
    sub_dir = os.path.join(temp_directory, 'subdir')
    os.makedirs(sub_dir)
    print(f"Making temporary img directory:         {sub_dir}")
    
    # Create some HTML files within the temporary directory and its subdirectories
    with open(os.path.join(temp_directory, 'file1.html'), 'w') as f:
        f.write("Sample HTML content")
    with open(os.path.join(sub_dir, 'file2.html'), 'w') as f:
        f.write("Sample HTML content")
    with open(os.path.join(sub_dir, 'file3.txt'), 'w') as f:
        f.write("Sample text content")
        
    # Print contents of the temp directory before deleting
    print(f"Contents of {temp_directory} before deleting:")
    print(os.listdir(temp_directory))

    # Call the function to delete HTML files
    deleted = delete_html_files(temp_directory)
        
    # Print contents of the temp directory before deleting
    print(f"Contents of {temp_directory} after deleting:")
    print(os.listdir(temp_directory))

    # Verify that the HTML files are deleted while other files remain untouched
    assert not os.path.exists(os.path.join(temp_directory, 'file1.html'))
    assert not os.path.exists(os.path.join(sub_dir, 'file2.html'))
    assert os.path.exists(os.path.join(sub_dir, 'file3.txt'))
    assert deleted == 2


def test_delete_html_files_no_html_files(temp_directory):
    """
    Test case to verify behavior when no HTML files are present.

    This test function calls the delete_html_files function when no HTML files
    are present within the temporary directory and verifies that nothing is deleted.

    Args:
        temp_directory (str): Path of the temporary directory.
    """
    # Call the function to delete HTML files from an empty directory
    deleted = delete_html_files(temp_directory)

    # Verify that no files are deleted
    assert not os.listdir(temp_directory)
    assert deleted == 0


def test_delete_html_files_with_non_html_files(temp_directory):
    """
    Test case to verify behavior with non-HTML files present.

    This test function creates some files other than HTML files within the temporary directory,
    calls the delete_html_files function, and verifies that only HTML files are deleted while
    other files remain untouched.

    Args:
        temp_directory (str): Path of the temporary directory.
    """
    # Create a subdirectory
    sub_dir = os.path.join(temp_directory, 'subdir')
    os.makedirs(sub_dir)
    print(f"Making temporary img directory:         {sub_dir}")
    
    # Create some files other than HTML files
    with open(os.path.join(temp_directory, 'file1.txt'), 'w') as f:
        f.write("Sample text content")
    with open(os.path.join(sub_dir, 'file2.txt'), 'w') as f:
        f.write("Sample text content")

    # Call the function to delete HTML files
    deleted = delete_html_files(temp_directory)

    # Verify that only HTML files are deleted
    assert os.path.exists(os.path.join(temp_directory, 'file1.txt'))
    assert os.path.exists(os.path.join(sub_dir, 'file2.txt'))
    assert deleted == 0


def test_move_input_files(temp_directories):
    """
    Test case to verify moving .input and .char files.

    This test function creates some .input and .char files within the temporary source directory,
    calls the move_input_files function, and verifies that the files are successfully moved to the destination directory.

    Args:
        temp_directories (Tuple[str, str]): Paths of the temporary source and destination directories.
    """    
    source_dir, dest_dir = temp_directories
    
    # Create some subdirectories
    sub_dir = os.path.join(source_dir, 'subdir')
    os.makedirs(sub_dir)
    print(f"Making temporary img directory:         {sub_dir}")

    # Create some .input and .char files within the temporary source directory
    with open(os.path.join(source_dir, 'file1.input'), 'w') as f:
        f.write("Sample content")
    with open(os.path.join(source_dir, 'file2.char'), 'w') as f:
        f.write("Sample content")
    with open(os.path.join(sub_dir, 'file3.input'), 'w') as f:
        f.write("Sample content")
        
    # Print contents of the source directory before moving
    print(f"Contents of {source_dir} before moving:")
    print(os.listdir(source_dir))
        
    # Print contents of the sub directory before moving
    print(f"Contents of {sub_dir} before moving:")
    print(os.listdir(sub_dir))

    # Call the function to move .input and .char files
    moved = move_input_files(source_dir, dest_dir)

    # Verify that the files are moved to the destination directory
    assert not os.path.exists(os.path.join(source_dir, 'file1.input'))
    assert not os.path.exists(os.path.join(source_dir, 'file2.char'))
    assert not os.path.exists(os.path.join(sub_dir, 'file3.input'))

    assert os.path.exists(os.path.join(dest_dir, 'file1.input'))
    assert os.path.exists(os.path.join(dest_dir, 'file2.char'))
    assert os.path.exists(os.path.join(dest_dir, 'file3.input'))
    assert moved == 3


def test_move_input_files_no_files(temp_directories):
    """
    Test case to verify behavior when no .input or .char files are present.

    This test function calls the move_input_files function when no .input or .char files
    are present within the temporary source directory and verifies that nothing is moved.

    Args:
        temp_directories (Tuple[str, str]): Paths of the temporary source and destination directories.
    """
    source_dir, dest_dir = temp_directories

    # Call the function to move .input and .char files from an empty directory
    moved = move_input_files(source_dir, dest_dir)

    # Verify that no files are moved
    assert not os.listdir(source_dir)
    assert not os.listdir(dest_dir)
    assert moved == 0


def test_move_input_files_with_other_files(temp_directories):
    """
    Test case to verify behavior with other types of files present.

    This test function creates some files other than .input and .char files within the temporary
    source directory, calls the move_input_files function, and verifies that only .input and .char
    files are moved to the destination directory while other files remain untouched.

    Args:
        temp_directories (Tuple[str, str]): Paths of the temporary source and destination directories.
    """    
    source_dir, dest_dir = temp_directories
    
    # Create some subdirectories
    sub_dir = os.path.join(source_dir, 'subdir')
    os.makedirs(sub_dir)
    print(f"Making temporary sub directory:       {sub_dir}")

    # Create some files other than .input and .char
    with open(os.path.join(source_dir, 'file1.txt'), 'w') as f:
        f.write("Sample text content")
    with open(os.path.join(sub_dir, 'file2.txt'), 'w') as f:
        f.write("Sample text content")
        
    # Print contents of the source directory before moving
    print(f"Contents of {source_dir} before moving:")
    print(os.listdir(source_dir))
        
    # Print contents of the sub directory before moving
    print(f"Contents of {sub_dir} before moving:")
    print(os.listdir(sub_dir))

    # Call the function to move .input and .char files
    moved = move_input_files(source_dir, dest_dir)

    # Verify that only .input and .char files are moved
    assert os.path.exists(os.path.join(source_dir, 'file1.txt'))
    assert os.path.exists(os.path.join(sub_dir, 'file2.txt'))

    assert not os.path.exists(os.path.join(dest_dir, 'file1.txt'))
    assert not os.path.exists(os.path.join(dest_dir, 'file2.txt'))
    assert moved == 0
