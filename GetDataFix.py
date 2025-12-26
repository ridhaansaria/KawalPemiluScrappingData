import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# --- KONFIGURASI ---
TARGET_COUNT = 50
OUTPUT_FOLDER = "dataset_raw_50"

# Target URL (Gunakan Kelurahan di Jakarta/Kota Besar agar pasti ada isinya)
TARGET_URLS = [
    "https://kawalpemilu.org/h/3602092011", 
    "https://kawalpemilu.org/h/3602092002", 
    "https://kawalpemilu.org/h/3602092007" ,
    "https://kawalpemilu.org/h/3602092016",
    "https://kawalpemilu.org/h/3602092005",
    "https://kawalpemilu.org/h/3602092017",
    "https://kawalpemilu.org/h/3602092013",
    "https://kawalpemilu.org/h/3602092014",
    "https://kawalpemilu.org/h/3602092010",
    "https://kawalpemilu.org/h/3602092018",
    "https://kawalpemilu.org/h/3602092001",
    "https://kawalpemilu.org/h/3602092012",
    "https://kawalpemilu.org/h/3602092021",
    "https://kawalpemilu.org/h/3602092006",
    "https://kawalpemilu.org/h/3602092019",
    "https://kawalpemilu.org/h/3602092004",
    "https://kawalpemilu.org/h/3602092003",
    "https://kawalpemilu.org/h/3602092015",
    "https://kawalpemilu.org/h/3602092020",
]

def setup_driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080") 
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

def download_image(url, folder, filename):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=20)
        if response.status_code == 200:
            path = os.path.join(folder, filename)
            with open(path, 'wb') as f:
                f.write(response.content)
            return True
    except Exception as e:
        print(f"      [ERR] Download: {e}", flush=True)
    return False

def extract_data_from_page(driver):
    script = """
    var items = document.querySelectorAll('.tps-item');
    var results = [];

    items.forEach(function(item) {
        var tpsNumberEl = item.querySelector('.tps-number');
        var tpsStr = "";
        
        if (tpsNumberEl) {
            tpsStr = tpsNumberEl.textContent.trim(); 
        } else {
            var tpsTd = item.querySelector('.tps');
            if (tpsTd) tpsStr = tpsTd.textContent.trim();
        }

        var tpsMatch = tpsStr.match(/#\s*(\d+)/);
        var tpsVal = tpsMatch ? tpsMatch[1] : null;

        if (!tpsVal) return; 

        var photoLinks = item.querySelectorAll('.foto-kpu a');
        
        photoLinks.forEach(function(link) {
            var href = link.getAttribute('href');
            if (href && href.includes('googleusercontent.com')) {
                results.push({
                    'tps': tpsVal,
                    'url': href
                });
            }
        });
    });

    return results;
    """
    return driver.execute_script(script)

def main():
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)

    print(f"--- MULAI SCRAPING (Fixed Version) ---", flush=True)
    driver = setup_driver()
    collected_count = 0 

    try:
        for url in TARGET_URLS:
            if collected_count >= TARGET_COUNT: break

            kode_kelurahan = url.split('/')[-1]
            print(f"\n[NAVIGASI] Buka: {kode_kelurahan}", flush=True)
            try:
                driver.get(url)
            except Exception as e:
                print(f"   [ERR] Navigasi Gagal: {e}", flush=True)
                continue

            try:
                WebDriverWait(driver, 20).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "mat-sidenav-content"))
                )
            except:
                print("   [INFO] mat-sidenav-content belum muncul.", flush=True)
            
            print("   Scrolling...", flush=True)
            try:
                for _ in range(5): 
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(2)
            except Exception as e:
                 print(f"   [ERR] Scroll error: {e}", flush=True)

            print("   Mengekstrak data...", flush=True)
            try:
                data_list = extract_data_from_page(driver)
            except Exception as e:
                print(f"   [ERR] Ekstraksi JS Error: {e}", flush=True)
                data_list = []

            print(f"   Ditemukan {len(data_list)} potensi gambar.", flush=True)

            for item in data_list:
                if collected_count >= TARGET_COUNT: break
                
                tps = item['tps']
                image_url = item['url']
                
                if not tps.isdigit(): continue

                filename = f"raw_{kode_kelurahan}_{tps.zfill(3)}.jpg"
                save_path = os.path.join(OUTPUT_FOLDER, filename)

                if os.path.exists(save_path):
                    continue

                print(f"   [DAPAT] TPS {tps} -> Download...", flush=True)
                if download_image(image_url, OUTPUT_FOLDER, filename):
                    collected_count += 1
                
    except Exception as e:
        print(f"CRITICAL ERROR: {e}", flush=True)
    finally:
        driver.quit()
        print(f"\n[SELESAI] Total berhasil: {collected_count} gambar.", flush=True)

if __name__ == "__main__":
    main()
