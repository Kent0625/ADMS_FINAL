import pandas as pd
import sqlite3
import os

def clean_column_names(df):
    """Removes single/double quotes from column names."""
    df.columns = [c.replace("'", "").replace('"', "").strip() for c in df.columns]
    return df

def clean_string_values(df):
    """Removes quotes from string columns."""
    for col in df.select_dtypes(include=['object']):
        df[col] = df[col].astype(str).str.replace("'", "").str.replace('"', "").str.strip()
    return df

def transform_data():
    print("Starting Transformation...")
    
    # Paths
    staging_jp_path = os.path.join('data', 'Staging', 'japan staging area.db')
    staging_mm_path = os.path.join('data', 'Staging', 'myanmar staging area.db')
    transform_db_path = os.path.join('data', 'Transformation', 'transformation layer.db')
    
    os.makedirs(os.path.dirname(transform_db_path), exist_ok=True)
    
    conn_jp = sqlite3.connect(staging_jp_path)
    conn_mm = sqlite3.connect(staging_mm_path)
    conn_trans = sqlite3.connect(transform_db_path)
    
    # Currency Conversion Rate (JPY to USD)
    # Updated rate: 1 USD = 155.75 JPY
    JPY_TO_USD_RATE = 1 / 155.75 

    # ---------------------------
    # Process Japan Data
    # ---------------------------
    print("Processing Japan Data...")
    
    # 1. Sales
    df_sales_jp = pd.read_sql("SELECT * FROM sales_data", conn_jp)
    df_sales_jp = clean_column_names(df_sales_jp)
    df_sales_jp = clean_string_values(df_sales_jp)
    df_sales_jp['region'] = 'Japan'
    df_sales_jp.to_sql('clean_japan_sales', conn_trans, if_exists='replace', index=False)
    
    # 2. Items (Convert Currency)
    df_items_jp = pd.read_sql("SELECT * FROM japan_items", conn_jp)
    df_items_jp = clean_column_names(df_items_jp)
    # Price conversion
    df_items_jp['price'] = df_items_jp['price'] * JPY_TO_USD_RATE
    df_items_jp['region'] = 'Japan'
    df_items_jp.to_sql('clean_japan_items', conn_trans, if_exists='replace', index=False)

    # 3. Customers
    df_cust_jp = pd.read_sql("SELECT * FROM japan_Customers", conn_jp)
    df_cust_jp = clean_column_names(df_cust_jp)
    df_cust_jp['region'] = 'Japan'
    df_cust_jp.to_sql('clean_japan_customers', conn_trans, if_exists='replace', index=False)
    
    # ---------------------------
    # Process Myanmar Data
    # ---------------------------
    print("Processing Myanmar Data...")
    
    # 1. Sales
    df_sales_mm = pd.read_sql("SELECT * FROM sales_data", conn_mm)
    df_sales_mm = clean_column_names(df_sales_mm)
    df_sales_mm = clean_string_values(df_sales_mm)
    df_sales_mm['region'] = 'Myanmar'
    df_sales_mm.to_sql('clean_myanmar_sales', conn_trans, if_exists='replace', index=False)
    
    # 2. Items (Already USD)
    df_items_mm = pd.read_sql("SELECT * FROM myanmar_items", conn_mm)
    df_items_mm = clean_column_names(df_items_mm)
    # Rename columns to match Japan if needed (Japan: id,product_name,category,price vs Myanmar: id,name,type,price)
    # Standardizing item columns
    df_items_mm = df_items_mm.rename(columns={'name': 'product_name', 'type': 'category'})
    df_items_mm['region'] = 'Myanmar'
    df_items_mm.to_sql('clean_myanmar_items', conn_trans, if_exists='replace', index=False)

    # 3. Customers
    df_cust_mm = pd.read_sql("SELECT * FROM myanmar_customers", conn_mm)
    df_cust_mm = clean_column_names(df_cust_mm)
    df_cust_mm['region'] = 'Myanmar'
    df_cust_mm.to_sql('clean_myanmar_customers', conn_trans, if_exists='replace', index=False)
    
    conn_jp.close()
    conn_mm.close()
    conn_trans.close()
    print("Transformation Complete. Data saved to transformation layer.db")

if __name__ == "__main__":
    transform_data()