import os
import io
import json
import qrcode
from PIL import Image

def generate_pairing_payload(ip: str, port: int, secret: str, pc_name: str) -> str:
    """
    Génère la chaîne JSON encodée dans le QR Code pour l'appairage mobile.
    """
    return json.dumps({
        "v": 1,
        "app": "StreamDeckPerso",
        "ip": ip,
        "port": port,
        "secret": secret,
        "name": pc_name
    })

def generate_qr_image(payload_str: str, box_size: int = 6) -> Image.Image:
    """
    Génère une image PIL du QR code.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=2
    )
    qr.add_data(payload_str)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#00E5FF", back_color="#18191C")
    return img.convert("RGBA")

def save_qr_to_file(payload_str: str, file_path: str):
    img = generate_qr_image(payload_str)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    img.save(file_path, "PNG")
    return file_path
