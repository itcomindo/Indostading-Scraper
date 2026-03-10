import requests
from bs4 import BeautifulSoup
import json
import time

def scrape_indotrading():
    base_url = "https://www.indotrading.com/tangerang/company/"
    
    # Headers untuk keamanan (Spoofing User-Agent agar tidak diblokir server)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "id-ID,id;q=0.9,en-US;q=0.8,en;q=0.7",
        "Referer": "https://www.google.com/"
    }

    scraped_data =[]
    page = 1
    last_page_first_item = None # Untuk mencegah infinite loop
    
    # Menggunakan requests.Session() untuk performa (Reuse TCP Connection)
    with requests.Session() as session:
        session.headers.update(headers)
        
        while True:
            print(f"[*] Sedang memproses Halaman {page}...")
            
            # Handling URL untuk loop Next Page
            url = f"{base_url}?page={page}" if page > 1 else base_url
            
            try:
                response = session.get(url, timeout=15)
                # Berhenti jika halaman tidak ditemukan
                if response.status_code != 200:
                    print(f"[!] Server merespon dengan status code {response.status_code}. Berhenti.")
                    break
            except requests.RequestException as e:
                print(f"[!] Gagal terhubung di halaman {page}: {e}")
                break

            # Parsing DOM HTML dengan BeautifulSoup (sangat ringan)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Mencari semua elemen target: ul.list-unstyled
            ul_elements = soup.find_all('ul', class_='list-unstyled')
            
            if not ul_elements:
                print("[*] Tidak ada elemen ul.list-unstyled ditemukan. Scraping selesai.")
                break
                
            # Proteksi Keamanan: Mencegah infinite loop dari pagination situs web
            current_page_first_item = ul_elements[0].get_text(strip=True)
            if current_page_first_item == last_page_first_item:
                print("[*] Mencapai akhir data (mendeteksi duplikasi dengan halaman sebelumnya). Scraping selesai.")
                break
            last_page_first_item = current_page_first_item

            data_found_on_page = False
            
            for ul in ul_elements:
                # Mengambil first-child yaitu elemen 'li' yang pertama kali muncul
                first_li = ul.find('li')
                
                if first_li:
                    data_found_on_page = True
                    # Ekstrak semua teks di dalam 'li' (termasuk jika ada first-child di dalamnya seperti span/strong)
                    text_content = first_li.get_text(strip=True, separator=" ")
                    
                    # Logika ekstrak: Memisahkan Label dan Value berdasarkan titik dua ':'
                    if ':' in text_content:
                        parts = text_content.split(':', 1)
                        label = parts[0].strip()
                        value = parts[1].strip()
                    else:
                        label = "Informasi Tambahan"
                        value = text_content
                        
                    # Memasukkan format ke dictionary
                    scraped_data.append({
                        label: value
                    })
            
            if not data_found_on_page:
                print("[*] Halaman ini tidak memiliki elemen <li> yang dicari. Berhenti.")
                break

            # Mencari indikasi adanya tombol Next/Selanjutnya di web tersebut
            next_button = soup.find('a', string=lambda s: s and ('Next' in s or 'Selanjutnya' in s or '>>' in s))
            next_link_attr = soup.select_one('a[rel="next"]')
            
            if not next_button and not next_link_attr:
                print("[*] Tidak ada lagi tombol Next. Berhasil mencapai halaman terakhir.")
                break
                
            page += 1
            
            # Rate limiting (Keamanan): Jeda 2 detik agar tidak di-banned (Error 429 Too Many Requests)
            time.sleep(2)

    # Simpan hasil scraping ke file .json
    output_filename = "data_perusahaan_tangerang.json"
    try:
        with open(output_filename, 'w', encoding='utf-8') as f:
            # indent=4 membuat JSON diformat rapi & mudah dibaca
            json.dump(scraped_data, f, ensure_ascii=False, indent=4)
        print(f"\n[+] Sukses! Tersimpan {len(scraped_data)} data ke file '{output_filename}'")
    except Exception as e:
        print(f"[!] Gagal menyimpan ke file JSON: {e}")

if __name__ == "__main__":
    print("Memulai proses scraping...")
    scrape_indotrading()
