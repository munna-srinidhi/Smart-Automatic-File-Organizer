# ==========================================
# SMART AUTOMATIC FILE ORGANIZER
# File: organizer.py
# ==========================================

import os
import shutil
import hashlib
from pathlib import Path


# File categories and extensions
FILE_TYPES = {
    "Documents": [
        ".pdf", ".doc", ".docx", ".txt",
        ".ppt", ".pptx", ".xls", ".xlsx"
    ],

    "Images": [
        ".jpg", ".jpeg", ".png",
        ".gif", ".webp", ".svg"
    ],

    "Videos": [
        ".mp4", ".mkv", ".avi", ".mov"
    ],

    "Audio": [
        ".mp3", ".wav", ".aac", ".flac"
    ],

    "Archives": [
        ".zip", ".rar", ".7z", ".tar", ".gz"
    ],

    "Code": [
        ".py", ".java", ".html",
        ".css", ".js", ".cpp", ".c"
    ]
}


# ==========================================
# 1. GET FILE HASH
# ==========================================

def get_file_hash(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:

        for chunk in iter(
            lambda: file.read(1024 * 1024), b""
        ):
            sha256.update(chunk)

    return sha256.hexdigest()


# ==========================================
# 2. IDENTIFY FILE CATEGORY
# ==========================================

def get_category(file_path):

    extension = Path(file_path).suffix.lower()

    for category, extensions in FILE_TYPES.items():

        if extension in extensions:
            return category

    return "Others"


# ==========================================
# 3. SCAN SOURCE FOLDER
# ==========================================

def scan_files(source_folder):

    source = Path(source_folder).expanduser().resolve()

    if not source.exists():
        raise ValueError("Source folder does not exist.")

    if not source.is_dir():
        raise ValueError("Source path is not a folder.")

    files = []

    for item in sorted(source.iterdir()):

        if item.is_file() and not item.is_symlink():
            files.append(item)

    return files


# ==========================================
# 4. CREATE ORGANIZATION PREVIEW
# ==========================================

def create_plan(source_folder):

    files = scan_files(source_folder)

    seen_hashes = set()

    plan = []

    for file_path in files:

        file_hash = get_file_hash(file_path)

        if file_hash in seen_hashes:
            category = "Duplicates"

        else:
            category = get_category(file_path)
            seen_hashes.add(file_hash)

        plan.append({

            "name": file_path.name,

            "category": category,

            "source": str(file_path),

            "hash": file_hash

        })

    return plan


# ==========================================
# 5. AVOID FILE OVERWRITING
# ==========================================

def unique_destination(folder, filename):

    destination = folder / filename

    if not destination.exists():
        return destination

    name = Path(filename).stem
    extension = Path(filename).suffix

    counter = 1

    while True:

        new_name = f"{name}_{counter}{extension}"

        destination = folder / new_name

        if not destination.exists():
            return destination

        counter += 1


# ==========================================
# 6. ORGANIZE FILES
# ==========================================

def organize_files(
    source_folder,
    destination_folder,
    plan
):

    source = Path(source_folder).expanduser().resolve()

    destination = (
        Path(destination_folder).expanduser().resolve()
    )

    if not source.is_dir():
        raise ValueError("Invalid source folder.")

    if source == destination:
        raise ValueError(
            "Source and destination cannot be the same."
        )

    if source in destination.parents:
        raise ValueError(
            "Destination must be outside the source folder."
        )

    destination.mkdir(parents=True, exist_ok=True)

    moved = []

    errors = []

    for item in plan:

        original = Path(item["source"]).resolve()

        try:

            # Ensure file belongs directly to source folder
            if original.parent != source:
                raise ValueError("Invalid source file.")

            if not original.is_file() or original.is_symlink():
                raise ValueError("File is missing or unsafe.")

            # Check whether file changed after preview
            current_hash = get_file_hash(original)

            if current_hash != item["hash"]:
                raise ValueError(
                    "File changed after preview. Scan again."
                )

            category = item["category"]

            target_folder = destination / category

            target_folder.mkdir(
                parents=True,
                exist_ok=True
            )

            target = unique_destination(
                target_folder,
                original.name
            )

            # Move file safely without overwriting
            shutil.move(str(original), str(target))

            moved.append({

                "name": original.name,

                "category": category,

                "destination": str(target)

            })

        except Exception as error:

            errors.append({

                "name": item["name"],

                "error": str(error)

            })

    return moved, errors


# ==========================================
# END OF ORGANIZER MODULE
# ==========================================