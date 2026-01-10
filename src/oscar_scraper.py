import requests
from bs4 import BeautifulSoup
import pandas as pd

from utils import print_red

headers = {"User-Agent": "Mozilla/5.0 (compatible; MyScraper/1.0)"}
url = "https://en.wikipedia.org/wiki/Academy_Award_for_Best_Picture"

def get_oscars():
    movies_oscars = []

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        soup = BeautifulSoup(response.content, "html.parser")

        try:
            tables = soup.find_all(class_="wikitable sortable sticky-header")

            for table in tables:
                table_rows = table.find_all("tr")

                for row in table_rows:
                    if row.find("i"):
                        movie_name = row.find("i").text

                        year_raw = row.find("i").find_previous("th").text
                        year = int(year_raw[:4])
                        if year < 1934:  # Before 1934, Oscars used year ranges — use the later year (1932/33 = 1933)
                            year = year + 1

                        if row.find("b"):
                            status = "winner"
                        else:
                            status = "nominee"

                        movies_oscars.append({"movie_name": movie_name, "year": year, "status": status})

        except Exception as e:
            print_red(f"Error while scraping: {e}")

    else:
        print_red(f"Error {response.status_code}")

    print(f"Loaded {len(movies_oscars)} Oscar nominations and wins")
    return pd.DataFrame(movies_oscars)

if __name__ == "__main__":
    movie_oscars_test = get_oscars()
    print(movie_oscars_test)
