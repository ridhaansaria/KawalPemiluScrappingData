import cv2
import os
import glob

# --- KONFIGURASI ---
INPUT_FOLDER = "dataset_raw_50"      # Folder tempat gambar mentah disimpan
OUTPUT_FOLDER = "dataset_cropped"    # Folder untuk menyimpan hasil potongan

def main():
    # 1. Buat folder output jika belum ada
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)

    # 2. Ambil semua file jpg dari folder input
    # Pola file: raw_KODEKEL_NOMORTPS.jpg
    files = glob.glob(os.path.join(INPUT_FOLDER, "raw_*.jpg"))
    
    if not files:
        print(f"Tidak ada file jpg di folder '{INPUT_FOLDER}'.")
        return

    print(f"Ditemukan {len(files)} gambar untuk diproses.")
    print("-------------------------------------------------")
    print("PETUNJUK PENGGUNAAN:")
    print("1. Jendela gambar akan muncul.")
    print("2. DRAG MOUSE untuk membuat kotak pada angka Paslon.")
    print("3. Tekan SPASI atau ENTER untuk konfirmasi potong.")
    print("4. Jika salah kotak, tekan 'c' untuk ulang.")
    print("-------------------------------------------------")

    for i, filepath in enumerate(files):
        filename = os.path.basename(filepath)
        print(f"\n[{i+1}/{len(files)}] Memproses: {filename}")
        
        # Parse nama file untuk mendapatkan Kode & No TPS
        # Contoh: raw_3602012001_004.jpg
        # parts = ["raw", "3602012001", "004.jpg"]
        parts = filename.replace(".jpg", "").split("_")
        
        if len(parts) < 3:
            print("   Format nama file salah, dilewati.")
            continue
            
        kode_kelurahan = parts[1]
        nomor_tps = parts[2] # Sudah 3 digit

        # Baca Gambar
        img = cv2.imread(filepath)
        if img is None:
            print("   Gagal membaca gambar.")
            continue

        # Agar layar tidak penuh jika gambar terlalu besar, kita resize tampilan saja
        # (Tapi crop tetap dilakukan di resolusi asli)
        # Untuk tool sederhana ini, kita pakai selectROI bawaan OpenCV.
        # selectROI biasanya auto-scale di window GUI, tapi kadang tidak.
        # Jika gambar terlalu besar (misal 4000px), kita resize dulu untuk display.
        
        scale_percent = 30 # Persen skala tampilan (sesuaikan dengan layar monitor Anda)
        width = int(img.shape[1] * scale_percent / 100)
        height = int(img.shape[0] * scale_percent / 100)
        dim = (width, height)
        
        # Gambar yang diperkecil untuk display
        img_display = cv2.resize(img, dim, interpolation=cv2.INTER_AREA)

        # --- LOOP UNTUK 3 PASLON ---
        for paslon in range(1, 4):
            valid_crop = False
            while not valid_crop:
                # Judul Window
                window_name = f"CROP PASLON {paslon} (File: {filename})"
                
                # Instruksi
                print(f"   -> Silakan seleksi area angka PASLON {paslon}...")
                
                # Fungsi Select ROI dari OpenCV
                # showCrosshair=True akan menampilkan garis bantu
                rect = cv2.selectROI(window_name, img_display, showCrosshair=True)
                
                # Tutup window seleksi segera setelah Enter
                cv2.destroyWindow(window_name)

                # rect format: (x, y, w, h) pada img_display
                x_small, y_small, w_small, h_small = rect

                # Jika user menekan Cancel (c) atau memilih area 0, skip/ulang
                if w_small == 0 or h_small == 0:
                    print("      Seleksi dibatalkan/kosong. Coba lagi.")
                    continue
                
                # Konversi koordinat kembali ke resolusi ASLI (High Res)
                factor = 100 / scale_percent
                x_real = int(x_small * factor)
                y_real = int(y_small * factor)
                w_real = int(w_small * factor)
                h_real = int(h_small * factor)

                # Lakukan Cropping pada gambar asli
                img_cropped = img[y_real:y_real+h_real, x_real:x_real+w_real]

                # Simpan Hasil
                # Format: raw_<kode_kelurahan>_<nomor TPS>_<nomor paslon>.jpg
                output_filename = f"raw_{kode_kelurahan}_{nomor_tps}_{paslon}.jpg"
                output_path = os.path.join(OUTPUT_FOLDER, output_filename)
                
                try:
                    cv2.imwrite(output_path, img_cropped)
                    print(f"      [OK] Tersimpan: {output_filename}")
                    valid_crop = True
                except:
                    print("      Gagal menyimpan. Coba lagi.")

    print("\n--- PROSES SELESAI ---")
    print(f"Cek folder '{OUTPUT_FOLDER}' untuk melihat hasil.")

if __name__ == "__main__":
    main()