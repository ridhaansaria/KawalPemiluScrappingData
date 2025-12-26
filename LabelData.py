import cv2
import os
import glob

INPUT_FOLDER = "dataset_digits"

def main():
    if not os.path.exists(INPUT_FOLDER):
        print(f"Folder '{INPUT_FOLDER}' tidak ditemukan. Jalankan ExtractNumber.py dulu.")
        return

    # Ambil file yang belum dilabel (masih pakai _posX)
    files = glob.glob(os.path.join(INPUT_FOLDER, "*_pos*.jpg"))
    
    if not files:
        print("Tidak ada file yang perlu dilabel (Format: _pos1, _pos2, ...)")
        print("Mungkin semua sudah direname?")
        return

    print(f"Ditemukan {len(files)} file untuk dilabel.")
    print("-------------------------------------------------")
    print("CONTROLS:")
    print(" [0-9] : Rename file dengan angka tersebut (Otomatis Next)")
    print(" SPACE : Skip gambar ini")
    print(" ESC/Q : Keluar")
    print("-------------------------------------------------")

    # Resize window supaya jelas
    cv2.namedWindow("LABELING", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("LABELING", 300, 300)

    for i, filepath in enumerate(files):
        filename = os.path.basename(filepath)
        print(f"[{i+1}/{len(files)}] {filename}")
        
        img = cv2.imread(filepath)
        if img is None: continue
        
        # Perbesar visualisasi 10x
        img_large = cv2.resize(img, (0,0), fx=10, fy=10, interpolation=cv2.INTER_NEAREST)
        
        cv2.imshow("LABELING", img_large)
        
        key = cv2.waitKey(0)
        
        # Exit
        if key == 27 or key == ord('q'): # ESC or q
            print("Keluar.")
            break
            
        # 0-9
        if ord('0') <= key <= ord('9'):
            digit = chr(key)
            
            # Construct new name
            # Old: raw_CODE_TPS_PASLON_posX.jpg
            # New: raw_CODE_TPS_PASLON_<digit>.jpg (menimpa suffix pos)
            # Tapi hati-hati kalau ada duplikat digit di paslon yg sama?
            # User minta format: ..._<nilai>.jpg.
            # Jika dalam satu paslon ada dua angka '1', naming conflict?
            # Contoh: 112 -> ..._1.jpg (Conflict).
            # Solusi aman: Pertahankan suffix unik, atau tambahkan counter?
            # User request: "raw_..._1.jpg", "raw_..._0.jpg". 
            # Ini mengimplikasikan nama file HARUS unik.
            # Jika user punya '11', maka file pertama '..._1.jpg', file kedua tidak bisa '..._1.jpg'.
            # Kita akan gunakan format: ..._<posisi>_<digit>.jpg untuk aman?
            # ATAU timpa total tapi tambah counter jika exist?
            # User request specific: "raw_..._1.jpg".
            # Mari kita coba rename, jika exist, tambah suffix _a, _b, dst.
            
            # Pattern dasar dari filename lama:
            # raw_KODE_TPS_PASLON_posX.jpg
            # Kita split di "_" terakhir ("posX.jpg")
            
            parts = filename.split("_")
            # parts = ["raw", "KODE", "TPS", "PASLON", "posX.jpg"]
            
            # Base prefix (everything except last part)
            prefix = "_".join(parts[:-1]) 
            
            new_filename = f"{prefix}_{digit}.jpg"
            new_path = os.path.join(INPUT_FOLDER, new_filename)
            
            # Cek duplikat (Handling Angka Kembar)
            # Request: Jika ada digit sama, tulis double/triple. Contoh: ..._9.jpg -> ..._99.jpg
            current_digit_str = digit
            while os.path.exists(new_path):
                 current_digit_str += digit # 9 -> 99 -> 999
                 new_filename = f"{prefix}_{current_digit_str}.jpg"
                 new_path = os.path.join(INPUT_FOLDER, new_filename)
            
            try:
                os.rename(filepath, new_path)
                print(f"   -> Renamed to: {new_filename}")
            except Exception as e:
                print(f"   [ERR] Gagal rename: {e}")
                
        elif key == 32: # Space
            print("   -> Skipped")
            continue
            
    cv2.destroyAllWindows()
    print("Selesai.")

if __name__ == "__main__":
    main()
