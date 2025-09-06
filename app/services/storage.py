import os
import uuid
from typing import Iterable, List
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename
from flask import current_app
from PIL import Image


ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}
ALLOWED_MIMES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
ALLOWED_FORMATS = {"jpeg", "png", "gif", "webp"}


def _is_safe_image(file: FileStorage) -> bool:
    filename = file.filename or ""
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        return False
    if file.mimetype not in ALLOWED_MIMES:
        return False
    # Validate by attempting to parse the image with Pillow, without fully loading it
    pos = file.stream.tell()
    try:
        img = Image.open(file.stream)
        img.verify()  # verify header
        fmt = (img.format or "").lower()
        if fmt == "jpg":
            fmt = "jpeg"
        return fmt in ALLOWED_FORMATS
    except Exception:
        return False
    finally:
        try:
            file.stream.seek(pos)
        except Exception:
            pass


def save_uploaded_images(files: Iterable[FileStorage], subdir: str = "posts", max_files: int = 4) -> List[str]:
    saved_urls: List[str] = []
    if not files:
        return saved_urls
    upload_root = current_app.config.get("UPLOAD_FOLDER")
    target_dir = os.path.join(upload_root, subdir)
    os.makedirs(target_dir, exist_ok=True)
    for i, file in enumerate(files):
        if i >= max_files:
            break
        if not file or not getattr(file, "filename", None):
            continue
        if not _is_safe_image(file):
            continue
        # Limit file size per file (~5MB). If stream supports seek, check size.
        try:
            pos = file.stream.tell()
            file.stream.seek(0, os.SEEK_END)
            size = file.stream.tell()
            file.stream.seek(pos)
            if size > 5 * 1024 * 1024:
                continue
        except Exception:
            pass
        # Build unique filename
        ext = (file.filename.rsplit(".", 1)[-1] or "jpg").lower()
        name = secure_filename(os.path.splitext(file.filename)[0])[:40] or "img"
        unique = f"{name}-{uuid.uuid4().hex[:8]}.{ext}"
        path = os.path.join(target_dir, unique)
        file.save(path)
        # Return as web path under /static/uploads
        web_path = f"/static/uploads/{subdir}/{unique}"
        saved_urls.append(web_path)
    return saved_urls
