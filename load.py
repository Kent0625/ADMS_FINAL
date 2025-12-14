import pandas as pd
import sqlite3
import os

def load_presentation_and_analyze():
    print("Starting Load to Presentation Layer...")
    
    transform_db_path = os.path.join('data', 'Transformation', 'transformation layer.db')
    presentation_db_path = os.path.join('data', 'Presentation', 'BIG TABLE.db')
    
    os.makedirs(os.path.dirname(presentation_db_path), exist_ok=True)
    
    conn_trans = sqlite3.connect(transform_db_path)
    conn_pres = sqlite3.connect(presentation_db_path)
    
    # 1. Load Transformed Data
    print("  Loading data from Transformation DB...")
    df_sales_jp = pd.read_sql("SELECT * FROM clean_japan_sales", conn_trans)
    df_sales_mm = pd.read_sql("SELECT * FROM clean_myanmar_sales", conn_trans)
    
    df_items_jp = pd.read_sql("SELECT * FROM clean_japan_items", conn_trans)
    df_items_mm = pd.read_sql("SELECT * FROM clean_myanmar_items", conn_trans)
    
    df_cust_jp = pd.read_sql("SELECT * FROM clean_japan_customers", conn_trans)
    df_cust_mm = pd.read_sql("SELECT * FROM clean_myanmar_customers", conn_trans)
    
    # 2. Combine Data (Union)
    all_sales = pd.concat([df_sales_jp, df_sales_mm], ignore_index=True)
    all_items = pd.concat([df_items_jp, df_items_mm], ignore_index=True)
    all_cust = pd.concat([df_cust_jp, df_cust_mm], ignore_index=True)
    
    # 3. Denormalize (Merge/Join) into BIG TABLE
    print("  Merging datasets...")
    # Merge Sales + Items
    # Note: sales.product_id maps to items.id
    big_table = pd.merge(
        all_sales, 
        all_items, 
        left_on=['product_id', 'region'], 
        right_on=['id', 'region'], 
        how='left',
        suffixes=('_sales', '_item')
    )
    
    # Merge + Customers
    # Note: sales.customer_id maps to customers.id
    big_table = pd.merge(
        big_table,
        all_cust,
        left_on=['customer_id', 'region'],
        right_on=['id', 'region'],
        how='left',
        suffixes=('', '_cust')
    )
    
    # Clean up duplicate ID columns if desired, but keeping them is fine for traceability
    
    # Calculate Total Amount (Quantity * Price)
    # Price is now in USD for everyone
    big_table['total_amount'] = big_table['quantity'] * big_table['price']
    
    # 4. Save to Presentation DB
    print("  Saving BIG_TABLE to Presentation DB...")
    big_table.to_sql('consolidated_sales', conn_pres, if_exists='replace', index=False)
    
    print("Load Complete.\n")
    
    # ---------------------------
    # ANALYTICS (5 Insights)
    # ---------------------------
    print("=== ANALYTICS INSIGHTS ===")
    
    # Insight 1: Total Revenue by Region
    rev_by_region = big_table.groupby('region')['total_amount'].sum()
    print(f"\n1. Total Revenue by Region (USD):")
    print(rev_by_region)
    
    # Insight 2: Top Selling Category by Quantity
    top_cat = big_table.groupby('category')['quantity'].sum().sort_values(ascending=False).head(1)
    print(f"\n2. Top Selling Category (Quantity):")
    print(top_cat)
    
    # Insight 3: Average Rating by Branch
    # Assuming branch_id 1 in Japan is different from branch_id 1 in Myanmar, we group by region+branch
    avg_rating = big_table.groupby(['region', 'branch_id'])['rating'].mean()
    print(f"\n3. Average Customer Rating by Branch:")
    print(avg_rating)
    
    # Insight 4: Sales Count by Gender
    gender_sales = big_table['gender'].value_counts()
    print(f"\n4. Sales Transactions by Customer Gender:")
    print(gender_sales)
    
    # Insight 5: Most Valuable Product (Highest Revenue Generation)
    top_product = big_table.groupby('product_name')['total_amount'].sum().sort_values(ascending=False).head(3)
    print(f"\n5. Top 3 Products by Total Revenue (USD):")
    print(top_product)
    
    conn_trans.close()
    conn_pres.close()

if __name__ == "__main__":
    load_presentation_and_analyze()