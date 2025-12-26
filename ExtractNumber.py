import cv2
import os
import glob
import numpy as np

# --- KONFIGURASI ---
INPUT_FOLDER = "dataset_cropped"
OUTPUT_FOLDER = "dataset_digits"

def extract_digits(filepath):
    """
    Memisahkan gambar strip kembar 3 menjadi 3 file digit terpisah.
    Metode: Contour detection untuk mencari 3 blob terbesar, fallback ke pembagian lebar rata.
    """
    img = cv2.imread(filepath)
    if img is None: 
        print(f"[ERR] Gagal baca: {filepath}")
        return

    # Preprocessing
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    
    # Thresholding (Inverted)
    thresh = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 11, 2)
    
    # IMPROVEMENT: Separate touching digits using Morphological Opening
    # This helps when digits like "00" are connected
    kernel = np.ones((3,3), np.uint8)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=1)
    
    # Find Contours
    contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Filter contours (Hapus noise kecil)
    h, w = img.shape[:2]
    min_area = (h * w) * 0.05 # Minimal 5% area
    candidates = []
    
    for c in contours:
        if cv2.contourArea(c) < min_area: continue
        x, y, cw, ch = cv2.boundingRect(c)
        candidates.append((x, y, cw, ch))
        
    # Sort left to right
    candidates.sort(key=lambda b: b[0])
    
    digits_found = []
    
    # LOGIC PEMISAHAN
    if len(candidates) == 3:
        # Ideal: Ditemukan tepat 3 kontur besar
        digits_found = candidates
    elif len(candidates) > 3:
        # Ditemukan > 3, ambil 3 terbesar berdasarkan area?
        # Atau merge yang dekat?
        # Ambil 3 yang paling "signifikan" secara horizontal (distribusi kiri-tengah-kanan)
        # Sederhananya ambil 3 terbesar area-nya, lalu sort X lagi
        # (Tapi bahaya kalau ada noise besar).
        # Fallback simplistic: Ambil 3 spread X
        digits_found = candidates[:3] # (Ini asumsi sudah sort X, tapi contour sort X belum tentu 3 digit utama berdampingan kalau ada noise di kiri)
        # Better: Sort by Area desc -> Take 3 -> Sort by X
        contours_by_area = sorted([(c, cv2.contourArea(c)) for c in contours], key=lambda x: x[1], reverse=True)
        top3 = [cv2.boundingRect(c[0]) for c in contours_by_area[:3]]
        top3.sort(key=lambda b: b[0])
        digits_found = top3
    else:
        # Fallback: < 3 kontur. Mungkin angka bersambung atau pudar.
        # Lakukan pemotongan Fixed Width (bagi 3 rata)
        step = w // 3
        digits_found = [
            (0, 0, step, h),
            (step, 0, step, h),
            (step*2, 0, step, h) # Sisa
        ]
        
    # PROCESS CROPPING
    filename = os.path.basename(filepath)
    # Ex: raw_6271021003_004_1.jpg (Kode_TPS_Paslon)
    base_name = filename.replace(".jpg", "")
    
    for i, box in enumerate(digits_found):
        x, y, cw, ch = box
        
        # Tambah padding sedikit biar tidak terlalu mepet
        pad = 2
        y1 = max(0, y - pad); y2 = min(h, y + ch + pad)
        x1 = max(0, x - pad); x2 = min(w, x + cw + pad)
        
        digit_crop = img[y1:y2, x1:x2]
        
        # Penamaan: raw_KODE_TPS_PASLON_POSISI.jpg
        # POSISI: 1 (Ratusan), 2 (Puluhan), 3 (Satuan)
        # User minta contoh: ..._1_1.jpg (Nilai). Kita tidak tahu nilai.
        # Kita pakai suffix "_p1", "_p2", "_p3" dulu.
        # Nanti user rename sesuai nilai.
        
        # Digit pertama (Ratusan) = index 0 -> digit '1'
        # Digit kedua (Puluhan) = index 1 -> digit '2'
        # Digit ketiga (Satuan) = index 2 -> digit '3'
        
        suffix_pos = i + 1 
        
        # NOTE: User minta digit VALUE (0-9). Karena kita tidak tau, kita pakai placeholder.
        # Kita pakai nama: ..._<PASLON>_digit<POSISI>.jpg
        out_name = f"{base_name}_pos{suffix_pos}.jpg"
        out_path = os.path.join(OUTPUT_FOLDER, out_name)
        
        try:
            cv2.imwrite(out_path, digit_crop)
        except: pass

def main():
    if not os.path.exists(OUTPUT_FOLDER): os.makedirs(OUTPUT_FOLDER)
    
    files = glob.glob(os.path.join(INPUT_FOLDER, "*.jpg"))
    if not files:
        print("Folder input kosong.")
        return
        
    print(f"Mengekstrak digit dari {len(files)} gambar...")
    
    for f in files:
        extract_digits(f)
        
    print("--- SELESAI ---")
    print(f"Hasil tersimpan di '{OUTPUT_FOLDER}'")
    print("Format nama: ..._pos1 (Ratusan), _pos2 (Puluhan), _pos3 (Satuan)")
    print("Silakan rename file sesuai angka yang tertera (manual labeling).")

if __name__ == "__main__":
    main()
