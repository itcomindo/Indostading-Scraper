import cloudscraper
from bs4 import BeautifulSoup
import json

def scrape_sample():
    url = "https://www.indotrading.com/tangerang/company/"
    
    print("[*] Membuat koneksi ke server...")
    scraper = cloudscraper.create_scraper(browser={
        'browser': 'chrome',
        'platform': 'windows',
        'desktop': True
    })
    
    response = scraper.get(url)
    
    if response.status_code != 200:
        print(f"[!] Gagal mengakses web. Status: {response.status_code}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')
    
    print("[*] Mencari elemen target berdasarkan struktur DOM...")
    
    # CSS Selector spesifik sesuai gambar (Parent > Child)
    target_ul = soup.select_one('div.k-box-list-container div.k-box-list-item ul.list-unstyled')
    
    if not target_ul:
        print("[!] Elemen ul.list-unstyled di dalam k-box-list-container tidak ditemukan.")
        return

    # Mengambil first-child (elemen <li> yang pertama kali muncul / Laborindo Jaya Abadi)
    first_li = target_ul.find('li', recursive=False)
    
    if not first_li:
        print("[!] Tidak ada elemen <li> di dalam list tersebut.")
        return

    print("[+] Ditemukan first child <li>! Mengekstrak data...")
    
    sample_data = {}
    
    # 1. Ekstrak Nama Perusahaan (Biasanya menggunakan tag <a> pertama)
    title_elem = first_li.find('a')
    if title_elem:
        sample_data["Nama Perusahaan"] = title_elem.get_text(strip=True)

    # 2. Ambil seluruh sisa teks di dalam elemen <li> tersebut
    all_texts = list(first_li.stripped_strings)
    
    # 3. Format menjadi Label: Value
    for idx, text in enumerate(all_texts):
        # Hindari memasukkan nama perusahaan dua kali
        if title_elem and text == title_elem.get_text(strip=True):
            continue
            
        # Jika ada titik dua, pisahkan otomatis menjadi Label dan Value
        if ':' in text:
            parts = text.split(':', 1)
            sample_data[parts[0].strip()] = parts[1].strip()
        else:
            # Jika tidak ada titik dua, kita buatkan Label otomatis (misal: Info_1, Info_2)
            # Ini berguna agar Anda bisa melihat semua potongan data yang ada di dalamnya
            sample_data[f"Info_{idx}"] = text
            
    # Menyimpan file ke JSON
    output_filename = "sample_laborindo.json"
    with open(output_filename, "w", encoding="utf-8") as f:
        # Dibungkus list[] agar format JSON rapi
        json.dump([sample_data], f, ensure_ascii=False, indent=4)
        
    print(f"[+] Sukses! Data disimpan ke '{output_filename}'\n")
    
    # Menampilkan preview di terminal
    print("=== PREVIEW DATA ===")
    print(json.dumps([sample_data], ensure_ascii=False, indent=4))

if __name__ == "__main__":
    scrape_sample()
