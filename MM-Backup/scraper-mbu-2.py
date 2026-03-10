from curl_cffi import requests
from bs4 import BeautifulSoup
import json
import time

def scrape_indotrading():
    base_url = "https://www.indotrading.com/tangerang/company/"
    scraped_data =[]
    page = 1
    last_page_first_item = None
    
    # Menggunakan curl_cffi untuk meniru browser Chrome versi 120 secara sempurna
    # Ini akan mem-bypass proteksi 403 Forbidden / Anti-Bot
    with requests.Session(impersonate="chrome120") as session:
        while True:
            print(f"[*] Sedang memproses Halaman {page}...")
            
            url = f"{base_url}?page={page}" if page > 1 else base_url
            
            try:
                # Kita tambahkan timeout dan referer agar terlihat senatural mungkin
                response = session.get(
                    url, 
                    timeout=20,
                    headers={"Referer": "https://www.google.com/"}
                )
                
                if response.status_code != 200:
                    print(f"[!] Server merespon dengan status code {response.status_code}. Berhenti.")
                    # Jika masih 403, kita print sedikit HTML-nya untuk melihat pesan dari server
                    if response.status_code == 403:
                        print("    -> Terblokir oleh proteksi Firewall/Cloudflare.")
                    break
            except Exception as e:
                print(f"[!] Gagal terhubung di halaman {page}: {e}")
                break

            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Mencari elemen target
            ul_elements = soup.find_all('ul', class_='list-unstyled')
            
            if not ul_elements:
                print("[*] Tidak ada elemen ul.list-unstyled ditemukan. Scraping selesai.")
                break
                
            # Proteksi infinite loop
            current_page_first_item = ul_elements[0].get_text(strip=True)
            if current_page_first_item == last_page_first_item:
                print("[*] Mencapai akhir data (mendeteksi duplikasi). Scraping selesai.")
                break
            last_page_first_item = current_page_first_item

            data_found_on_page = False
            
            for ul in ul_elements:
                # Mengambil first-child yaitu elemen 'li' pertama
                first_li = ul.find('li', recursive=False)
                
                if first_li:
                    data_found_on_page = True
                    
                    # Mencari first-child di dalam 'li' tersebut dan mengekstrak teksnya
                    # Jika li memiliki tag anak pertama (misal span/b/a), ambil; jika tidak, ambil isi teks li langsung
                    first_child_of_li = first_li.find() 
                    
                    if first_child_of_li:
                        text_content = first_child_of_li.get_text(strip=True, separator=" ")
                    else:
                        text_content = first_li.get_text(strip=True, separator=" ")
                    
                    # Memisahkan Label dan Value berdasarkan ":"
                    if ':' in text_content:
                        parts = text_content.split(':', 1)
                        label = parts[0].strip()
                        value = parts[1].strip()
                    else:
                        label = "Info"
                        value = text_content
                        
                    # Simpan data ke list
                    if label or value:
                        scraped_data.append({label: value})
            
            if not data_found_on_page:
                print("[*] Halaman ini tidak memiliki format elemen yang dicari. Berhenti.")
                break

            # Cek apakah ada halaman selanjutnya
            next_link = soup.select_one('a[rel="next"]')
            if not next_link:
                print("[*] Tidak ada lagi tombol Next. Berhasil mencapai halaman terakhir.")
                break
                
            page += 1
            # Jeda agar tidak terkena Rate Limit
            time.sleep(3)

    # Simpan hasil
    output_filename = "data_perusahaan_tangerang.json"
    try:
        with open(output_filename, 'w', encoding='utf-8') as f:
            json.dump(scraped_data, f, ensure_ascii=False, indent=4)
        print(f"\n[+] Sukses! Tersimpan {len(scraped_data)} data ke file '{output_filename}'")
    except Exception as e:
        print(f"[!] Gagal menyimpan JSON: {e}")

if __name__ == "__main__":
    print("Memulai proses scraping dengan bypass Anti-Bot...")
    scrape_indotrading()
