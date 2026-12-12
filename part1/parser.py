import csv
import re
import requests
from bs4 import BeautifulSoup

WIKI_URL = "https://en.wikipedia.org/wiki/"
HEADERS = {
    "User-Agent": "Lab4CountryParser/1.0 (educational-project; python-requests)"
}


def read_countries(filepath):
    countries = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            name = line.strip()
            if name:
                countries.append(name)
    return countries


def fetch_page(country):
    url = WIKI_URL + country.replace(" ", "_")
    response = requests.get(url, headers=HEADERS, timeout=10)
    if response.status_code != 200:
        print(f"Не удалось загрузить {country}: статус {response.status_code}")
        return None
    return response.text


def get_capital(infobox):
    for row in infobox.find_all("tr"):
        th = row.find("th")
        td = row.find("td")
        if th and td and "capital" in th.get_text(" ", strip=True).lower():
            for sup in td.find_all("sup"):
                sup.decompose()
            for link in td.find_all("a"):
                text = link.get_text(strip=True)
                if text:
                    return text
            return td.get_text("\n", strip=True).split("\n")[0].strip()
    return ""


def get_area(infobox):
    rows = infobox.find_all("tr")
    for i, row in enumerate(rows):
        th = row.find("th")
        if not th:
            continue
        header_text = th.get_text(" ", strip=True).lower()
        if header_text.startswith("area"):
            for tr in rows[i : i + 3]:
                td = tr.find("td")
                if not td:
                    continue
                for sup in td.find_all("sup"):
                    sup.decompose()
                text = td.get_text(" ", strip=True).replace("\xa0", " ")
                match = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*km", text)
                if match:
                    return match.group(1).replace(",", "")
    return ""


def get_population(infobox):
    rows = infobox.find_all("tr")
    for i, row in enumerate(rows):
        th = row.find("th")
        if not th:
            continue
        header_text = th.get_text(" ", strip=True).lower()
        if header_text.startswith("population"):
            candidates = [row]
            if i + 1 < len(rows):
                candidates.append(rows[i + 1])

            for tr in candidates:
                td = tr.find("td")
                if not td:
                    continue
                for sup in td.find_all("sup"):
                    sup.decompose()
                text = td.get_text(" ", strip=True).replace("\xa0", " ")

                mil_match = re.search(r"(\d+(?:[.,]\d+)?)\s*million", text, re.IGNORECASE)
                if mil_match:
                    val = float(mil_match.group(1).replace(",", "."))
                    return str(int(val * 1_000_000))

                formatted_match = re.search(r"\d{1,3}(?:,\d{3})+", text)
                if formatted_match:
                    return formatted_match.group(0).replace(",", "")

                num_match = re.search(r"\d+", text)
                if num_match:
                    return num_match.group(0)
    return ""


def parse_country(html, country):
    soup = BeautifulSoup(html, "html.parser")
    infobox = soup.find("table", class_="infobox")
    if not infobox:
        print(f"Инфобокс не найден для страны: {country}")
        return {"country": country, "city": "", "area": "", "population": ""}

    return {
        "country": country,
        "city": get_capital(infobox),
        "area": get_area(infobox),
        "population": get_population(infobox),
    }


def save_csv(data, filepath):
    fieldnames = ["country", "city", "area", "population"]
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


def main():
    countries = read_countries("countries.txt")
    results = []

    for country in countries:
        html = fetch_page(country)
        if html:
            info = parse_country(html, country)
        else:
            info = {"country": country, "city": "", "area": "", "population": ""}
        results.append(info)

    save_csv(results, "countries_data.csv")
    print("Готово, данные сохранены в countries_data.csv")


if __name__ == "__main__":
    main()