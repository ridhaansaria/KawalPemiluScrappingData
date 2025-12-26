import cv2
import os
import glob
import numpy as np

DIGIT_FOLDER = "dataset_digits"
CROP_FOLDER = "dataset_cropped"

def main():
    # 1. Map Parent -> [Child Files]
    # Child File Pattern: raw_KODE_TPS_PASLON_DIGIT_LABEL.jpg
    # Parent File Pattern: raw_KODE_TPS_PASLON.jpg
    
    digit_files = glob.glob(os.path.join(DIGIT_FOLDER, "*.jpg"))
    if not digit_files:
        print("Folder digit kosong.")
        return
        
    parent_map = {}
    
    print(f"Mengumpulkan data dari {len(digit_files)} file digit...")
    
    for df in digit_files:
        filename = os.path.basename(df)
        # raw_3602092002_001_1_0.jpg
        # Parent: raw_3602092002_001_1.jpg
        
        parts = filename.replace(".jpg", "").split("_")
        # parts = [raw, KODE, TPS, PASLON, ID_or_POS, LABEL]
        # BUT wait. `ExtractNumber` naming convention:
        # parent base_name = filename.replace(".jpg", "") -> `raw_..._1`
        # out_name = f"{base_name}_pos{suffix}.jpg"
        # LabelData renamed to: f"{prefix}_{digit}.jpg" where prefix is `_`.join(parts[:-1])
        
        # So structure:
        # Parent Name (Base) + "_" + Label
        # Example: 
        # Parent: raw_3602092002_001_1
        # LabelData: raw_3602092002_001_1 + "_" + 0 + .jpg
        
        # Parent Name (Base) detection
        # Strategy: raw_KODE_TPS_PASLON is the Parent.
        # Anything after that is label info.
        # parts indices: 0=raw, 1=KODE, 2=TPS, 3=PASLON
        
        if len(parts) >= 5:
            label_key = parts[4] # The first digit after paslon is the primary label
            # If filenames are like ..._1_0_1, the label is '0'. 
            # If filenames are ..._1_00, the label is '00'.
            # We take the part[4] as the label string.
            
            parent_name = "_".join(parts[:4]) # raw_KODE_TPS_PASLON
            
            if parent_name not in parent_map:
                parent_map[parent_name] = []
            
            # Note: We store the full label part for context, but for value we take char[0] later
            parent_map[parent_name].append({'file': df, 'label_str': label_key})
        
    print(f"Total Parent teridentifikasi: {len(parent_map)}")
    
    # 2. Process Each Parent
    success_count = 0
    
    for parent_name, children in parent_map.items():
        parent_path = os.path.join(CROP_FOLDER, parent_name + ".jpg")
        
        if not os.path.exists(parent_path):
            # Coba antisipasi jika sudah direname sebelumnya (misal sudah ada suffix angka)
            # Kita skip saja atau cari pattern `parent_name`*
            print(f"   [SKIP] Parent tidak ditemukan (mungkin sudah rename): {parent_name}")
            continue
            
        # Load Parent
        img_parent = cv2.imread(parent_path)
        if img_parent is None: continue
        
        gray_parent = cv2.cvtColor(img_parent, cv2.COLOR_BGR2GRAY)
        
        # Match each child to find X position
        valid_children = []
        
        for child in children:
            img_child = cv2.imread(child['file'])
            if img_child is None: continue
            
            gray_child = cv2.cvtColor(img_child, cv2.COLOR_BGR2GRAY)
            
            # Template Matching
            try:
                res = cv2.matchTemplate(gray_parent, gray_child, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
                
                # Check confidence?
                if max_val < 0.8:
                    print(f"      [WARN] Match low confidence ({max_val:.2f}) for {os.path.basename(child['file'])}")
                    
                x_pos = max_loc[0]
                
                # Parse Label Value
                # Jika "99", ambil "9"
                label_char = child['label_str'][0]
                
                valid_children.append({'x': x_pos, 'val': label_char})
                
            except Exception as e:
                print(f"      [ERR] Matching fail: {e}")
        
        if not valid_children: continue
        
        # Sort by X position
        valid_children.sort(key=lambda k: k['x'])
        
        # Construct Final Number string
        final_str = "".join([c['val'] for c in valid_children])
        
        # Rename Parent
        # New Name: raw_..._1.jpg -> raw_..._1_123.jpg
        new_parent_name = f"{parent_name}_{final_str}.jpg"
        new_parent_path = os.path.join(CROP_FOLDER, new_parent_name)
        
        try:
            os.rename(parent_path, new_parent_path)
            print(f"[RENAME] {parent_name} -> ..._{final_str}.jpg")
            success_count += 1
        except Exception as e:
            print(f"   [FAIL] Rename error: {e}")

    print("-------------------------------------------------")
    print(f"Selesai. {success_count} file parent berhasil diberi label otomatis.")

if __name__ == "__main__":
    main()
