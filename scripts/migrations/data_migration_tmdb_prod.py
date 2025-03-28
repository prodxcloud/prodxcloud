import os
import json
import logging
import boto3
import numpy as np
import psycopg2
import pandas as pd

from io import StringIO
from datetime import datetime

# Setup logger
logging.basicConfig(
    level=logging.INFO,  # Capture INFO and above
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",  # Log format
    handlers=[logging.StreamHandler()],  # Output to console
)
logger = logging.getLogger()
logger.setLevel(logging.INFO)

logger.info("Starting execution with hardcoded configuration.")

# The download_csv_from_s3 function remains unchanged (unused in main flow)
def download_csv_from_s3(bucket, key):
    """Download CSV from S3 and return as Pandas DataFrame"""
    logger.info(f"Downloading file from s3://{bucket}/{key}")
    s3 = boto3.client("s3")
    response = s3.get_object(Bucket=bucket, Key=key)
    csv_content = response["Body"].read().decode("utf-8")
    df = pd.read_csv(StringIO(csv_content))
    logger.info(
        f"Successfully loaded CSV with {len(df)} rows and {len(df.columns)} columns."
    )
    return df

def connect_to_postgres():
    """Establish connection to PostgreSQL using hardcoded parameters."""
    try:
        logger.info("Connecting to PostgreSQL database...")
        conn = psycopg2.connect(
            dbname="stagingmain",
            user="",
            password="",
            host="",
            port="5432"
        )
        logger.info("Successfully connected to PostgreSQL")
        return conn
    except Exception as e:
        logger.error(f"Error connecting to PostgreSQL: {e}")
        raise e

def create_movies_table(conn):
    """
    Table creation code remains in the file but is skipped if the table already exists.
    This avoids dropping the table (and dependent objects) when the table already exists.
    """
    try:
        cursor = conn.cursor()
        # Check if the table exists using PostgreSQL's to_regclass function
        cursor.execute("SELECT to_regclass('tmdb_tmdbmovie');")
        table_exists = cursor.fetchone()[0]
        if table_exists:
            logger.info("Table 'tmdb_tmdbmovie' already exists. Skipping table creation.")
            return
        else:
            # If table does not exist, drop it if exists and create it.
            drop_table_query = "DROP TABLE IF EXISTS tmdb_tmdbmovie;"
            create_table_query = """
            CREATE TABLE tmdb_tmdbmovie (
                id BIGSERIAL PRIMARY KEY,
                adult boolean NULL,
                backdrop_path character varying(1000) NULL,
                original_language character varying(1000) NULL,
                original_title character varying(1000) NULL,
                overview text NULL,
                poster_path character varying(400) NULL,
                release_date character varying(15) NULL,
                video boolean NULL,
                popularity double precision NULL,
                vote_average double precision NULL,
                vote_count BIGINT NULL,
                created timestamp with time zone NULL,
                tmdb_id BIGINT,
                content_url character varying(1000),
                image_url character varying(400) NULL,
                imdb_rating double precision NULL,
                letterboxd_rating double precision NULL,
                rotten_tomatoes_rating integer NULL,
                search_query character varying(1000) NULL,
                status character varying(20) NULL,
                streaming_platforms jsonb,
                trailer_url character varying(1000) NULL,
                user_flag boolean NULL,
                video_url character varying(400) NULL,
                year character varying(4) NULL,
                budget BIGINT NULL,
                homepage character varying(1000) NULL,
                imdb_id character varying(100) NULL,
                keywords text NULL,
                production_companies character varying(1000) NULL,
                production_countries character varying(1000) NULL,
                revenue BIGINT NULL,
                runtime BIGINT NULL,
                spoken_languages character varying(1000) NULL,
                tagline text NULL
            );
            """
            logger.info("Dropping existing table if it exists and creating new table...")
            cursor.execute(drop_table_query)
            cursor.execute(create_table_query)
            conn.commit()
            logger.info("Table 'tmdb_tmdbmovie' created successfully.")
    except Exception as e:
        logger.error(f"Error creating table: {e}")
        conn.rollback()
        raise e

