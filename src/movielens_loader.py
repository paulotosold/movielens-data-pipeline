import os
from src.utils import print_green, print_red

class MovieLensLoader:
    def __init__(self, db_connection):
        self.db_connection = db_connection

    @staticmethod
    def _get_csv_infos(files_path, csv_file_names):
        csv_infos = []

        for csv_file_name in csv_file_names:
            with open(files_path + "/" + csv_file_name, "r", encoding="utf-8") as csv_file:
                header = csv_file.readline()
                columns = header.lower().strip().split(",")

                csv_infos.append(
                    {
                        "file_name": csv_file_name,
                        "columns": columns
                    }
                )

        return csv_infos

    def _reset_staging_area(self):
        drop_query = "DROP SCHEMA IF EXISTS staging CASCADE;"
        self.db_connection.run_sql(drop_query, None)

        create_query = "CREATE SCHEMA staging;"
        self.db_connection.run_sql(create_query, None)

    def _create_staging_tables(self, csv_infos):
        for csv in csv_infos:
            typed_columns = [column + " TEXT" for column in csv["columns"]]

            query = f"CREATE TABLE IF NOT EXISTS staging.{csv['file_name'][:-4].replace("-", "_")} ({', '.join(typed_columns)});"
            self.db_connection.run_sql(query, None)

    def _copy_csv_files_into_staging(self, files_path, csv_infos):
        for csv in csv_infos:
            file_path = files_path + "/" + csv["file_name"]
            with open(file_path, "r", encoding="utf-8") as csv_file:
                query = f"""
                    COPY staging.{csv['file_name'][:-4].replace("-", "_")} ({', '.join(csv['columns'])})
                    FROM STDIN WITH (FORMAT csv, HEADER true, DELIMITER ',', NULL '');
                    """
                self.db_connection.run_copy_expert(query, csv_file)

    def copy_csv_files_to_staging(self, files_path):
        try:
            all_file_names = os.listdir(files_path)
            csv_file_names = [name for name in all_file_names if name[-3:].lower() == "csv"]
        except FileNotFoundError:
            print_red(f"Error: input directory not found: {files_path}")
            raise
        except Exception as e:
            print_red(f"Error: failed to read input directory '{files_path}': {e}")
            raise

        if csv_file_names:
            print("Gathering CSV file information...")
            csv_infos = self._get_csv_infos(files_path, csv_file_names)
        else:
            print_red(f"Error: no CSV files found in input directory: {files_path}")
            raise

        print("Setting up staging area...")
        self._reset_staging_area()
        self._create_staging_tables(csv_infos)

        print("Copying CSV data into staging...")
        self._copy_csv_files_into_staging(files_path, csv_infos)

        users_staged = self.db_connection.run_sql("SELECT DISTINCT userid FROM staging.ratings", None)
        movies_staged = self.db_connection.run_sql("SELECT movieid FROM staging.movies", None)
        ratings_staged = self.db_connection.run_sql("SELECT rating FROM staging.ratings", None)

        print_green("Successfully loaded CSV data into the staging schema")
        print(f"{len(users_staged)} users staged | {len(movies_staged)} movies staged | {len(ratings_staged)} ratings staged")
