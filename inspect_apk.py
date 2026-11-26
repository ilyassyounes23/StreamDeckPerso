import zipfile
import hashlib
import os

apk_path = r"D:\StreamDeckPerso\release\StreamDeckPerso.apk"
extract_dir = r"D:\StreamDeckPerso\apk_extracted"
os.makedirs(extract_dir, exist_ok=True)

with zipfile.ZipFile(apk_path, "r") as z:
    for item in z.infolist():
        if "assets" in item.filename:
            print(f"ENTRY: {item.filename} | Size: {item.file_size} bytes | Date: {item.date_time}")
            z.extract(item, extract_dir)

print("\n--- COMPARING EXTRACTED APK ASSETS WITH SOURCE ---")
src_dir = r"D:\StreamDeckPerso\android_app\app\src\main\assets"

for root, dirs, files in os.walk(os.path.join(extract_dir, "assets")):
    for f in files:
        apk_file = os.path.join(root, f)
        rel = os.path.relpath(apk_file, os.path.join(extract_dir, "assets"))
        src_file = os.path.join(src_dir, rel)
        
        with open(apk_file, "rb") as fp:
            apk_hash = hashlib.md5(fp.read()).hexdigest()
            
        if os.path.exists(src_file):
            with open(src_file, "rb") as fp:
                src_hash = hashlib.md5(fp.read()).hexdigest()
            match = (apk_hash == src_hash)
            print(f"{rel}: Match={match} (APK: {apk_hash[:8]}, SRC: {src_hash[:8]})")
        else:
            print(f"{rel}: NOT FOUND IN SRC")
