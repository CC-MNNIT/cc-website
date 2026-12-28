
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image, ImageOps

# Config
ROOT_DIR = Path(__file__).parent.parent.parent
STATIC_IMAGES_DIR = ROOT_DIR / "static" / "images"
CONTENT_DIR = ROOT_DIR / "content"
DATA_DIR = ROOT_DIR / "data"
CONFIG_FILE = ROOT_DIR / "config.toml"

# Image limits: keep full-size web images under ~1920px and ~600 KB.
MAX_DIMENSION = 1920
WEBP_QUALITY = 78
MAX_WEBP_BYTES = 600 * 1024

# Skip these folders
IGNORE_DIRS = {STATIC_IMAGES_DIR / "teams"}
# Extensions to process
TARGET_EXTS = {".jpg", ".jpeg", ".png", ".webp"}

def optimize_image(image_path):
    """
    Converts image to WebP (quality 78), resizing to MAX_DIMENSION,
    and returns the new path. Existing WebP files are replaced in place.
    """
    try:
        new_path = image_path.with_suffix(".webp")

        with Image.open(image_path) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode not in ('RGB', 'RGBA'):
                has_alpha = 'A' in img.getbands() or 'transparency' in img.info
                img = img.convert('RGBA' if has_alpha else 'RGB')

            if max(img.size) > MAX_DIMENSION:
                img.thumbnail(
                    (MAX_DIMENSION, MAX_DIMENSION),
                    getattr(Image, "Resampling", Image).LANCZOS,
                )

            fd, tmp_name = tempfile.mkstemp(
                dir=new_path.parent, prefix=f".{new_path.stem}.", suffix=".tmp"
            )
            os.close(fd)
            try:
                img.save(tmp_name, "WEBP", quality=WEBP_QUALITY, method=6)
                os.replace(tmp_name, new_path)
            finally:
                if os.path.exists(tmp_name):
                    os.unlink(tmp_name)

        return new_path
    except Exception as e:
        print(f"❌ Failed to convert {image_path}: {e}")
        return None

def update_references(old_rel_path, new_rel_path):
    """
    Scans content, data, and config files to replace the old relative path with the new one.
    old_rel_path: e.g., "events/2025/hack36/1.jpg"
    new_rel_path: e.g., "events/2025/hack36/1.webp"
    """
    files_updated = 0
    
    # 1. Scan Content Directory (.md, .html)
    for path in CONTENT_DIR.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".html", ".toml"}:
            if replace_in_file(path, old_rel_path, new_rel_path):
                files_updated += 1

    # 2. Scan Data Directory (.toml, .yaml, .json)
    for path in DATA_DIR.rglob("*"):
        if path.is_file() and path.suffix in {".toml", ".yaml", ".json"}:
            if replace_in_file(path, old_rel_path, new_rel_path):
                files_updated += 1
                
    # 3. Scan Config File
    if CONFIG_FILE.exists():
        if replace_in_file(CONFIG_FILE, old_rel_path, new_rel_path):
            files_updated += 1
            
    return files_updated

def replace_in_file(file_path, old_str, new_str):
    try:
        # Read as text
        try:
            content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return False # binary file? skip
            
        if old_str in content:
            new_content = content.replace(old_str, new_str)
            file_path.write_text(new_content, encoding="utf-8")
            print(f"    📝 Updated reference in: {file_path.relative_to(ROOT_DIR)}")
            return True
    except Exception as e:
        print(f"    ⚠️ Error reading {file_path}: {e}")
    return False

def main():
    print("🚀 Starting Asset Optimization & Reference Fixer...")
    
    if not STATIC_IMAGES_DIR.exists():
        print("Static images dir not found.")
        return

    processed_count = 0
    
    # Walk through all files in static/images
    for file_path in STATIC_IMAGES_DIR.rglob("*"):
        # Checks
        if not file_path.is_file():
            continue
        if file_path.suffix.lower() not in TARGET_EXTS:
            continue
            
        # Check exclusion
        # If file is inside an ignored directory
        is_ignored = False
        for ignored in IGNORE_DIRS:
            if ignored in file_path.parents or ignored == file_path.parent:
                is_ignored = True
                break
        if is_ignored:
            continue

        # Skip WebP files that already satisfy the size limits.
        if file_path.suffix.lower() == ".webp":
            try:
                with Image.open(file_path) as img:
                    if (
                        max(img.size) <= MAX_DIMENSION
                        and file_path.stat().st_size <= MAX_WEBP_BYTES
                    ):
                        continue
            except Exception as e:
                print(f"❌ Failed to inspect {file_path}: {e}")
                continue

        print(f"\nProcessing: {file_path.relative_to(STATIC_IMAGES_DIR)}")
        
        # 1. Optimize
        new_path = optimize_image(file_path)
        if not new_path:
            continue

        # Existing WebP files are rewritten in place; no reference update needed.
        if new_path == file_path:
            print("    ✅ Optimized in place")
            processed_count += 1
            continue

        # 2. Update References
        # Paths relative to static/images/ (e.g. "events/hack36/1.jpg")
        # This is the standard way Zola/Hugo content references images in our setup
        old_rel_str = str(file_path.relative_to(STATIC_IMAGES_DIR))
        new_rel_str = str(new_path.relative_to(STATIC_IMAGES_DIR))
        
        # Safety: Ensure we aren't replacing a very short common string (unlikely given full path)
        refs_fixed = update_references(old_rel_str, new_rel_str)
        
        # 3. Cleanup
        try:
            file_path.unlink()
            print(f"    ✅ Converted & Deleted Original ({refs_fixed} refs updated)")
            processed_count += 1
        except Exception as e:
            print(f"    ❌ Failed to delete original: {e}")

    print(f"\n✨ Done! Processed {processed_count} images.")

if __name__ == "__main__":
    main()
