CREATE SCHEMA movie_list;
SET search_path TO movie_list;

CREATE TABLE users (
    user_id     BIGSERIAL PRIMARY KEY,
    user_name   TEXT NOT NULL UNIQUE
);

CREATE TABLE movies (
    movie_id    BIGSERIAL PRIMARY KEY,
    imdb_id     VARCHAR(12) UNIQUE,
    tmdb_id     INT UNIQUE,
    movie_name  TEXT,
    year        SMALLINT,
    duration    SMALLINT,
    original_language   TEXT,
    budget      INT,
    poster_path TEXT
);

CREATE TABLE user_movies (
    user_id     BIGINT NOT NULL,
    movie_id    BIGINT NOT NULL,
    rating      SMALLINT NOT NULL,
PRIMARY KEY (user_id, movie_id),
FOREIGN KEY (user_id)  REFERENCES users(user_id) ON DELETE CASCADE,
FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE
);

CREATE TABLE genres (
    genre_id    SERIAL PRIMARY KEY,
    genre_name  TEXT NOT NULL UNIQUE
);

INSERT INTO genres (genre_name) VALUES
    ('Action'),
    ('Adventure'),
    ('Animation'),
    ('Comedy'),
    ('Crime'),
    ('Documentary'),
    ('Drama'),
    ('Family'),
    ('Fantasy'),
    ('History'),
    ('Horror'),
    ('Music'),
    ('Mystery'),
    ('Romance'),
    ('Science Fiction'),
    ('Thriller'),
    ('TV Movie'),
    ('War'),
    ('Western');

CREATE TABLE movie_genres (
    movie_id    BIGINT NOT NULL,
    genre_id    BIGINT NOT NULL,
    PRIMARY KEY (movie_id, genre_id),
FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE,
FOREIGN KEY (genre_id) REFERENCES genres(genre_id)
);

CREATE TYPE oscar_status AS ENUM ('nominee', 'winner');

CREATE TABLE oscars (
    movie_id    BIGINT PRIMARY KEY,
    year        SMALLINT NOT NULL,
    status      oscar_status NOT NULL,
FOREIGN KEY (movie_id) REFERENCES movies(movie_id) ON DELETE CASCADE
);