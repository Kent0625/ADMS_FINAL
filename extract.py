import pandas as pd
import sqlite3
import os
import glob

def load_csv_to_staging():
    """
    Loads source csv data to sqllite files in the staging area.
    """
    print("Starting Extraction...")
    
    # Define source directories and their corresponding staging databases
    sources = {
        'japan': {
            'dir': os.path.join('data', 'source', 'japan_store'),
            'db': os.path.join('data', 'Staging', 'japan staging area.db')
        },
        'myanmar': {
            'dir': os.path.join('data', 'source', 'myanmar_store'),
            'db': os.path.join('data', 'Staging', 'myanmar staging area.db')
        }
    }

    for region, config in sources.items():
        db_path = config['db']
        source_dir = config['dir']
        
        # Make sure staging dir exists (though it should based on file structure)
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Connect to SQLite
        conn = sqlite3.connect(db_path)
        print(f"Connected to {db_path}")

        # Find all CSV files in the source directory
        csv_files = glob.glob(os.path.join(source_dir, '*.csv'))
        
        for csv_path in csv_files:
            file_name = os.path.basename(csv_path)
            table_name = os.path.splitext(file_name)[0] # e.g., 'japan_items'
            
            print(f"  Loading {file_name} into table '{table_name}'...")
            
            try:
                # Read CSV
                # Note: The sales_data.csv seemed to have quoted headers and values, 
                # but pandas usually handles standard quoting well.
                # If there are issues, we might need quotechar='"' or similar.
                df = pd.read_csv(csv_path)
                
                # Load to SQL
                df.to_sql(table_name, conn, if_exists='replace', index=False)
                print(f"    - Success! {len(df)} rows loaded.")
            except Exception as e:
                print(f"    - Error loading {file_name}: {e}")
        
        conn.close()
        print(f"Finished loading {region} staging DB.\n")

if __name__ == "__main__":
    load_csv_to_staging()