def insert_data_to_postgres(conn, df):
    """Insert the data from DataFrame into the 'tmdb_tmdbmovie' table."""
    try:
        cursor = conn.cursor()
        for index, row in df.iterrows():
            insert_query = """
            INSERT INTO tmdb_tmdbmovie (
                adult, backdrop_path, original_language, original_title, overview, poster_path,
                release_date, popularity, vote_average, vote_count, tmdb_id, 
                image_url, status, budget, homepage, imdb_id, 
                keywords, production_companies, production_countries, revenue, runtime, spoken_languages, 
                tagline, created
            ) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(
                insert_query,
                (
                    row["adult"],
                    row["backdrop_path"],
                    row["original_language"],
                    row["original_title"],
                    row["overview"],
                    row["poster_path"],
                    row["release_date"],
                    row["popularity"],
                    row["vote_average"],
                    row["vote_count"],
                    row["id"],            # maps to tmdb_id
                    row["poster_path"],   # maps to image_url
                    row["status"],
                    row["budget"],
                    row["homepage"],
                    row["imdb_id"],
                    row["keywords"],
                    row["production_companies"],
                    row["production_countries"],
                    row["revenue"],
                    row["runtime"],
                    row["spoken_languages"],
                    row["tagline"],
                    datetime.now(),
                ),
            )
        conn.commit()
        logger.info(f"Successfully inserted {len(df)} rows into the 'tmdb_tmdbmovie' table.")
    except Exception as e:
        logger.error(f"Error inserting data into PostgreSQL: {e}")
        conn.rollback()
        raise e

def lambda_handler(event, context):
    """Main function to import data from local CSV into PostgreSQL."""
    logger.info("Starting data import execution.")

    # Step 1: Read CSV from local file with updated parameters
    try:
        csv_file_path = "./TMDB_movie_dataset_v11.csv"
        logger.info(f"Reading local CSV file from {csv_file_path}")
        df = pd.read_csv(
            csv_file_path,
            engine="python",
            on_bad_lines="skip"
        ).iloc[1001:2000]

        # Convert NaN values to None (which is treated as NULL in PostgreSQL) and Replace Negatives with 0
        df = df.where(pd.notna(df), None)
        numeric_columns = df.select_dtypes(include=[np.number]).columns  # Get all numeric columns
        df[numeric_columns] = df[numeric_columns].applymap(lambda x: max(x, 0) if x is not None else None)

        logger.info(
            f"Successfully loaded CSV with {len(df)} rows and {len(df.columns)} columns."
        )
    except Exception as e:
        logger.error(f"Failed to read local CSV file: {e}")
        return {"statusCode": 500, "body": json.dumps("Failed to read local CSV file")}

    # Step 2: Connect to PostgreSQL
    try:
        conn = connect_to_postgres()
    except Exception as e:
        logger.error(f"Failed to connect to PostgreSQL: {e}")
        return {"statusCode": 500, "body": json.dumps("Failed to connect to PostgreSQL")}

    # Step 3: Create (or skip creation of) the 'tmdb_tmdbmovie' table
    try:
        create_movies_table(conn)
    except Exception as e:
        logger.error(f"Failed to create 'tmdb_tmdbmovie' table: {e}")
        conn.close()
        return {"statusCode": 500, "body": json.dumps("Failed to create table")}

    # Step 4: Insert data from CSV into PostgreSQL
    try:
        insert_data_to_postgres(conn, df)
    except Exception as e:
        logger.error(f"Failed to insert data into 'tmdb_tmdbmovie' table: {e}")
        conn.close()
        return {"statusCode": 500, "body": json.dumps("Failed to insert data")}

    # Step 5: Close the connection
    try:
        conn.close()
        logger.info("PostgreSQL connection closed.")
    except Exception as e:
        logger.error(f"Failed to close PostgreSQL connection: {e}")

    return {"statusCode": 200, "body": json.dumps("Data successfully imported into PostgreSQL")}


if __name__ == "__main__":
    # For a normal Python program, we simulate an event and context
    result = lambda_handler(event={}, context=None)
    print("Result:", result)
