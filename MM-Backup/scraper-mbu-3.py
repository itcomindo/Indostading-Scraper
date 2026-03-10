import cloudscraper
from bs4 import BeautifulSoup
import json

def scrape_sample():
    url = "https://www.indotrading.com/tangerang/company/"
    
    print("[*] Membuat koneksi bypass Anti-Bot...")
    # Menginisialisasi scraper yang meniru browser Chrome di Windows
    scraper = cloudscraper.create_scraper(browser={
        'browser': 'chrome',
        'platform': 'windows',
        'desktop': True
    })
    
    print(f"[*] Mengambil sampel dari: {url}")
    try:
        response = scraper.get(url, timeout=15)
    except Exception as e:
        print(f"[!] Koneksi gagal/Timeout: {e}")
        return

    if response.status_code != 200:
        print(f"[!] Server merespon dengan status code {response.status_code}.")
        return

    # Parsing HTML
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Mencari semua elemen ul dengan class list-unstyled
    ul_elements = soup.find_all('ul', class_='list-unstyled')
    
    if not ul_elements:
        print("[!] Tidak ada elemen ul.list-unstyled yang ditemukan di halaman ini.")
        return

    sample_data =[]
    print(f"[*] Ditemukan {len(ul_elements)} elemen perusahaan. Mengekstrak data first-child...")
    
    for ul in ul_elements:
        # Mengambil first-child dari <ul> yaitu elemen <li> pertama
        first_li = ul.find('li')
        
        if first_li:
            # Ekstrak seluruh teks di dalam <li> tersebut
            text_content = first_li.get_text(strip=True, separator=" ")
            
            # Memisahkan string berdasarkan titik dua ":" untuk menjadi Label & Value
            if ':' in text_content:
                parts = text_content.split(':', 1)
                label = parts[0].strip()
                value = parts[1].strip()
            else:
                label = "Info Tambahan"
                value = text_content.strip()
                
            # Masukkan ke dalam format dictionary
            sample_data.append({
                label: value
            })

    # Simpan hasil sampel ke dalam file JSON
    output_filename = "sample_data.json"
    try:
        with open(output_filename, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, ensure_ascii=False, indent=4)
        print(f"[+] Sukses! Tersimpan {len(sample_data)} baris sampel data ke '{output_filename}'")
    except Exception as e:
        print(f"[!] Gagal menyimpan file: {e}")

if __name__ == "__main__":
    scrape_sample()
