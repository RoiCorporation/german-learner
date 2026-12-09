from datetime import datetime
import psycopg2
from dotenv import load_dotenv
import os


def update_stats(new_hit_rate_percentage: int, word_count: int) -> None:

    # Load environment variables from .env
    load_dotenv()

    # Fetch variables
    DATABASE_URL = os.getenv("DATABASE_URL")

    # Connect to the database
    connection = psycopg2.connect(DATABASE_URL)

    cursor = connection.cursor()

    # Create table if it doesn't exist
    cursor.execute(query="""
        CREATE TABLE IF NOT EXISTS stats (
            id SERIAL PRIMARY KEY,
            hit_rate_percentage INTEGER NOT NULL 
                CHECK (hit_rate_percentage >= 0)
                CHECK (hit_rate_percentage <= 100)
                DEFAULT 0,
            current_streak_days INTEGER NOT NULL
                CHECK (current_streak_days >= 0)
                DEFAULT 1,
            longest_streak_days INTEGER NOT NULL
                CHECK (longest_streak_days >= 0)
                DEFAULT 1,
            word_count INTEGER NOT NULL
                CHECK (word_count >= 0)
                DEFAULT 0,
            last_date_used DATE NOT NULL
                DEFAULT CURRENT_DATE
        );
    """)

    # Initialize values (only if table is empty)
    cursor.execute(query="""
        INSERT INTO stats (hit_rate_percentage, current_streak_days, longest_streak_days, word_count, last_date_used)
        SELECT 0, 1, 1, 0, CURRENT_DATE
        WHERE NOT EXISTS (
            SELECT 1 FROM stats
        );
    """)
    connection.commit()

    # Get current stats
    cursor.execute(query="SELECT * FROM stats;")
    _, _, current_streak_days, longest_streak_days, _, last_date_used = cursor.fetchall()[
        0]

    days_since_last_use = (datetime.date(datetime.now()) - last_date_used).days

    if 1 > days_since_last_use:
        # Don't count same-day runs for the streak calculation
        pass

    elif 1 == days_since_last_use:
        # Streak continues, it must be increased
        print((datetime.date(datetime.now()) - last_date_used).days)
        current_streak_days = current_streak_days + 1

    else:
        # Streak broken, it must be reset
        current_streak_days = 1

    #  Update longest streak
    if current_streak_days > longest_streak_days:
        longest_streak_days = current_streak_days

    # Update stats
    cursor.execute(query=f"""
        UPDATE stats 
        SET 
            (hit_rate_percentage, current_streak_days, longest_streak_days, word_count, last_date_used) = 
            ({new_hit_rate_percentage}, {current_streak_days}, {longest_streak_days}, {word_count}, CURRENT_DATE)
        WHERE id = 1;
    """)
    connection.commit()
