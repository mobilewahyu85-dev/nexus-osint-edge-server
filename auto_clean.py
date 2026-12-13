import os

# Path ke folder Download internal HP
download_path = os.path.expanduser('~/storage/shared/Download')

print("--- SISTEM PEMERIKSA FOLDER DOWNLOAD ---")

if os.path.exists(download_path):
    files = os.listdir(download_path)
    print(f"Total file di folder Download: {len(files)}")
    
    # Cari file sementara / sampah
    junk_files = [f for f in files if f.endswith('.tmp') or f.endswith('.log')]
    print(f"File sampah ditemui: {len(junk_files)}")
    
    for junk in junk_files:
        print(f" - {junk}")
else:
    print("Folder Download tidak ditemukan!")
