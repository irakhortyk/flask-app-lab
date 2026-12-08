import os
import secrets
from PIL import Image
from flask import current_app


def save_picture(form_picture, folder: str, output_size: tuple[int, int]) -> str:
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext.lower()

    upload_dir = os.path.join(current_app.root_path, "static", "uploads", folder)
    os.makedirs(upload_dir, exist_ok=True)
    picture_path = os.path.join(upload_dir, picture_fn)

    img = Image.open(form_picture)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    img.thumbnail(output_size)
    img.save(picture_path, quality=85, optimize=True)

    return picture_fn