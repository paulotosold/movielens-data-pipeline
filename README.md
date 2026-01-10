# MovieLens Data Engineering Pipeline

An end-to-end data engineering project that ingests the MovieLens dataset with its user–movie interaction data, enriches it with external sources, and persists the result in a normalized PostgreSQL database using a fully containerized workflow.

The resulting dataset is designed to support data analysis and serve as a foundation for downstream machine learning model training.

## About the Project

The core idea of this project is to evolve the MovieLens dataset beyond its original scope.

By augmenting the original data with additional metadata and external information, the pipeline expands the analytical possibilities of the dataset and enables more expressive feature engineering for modeling and experimentation.

## Pipeline Overview

![Pipeline Overview](images/pipeline_overview.png)

The diagram above summarizes the end-to-end workflow used in this project.  

The raw MovieLens files are first loaded into the main database, establishing the base structure of movies and user ratings. Once the initial load is complete, each movie entry is enriched with additional metadata retrieved from the TMDB API and complemented with information gathered through web scraping.

After the enrichment stage, the consolidated dataset becomes analytics-ready and can be consumed by downstream applications (for example, through a Power BI dashboard) or used as a foundation for recommendation modeling and experimentation.

## Data Sources  

This project integrates three different data sources:

- **[MovieLens Dataset](https://grouplens.org/datasets/movielens/)**:  
The pipeline supports both the *ml-latest-small* dataset (for testing and development) and the *full ml-latest* dataset (for deployment). MovieLens provides the core structure of movies, user ratings, and stable identifiers used to link external metadata.  
  

- **[TMDB API](https://developer.themoviedb.org/docs/getting-started)**:  
Used to enrich each movie entry with additional attributes such as release year, runtime, genres, original language, budget, and poster URLs.  
  

- **[Wikipedia – Oscar Awards](https://en.wikipedia.org/wiki/Academy_Award_for_Best_Picture)**:  
Complementary award-related metadata — such as nominations and wins — is collected through targeted web scraping of the corresponding article.

## Database Schema  

![Database Schema](images/schema_movies_db.png)  

The database uses a normalized relational design with dedicated tables for movies, users, ratings, genres, and award information. Many-to-many relationships (such as users rating movies or movies belonging to multiple genres) are handled through association tables.

This structure keeps the dataset clean, consistent, and scalable, while supporting efficient analytical queries and feature engineering.

## How to Run the Project

The entire stack — PostgreSQL, Jupyter Notebook, and pgAdmin — runs in Docker containers managed by Docker Compose, with persistent volumes for PostgreSQL and pgAdmin to ensure data durability across restarts.

### Setup

Before starting the platform, create your '.env' file based on the provided '.env.example' template.

### Run

Start all services using Docker Compose:
```
docker compose up --build
```

Once the containers are running:
- Access Jupyter using the URL printed in the Docker console (http://localhost:8000/?token=<generated_token>).
- pgAdmin is available at http://localhost:8080 for inspecting the PostgreSQL database.

## **Analytics & Data Exploration**

The data pipeline produces a consolidated and analytics-ready PostgreSQL dataset that can be used as a foundation for multiple downstream use cases, such as exploratory analysis, dashboarding, and machine learning experimentation.

As an example of how this dataset can be consumed, a Power BI dashboard was built on top of the database to explore the enriched MovieLens data in an interactive way.

It enables the exploration of trends such as:

- the distribution of movies over time
- the most common genres in the catalog
- the breakdown of original languages
- the distribution of user ratings
- total number of movies and ratings
- average rating across the dataset
- a ranked list of top-rated movies with posters

The application connects directly to the PostgreSQL database and reflects the current state of the dataset produced by the pipeline.

Below is a snapshot of a Power BI dashboard built on top of this data pipeline:

![Power BI Dashboard](images/powerbi_dashboard.png)

## Technologies Used

- Python
- Pandas
- SQL/PostgreSQL
- Docker/Docker Compose
- Power BI 
- Git/GitHub
- Jupyter Notebook
- Beautiful Soup
- TMDB API