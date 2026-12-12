import argparse
import csv
import os
import re
import time
import requests
from bs4 import BeautifulSoup

WIKI_URL = "https://en.wikipedia.org/wiki/"
HEADERS = {
    "User-Agent": "Lab4CountryParser/1.0 (educational-project; python-requests)"
}
CACHE_DIR = "cache"
REQUEST_TIMEOUT = 10
REQUEST_DELAY = 1


def read_countries(filepath):
    countries = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            name = line.strip()
            if name:
                countries.append(name)
    return countries


def get_cache_path(country):
    filename = country.replace(" ", "_").replace("/", "_") + ".html"
    return os.path.join(CACHE_DIR, filename)


def fetch_page(country):
    """Возвращает кортеж (html, from_cache)."""
    cache_path = get_cache_path(country)
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            return f.read(), True

    url = WIKI_URL + country.replace(" ", "_")
    try:
        response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
    except requests.RequestException as err:
        print(f"Ошибка сети для {country}: {err}")
        return None, False

    if response.status_code != 200:
        print(f"Не удалось загрузить {country}: статус {response.status_code}")
        return None, False

    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as f:
        f.write(response.text)

    return response.text, False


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
                    cleaned = match.group(1).replace(",", "")
                    try:
                        num = float(cleaned)
                        return str(int(num)) if num.is_integer() else str(num)
                    except ValueError:
                        return ""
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

    city = get_capital(infobox)
    area = get_area(infobox)
    population = get_population(infobox)

    if not all([city, area, population]):
        print(f"Предупреждение: часть данных не найдена для {country}")

    return {
        "country": country,
        "city": city,
        "area": area,
        "population": population,
    }


def save_csv(data, filepath):
    fieldnames = ["country", "city", "area", "population"]
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Парсинг информации о странах с английской Википедии"
    )
    parser.add_argument(
        "--input",
        default="countries.txt",
        help="Путь к файлу со списком стран (по умолчанию countries.txt)",
    )
    parser.add_argument(
        "--output",
        default="countries_data.csv",
        help="Путь к выходному CSV-файлу (по умолчанию countries_data.csv)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    try:
        countries = read_countries(args.input)
    except FileNotFoundError:
        print(f"Входной файл {args.input} не найден")
        return

    results = []
    for idx, country in enumerate(countries):
        html, from_cache = fetch_page(country)
        source = "кэш" if from_cache else "сеть"
        print(f"Обрабатываю {country} ({source})...")

        if html:
            info = parse_country(html, country)
        else:
            info = {"country": country, "city": "", "area": "", "population": ""}
        results.append(info)

        if not from_cache and idx < len(countries) - 1:
            time.sleep(REQUEST_DELAY)

    save_csv(results, args.output)
    print(f"Готово, данные сохранены в {args.output}")


if __name__ == "__main__":
    main()