from dotenv import load_dotenv
import os
import pandas as pd
import requests
from tqdm.auto import tqdm
import time

from utils import print_green, print_red, print_orange

load_dotenv()
TMDB_API_TOKEN = os.getenv("TMDB_API_TOKEN")
HEADERS = {"accept": "application/json", "Authorization": f"Bearer {TMDB_API_TOKEN}"}

def get_response(url):
    """
    Sends a GET request to the given URL and returns the response object on success.
    Retries up to 3 times (3-second delay) and raises an Exception on failure.
    """
    max_attempts = 3
    delay_sec = 3

    for attempt in range(max_attempts):
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
            return response

        except Exception as e:
            if attempt + 1 < max_attempts:
                print_red("Error: request attempt failed")
                print(f"Retrying in {delay_sec}s...")
                time.sleep(delay_sec)

            else:
                print_red("Error: Exhausted all retry attempts")
                raise

def try_again(function, *args, attempt):
    """
    Executes the given function with retry logic.
    Retries up to 3 times (3-second delay) and raises an Exception on failure.
    """
    max_attempts = 3
    delay_sec = 3

    if attempt < max_attempts:
        print(f"Retrying in {delay_sec}s...")
        time.sleep(delay_sec)
        return function(*args, attempt=attempt + 1)

    else:
        print_red("Error: exhausted all retry attempts")
        raise Exception

def get_tmdb_id(imdb_id, attempt=0):
    """
    Retrieves the TMDB ID associated with the specified IMDb ID.
    Returns both the TMDB ID and its media type if available, or -1 and None if no match is found.
    All exceptions and retries are handled by 'get_response' and 'try_again'.
    """
    url = f"https://api.themoviedb.org/3/find/{imdb_id}?external_source=imdb_id"
    response = get_response(url)

    if response.status_code == 200:
        data = response.json()

        media_types = ("movie_results", "person_results", "tv_results", "tv_episode_results", "tv_season_results")
        for media_type in media_types:
            results = data.get(media_type)

            if results:
                tmdb_id = results[0]["id"]
                if len(data["movie_results"]) + len(data["person_results"]) + len(data["tv_results"]) + len(data["tv_episode_results"]) + len(data["tv_season_results"]) == 1:
                    return tmdb_id, media_type
                else:
                    return -2, None

        return -1, None

    else:
        print_red(f"Error: got status code {response.status_code} (get_tmdb_id)")
        return try_again(get_tmdb_id, imdb_id, attempt=attempt)

def get_movie_details(tmdb_id, attempt=0):
    """
    Fetches detailed information for the given TMDB movie ID.
    Returns the response data as a JSON object on success.
    All exceptions and retries are handled by 'get_response' and 'try_again'.
    """
    url = f"https://api.themoviedb.org/3/movie/{tmdb_id}?language=en-US"
    response = get_response(url)

    if response.status_code == 200:
        return response.json()

    else:
        print_red(f"Error: got status code {response.status_code} (get_movie_details)")
        return try_again(get_movie_details, tmdb_id, attempt=attempt)

def get_tmdb_infos(raw_imdb_ids):
    """
    Collects TMDB metadata for the given list of IMDb IDs.
    Returns DataFrames for movie details and genres, and a list of skipped IMDb IDs.
    """
    if len(raw_imdb_ids) == 0:
        print_orange("Warning: IMDb ID list is empty – no information loaded")
        return None, None, None

    new_movie_details = []
    new_movie_genres = []
    invalid_imdb_ids = []

    imdb_ids = []
    for imdb_id in raw_imdb_ids:
        if imdb_id[:2] == "tt":
            imdb_ids.append(imdb_id)
        else:
            invalid_imdb_ids.append(imdb_id)
            print_orange(f"Warning: IMDb ID '{imdb_id}' is not valid – skipped")

    imdb_ids_pbar = tqdm(imdb_ids, desc=f"Collecting TMDB metadata for {len(imdb_ids)} movies")
    for imdb_id in imdb_ids_pbar:
        imdb_ids_pbar.set_postfix_str(f"IMDb ID '{imdb_id}'")

        tmdb_id, media_type = get_tmdb_id(imdb_id)

        if tmdb_id == -1:
            invalid_imdb_ids.append(imdb_id)
            print_orange(f"Warning: IMDb ID '{imdb_id}' returned no TMDB results – skipped")
            continue

        elif tmdb_id == -2:
            invalid_imdb_ids.append(imdb_id)
            print_orange(f"Warning: IMDb ID '{imdb_id}' returned ambiguous TMDB results – skipped")
            continue

        elif media_type != "movie_results":
            invalid_imdb_ids.append(imdb_id)
            print_orange(f"Warning: TMDB ID '{tmdb_id}' belongs to '{media_type}' – skipped")
            continue

        movie_results = get_movie_details(tmdb_id)

        new_movie_details.append(
            {
                "imdb_id": imdb_id,
                "tmdb_id": tmdb_id,
                "movie_name": movie_results["title"],
                "year": movie_results["release_date"][:4],
                "duration": movie_results["runtime"],
                "original_language": movie_results["original_language"],
                "budget": movie_results["budget"],
                "poster_path": movie_results["poster_path"]
            }
        )

        for genre in movie_results["genres"]:
            new_movie_genres.append(
                {
                    "imdb_id": imdb_id,
                    "genre_name": genre["name"]
                }
            )

    print_green(f"Successfully loaded details for {len(new_movie_details)} movies – {len(invalid_imdb_ids)} skipped")
    return pd.DataFrame(new_movie_details), pd.DataFrame(new_movie_genres), invalid_imdb_ids

if __name__ == "__main__":
    from src.imdb_ids_for_debug import imdb_ids_for_debug

    imdb_ids_test = [item["imdb_id"] for item in imdb_ids_for_debug]

    new_movie_details_test, new_movie_genres_test, invalid_imdb_ids_test = get_tmdb_infos(imdb_ids_test)

    print(new_movie_details_test)
    print(new_movie_genres_test)
    print(invalid_imdb_ids_test)
