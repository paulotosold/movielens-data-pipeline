import psycopg2
import time
from src.utils import print_green, print_red

class DBConnection:
    """
    Manages a persistent connection to a PostgreSQL database.
    Receives database connection configuration at initialization and
    handles connection setup, reconnection, and SQL execution via psycopg2.
    Raises 'psycopg2.DatabaseError' on connection or execution failures.
    """
    def __init__(self, dbname, user, password, host, port):
        self.__db_config = {
            "dbname": dbname,
            "user": user,
            "password": password,
            "host": host,
            "port": port
        }
        self.connection = None
        self._connect_to_db()

    def _connect_to_db(self):
        """
        Attempts to connect to the PostgreSQL database using
        credentials from 'self.__db_config', up to 3 times with a 3s delay.
        Logs success or failure. Raises 'psycopg2.DatabaseError' if all attempts fail.
        """
        max_tries = 3
        delay_sec = 3
        dbname = self.__db_config['dbname']

        for attempt in range(max_tries):
            print(f"Connecting to database '{dbname}'... ({attempt + 1}/{max_tries})")

            try:
                self.connection = psycopg2.connect(**self.__db_config)
                print_green("Successfully opened connection")
                self.run_sql("SET search_path TO movie_list;", None)
                return

            except psycopg2.DatabaseError as e:
                print_red("Error: connection failed")

                if attempt + 1 < max_tries:
                    print(f"Retrying in {delay_sec}s...")
                    time.sleep(delay_sec)

                else:
                    print_red("Error: connection failed")
                    raise

    def _check_connection(self):
        """
        Verifies the current database connection.
        Returns True if the connection is open and responsive.
        Returns False if the connection is closed or the ping query fails.
        """
        if self.connection is None or self.connection.closed == 1:
            return False

        try:
            with self.connection.cursor() as cursor:
                cursor.execute("SELECT 1;")
            return True

        except psycopg2.DatabaseError:
            return False

    def run_sql(self, query, args):
        """
        Executes the given SQL query with the provided arguments.
        Returns results if available, otherwise None.
        Logs success and errors. Raises 'psycopg2.DatabaseError' on failure.
        """
        if not self._check_connection():
            self._connect_to_db()

        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, args)
                self.connection.commit()

                try:
                    result = cursor.fetchall()
                    return result

                except psycopg2.ProgrammingError:
                    return None

        except psycopg2.DatabaseError as e:
            print_red("Error: failed to execute query")
            raise

    def run_copy_expert(self, query, csv_data):
        """
        Executes a COPY command using the provided SQL statement and CSV file-like data.
        Raises 'psycopg2.DatabaseError' on failure.
        """
        if not self._check_connection():
            self._connect_to_db()

        try:
            with self.connection.cursor() as cursor:
                cursor.copy_expert(query, csv_data)
                self.connection.commit()

        except psycopg2.DatabaseError as e:
            print_red("Error: failed to execute query")
            raise

    def close_connection(self):
        """
        Closes the current database connection.
        Logs success or failure. Raises 'psycopg2.Error' if closing fails.
        """
        try:
            self.connection.close()
            print_green("Successfully closed connection")
        except psycopg2.Error as e:
            print_red("Error: failed to close connection")
            raise
