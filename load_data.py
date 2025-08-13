import os
import pandas as pd
from sqlalchemy import create_engine

# === CONFIGURATION ===
CSV_DIRECTORY = 'tpcc_data'
# Change this for MySQL, SQLite, etc.
DB_URL = 'postgresql://neondb_owner:npg_0zZWkmG6PVfj@ep-delicate-bar-a8bw8ngt-pooler.eastus2.azure.neon.tech/neondb?sslmode=require&channel_binding=require'

# === CONNECT TO DATABASE ===
engine = create_engine(DB_URL)

# === LOAD CSV FILES ===
for filename in os.listdir(CSV_DIRECTORY):
    if filename.endswith('.csv'):
        table_name = os.path.splitext(filename)[0]
        file_path = os.path.join(CSV_DIRECTORY, filename)

        try:
            print(f"Processing {file_path} -> Table: {table_name}")
            df = pd.read_csv(file_path)

            # Insert into database; index=False prevents writing row numbers
            df.to_sql(table_name, engine, if_exists='append', index=False)
            print(f"Inserted {len(df)} rows into {table_name}")
        except Exception as e:
            print(f"Error inserting {file_path} into {table_name}: {e}")
