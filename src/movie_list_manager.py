import io

from src.utils import print_green, print_orange

class MovieListManager:
    def __init__(self, db_connection):
        self.db_connection = db_connection

# MovieLens Data -------------------------------------------------------------------------------------------------------

    def load_movielens_from_staging(self):
        print("Inserting staged data into main tables...")

        query = f"""
        WITH unique_userid AS
        (SELECT DISTINCT userid FROM staging.ratings)        
        
        INSERT INTO users (user_name)
        SELECT
            'ML_user_' || userid
        FROM unique_userid
        ON CONFLICT (user_name) DO NOTHING
        RETURNING user_id
        """
        users_inserted = self.db_connection.run_sql(query, None)

        query = f"""
        INSERT INTO movies (imdb_id, movie_name)
        SELECT
            'tt' || _l.imdbid,
            LEFT(_m.title, LENGTH(_m.title) - 7)
        FROM staging.movies _m
        JOIN staging.links _l ON _l.movieid = _m.movieid
        ON CONFLICT (imdb_id) DO NOTHING
        RETURNING movie_id
        """
        movies_inserted = self.db_connection.run_sql(query, None)

        query = f"""
        INSERT INTO user_movies (user_id, movie_id, rating)
        SELECT
            u.user_id,
            m.movie_id,
            ((_r.rating::DOUBLE PRECISION) * 2)::SMALLINT
        FROM staging.ratings _r
        JOIN staging.links _l ON _l.movieid = _r.movieid
        JOIN movies m ON m.imdb_id = 'tt' || _l.imdbid
        JOIN users u ON u.user_name = 'ML_user_' || _r.userid 
        ON CONFLICT (user_id, movie_id) DO NOTHING
        RETURNING rating;
        """
        ratings_inserted = self.db_connection.run_sql(query, None)

        if len(users_inserted) == 0 and len(movies_inserted) == 0 and len(ratings_inserted) == 0:
            print_orange("Warning: no inserts performed – all staged data already exists in the main schema")
        else:
            print_green("Successfully loaded staged MovieLens data into the main schema")
            print(f"{len(users_inserted)} users inserted | {len(movies_inserted)} movies inserted | {len(ratings_inserted)} ratings inserted")

# Other Stuff ----------------------------------------------------------------------------------------------------------

    def get_imdb_ids_missing_metadata(self):
        query = f"SELECT imdb_id FROM movies WHERE tmdb_id IS NULL"
        result = self.db_connection.run_sql(query, None)

        print(f"Found {len(result)} IMDb IDs missing metadata")

        return [imdb_id[0] for imdb_id in result]

    def copy_df_to_staging(self, table_name, dataframe):
        table_columns = list(dataframe.columns)
        data_to_csv = dataframe.to_csv(index=False, header=True, na_rep="")

        query = f"""
        COPY staging.{table_name} ({", ".join(table_columns)})
        FROM STDIN WITH (FORMAT csv, HEADER true, DELIMITER ',', NULL '');
        """
        self.db_connection.run_copy_expert(query, io.StringIO(data_to_csv))

    def clear_staging(self):
        while True:
            user_input = input("Delete staging schema now? [y/n] ").strip().lower()

            if user_input == "y":
                print("Dropping staging schema...")
                self.db_connection.run_sql("DROP SCHEMA IF EXISTS staging CASCADE;", None)
                print("Staging schema dropped")
                break

            elif user_input == "n":
                print("Staging schema preserved")
                break

            else:
                print("Invalid input. Please enter 'y' or 'n'")

# TMDB Infos -----------------------------------------------------------------------------------------------------------

    def create_tmdb_staging_schema(self):
        print("Setting up TMDB staging area...")

        query = """
        CREATE SCHEMA IF NOT EXISTS staging;
        """
        self.db_connection.run_sql(query, None)

        query = """
            DROP TABLE IF EXISTS staging.tmdb_movie_genres;
            DROP TABLE IF EXISTS staging.tmdb_movie_infos;
            """
        self.db_connection.run_sql(query, None)

        query = """
        CREATE TABLE IF NOT EXISTS staging.tmdb_movie_infos (
            imdb_id             VARCHAR(12),
            tmdb_id             INT,
            movie_name          TEXT,
            year                SMALLINT,
            duration            SMALLINT,
            original_language   TEXT,
            budget              INT,
            poster_path         TEXT
        );
        """
        self.db_connection.run_sql(query, None)

        query = """
        CREATE TABLE IF NOT EXISTS staging.tmdb_movie_genres (
            imdb_id             VARCHAR(12),
            genre_name          TEXT
        );
        """
        self.db_connection.run_sql(query, None)

    def load_tmdb_from_staging(self, invalid_imdb_ids):
        print("Updating movies table and inserting genres...")

        query = f"""
        UPDATE movies m
        SET
            tmdb_id = _m.tmdb_id,
            movie_name = _m.movie_name,
            year = _m.year,
            duration = _m.duration,
            original_language = _m.original_language,
            budget = CASE
                WHEN _m.budget = 0 THEN NULL
                ELSE _m.budget
            END,
            poster_path = 'https://image.tmdb.org/t/p/w154'||_m.poster_path
        FROM staging.tmdb_movie_infos _m
        WHERE _m.imdb_id = m.imdb_id
        RETURNING movie_id;
        """
        updated_movies = self.db_connection.run_sql(query, None)

        query = f"""
        INSERT INTO movie_genres (movie_id, genre_id)
        SELECT
            m.movie_id,
            g.genre_id
        FROM staging.tmdb_movie_genres _mg
        JOIN movies m ON m.imdb_id = _mg.imdb_id
        JOIN genres g ON g.genre_name = _mg.genre_name
        ON CONFLICT (movie_id, genre_id) DO NOTHING
        RETURNING movie_id;
        """
        inserted_movie_genres = self.db_connection.run_sql(query, None)

        if invalid_imdb_ids:
            print("Deleting invalid IMDb IDS...")
            for invalid_imdb_id in invalid_imdb_ids:
                query = f"DELETE FROM movies WHERE imdb_id = %s;"
                self.db_connection.run_sql(query, (invalid_imdb_id,))

        print_green("Successfully loaded staged TMDB data into the main schema")
        print(f"{len(updated_movies)} movies updated | {len(inserted_movie_genres)} movie-genres inserted | {len(invalid_imdb_ids)} movies deleted")

# Oscars ---------------------------------------------------------------------------------------------------------------

    def create_oscars_staging_schema(self):
        print("Setting up Oscar staging area...")

        query = """
        CREATE SCHEMA IF NOT EXISTS staging;
        """
        self.db_connection.run_sql(query, None)

        query = """
        CREATE TABLE IF NOT EXISTS staging.oscars (
            movie_name      TEXT,
            year            SMALLINT,
            status          TEXT
        );
        """
        self.db_connection.run_sql(query, None)

    def insert_staged_oscars_into_db(self):
        print("Inserting Oscars into database...")

        query = f"""
        INSERT INTO oscars (movie_id, year, status)
        SELECT
            m.movie_id,
            _o.year,
            _o.status::oscar_status
        FROM staging.oscars AS _o
        JOIN movies m ON m.movie_name = _o.movie_name
        ON CONFLICT (movie_id) DO NOTHING;
        """
        self.db_connection.run_sql(query, None)

        print_green(f"Successfully loaded movie Oscar metadata")
