import cloudscraper
from bs4 import BeautifulSoup
import json

def scrape_indotrading_companies():
    # url = "https://www.indotrading.com/tangerang/company/"
    url = "https://www.indotrading.com/tangerang/company/2"
    
    print("==================================================")
    print("[*] MEMULAI PROSES SCRAPING")
    print("==================================================\n")
    
    scraper = cloudscraper.create_scraper(browser={'browser': 'chrome', 'platform': 'windows', 'desktop': True})
    response = scraper.get(url)
    
    if response.status_code != 200:
        print(f"[!] Gagal mengakses web. Status: {response.status_code}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')
    
    company_cards = soup.find_all('div', class_=lambda c: c and 'k-company-card-list' in c)
    
    print(f"[*] TOTAL PERUSAHAAN DITEMUKAN: {len(company_cards)}")
    print("==================================================\n")

    if not company_cards:
        print("[!] Script tidak menemukan class 'k-company-card-list'.")
        print(f"[!] Judul Halaman yang didownload: {soup.title.string if soup.title else 'Tidak ada title'}")
        return

    extracted_data =[]

    for idx, card in enumerate(company_cards, start=1):
        print(f"--- Memproses Perusahaan Ke-{idx} ---")
        
        company_data = {
            "Nama Perusahaan": "",
            "Alamat": "",
            "Deskripsi": "",
            "Telepon": "",
            "Logo": "",
            "Link Profile": "",
            "Kategori": ""
        }
        
        img_tag = card.find('img')
        if img_tag:
            company_data["Logo"] = img_tag.get('data-src') or img_tag.get('src', '')
            company_data["Nama Perusahaan"] = img_tag.get('alt', '').strip()

        profile_link_tag = card.find('a', class_='product_title', href=True)
        if profile_link_tag:
            company_data["Link Profile"] = profile_link_tag.get('href', '').strip()
            if not company_data["Nama Perusahaan"]:
                company_data["Nama Perusahaan"] = profile_link_tag.get_text(strip=True)

        if not company_data["Nama Perusahaan"]:
            for a_tag in card.find_all('a'):
                text = a_tag.get_text(strip=True)
                if text:
                    company_data["Nama Perusahaan"] = text
                    break

        for a_tag in card.find_all('a', href=True):
            href = a_tag['href']
            if 'tel:' in href or 'wa.me' in href or 'whatsapp://' in href:
                raw_phone = href.replace('tel:', '').replace('https://wa.me/', '').replace('whatsapp://send?phone=', '')
                company_data["Telepon"] = raw_phone.strip()
                break

        category_tag = card.find('div', class_='wesell-section')
        if category_tag:
            company_data["Kategori"] = category_tag.get_text(" ", strip=True)

        all_texts = list(card.stripped_strings)
        for i, text in enumerate(all_texts):
            clean_text = text.lower()
            
            if clean_text in ['alamat', 'alamat:']:
                if i + 1 < len(all_texts):
                    company_data["Alamat"] = all_texts[i+1]
                    
            elif clean_text.startswith('tentang '):
                if i + 1 < len(all_texts):
                    company_data["Deskripsi"] = all_texts[i+1]
                    
            elif clean_text in['telepon', 'telepon:', 'telp', 'telp:']:
                if not company_data["Telepon"] and (i + 1 < len(all_texts)):
                    if not all_texts[i+1].startswith('Co'):
                        company_data["Telepon"] = all_texts[i+1]

        if company_data["Nama Perusahaan"]:
            extracted_data.append(company_data)
            print(f"    [+] SUCCESS: {company_data['Nama Perusahaan']}")
        else:
            print("    [!] FAILED: Format elemen perusahaan ini tidak terbaca.")
            
        print("")

    output_filename = "data_wordpress.json"
    try:
        with open(output_filename, "w", encoding="utf-8") as f:
            json.dump(extracted_data, f, ensure_ascii=False, indent=4)
        print("==================================================")
        print(f"[+] SELESAI! {len(extracted_data)} Data valid disimpan ke '{output_filename}'")
    except Exception as e:
        print(f"[!] Gagal menyimpan file: {e}")

if __name__ == "__main__":
    scrape_indotrading_companies()
