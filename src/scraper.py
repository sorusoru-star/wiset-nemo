import os
import requests
import sqlite3
import time

def flatten_data(d, parent_key='', sep='_'):
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(flatten_data(v, new_key, sep=sep).items())
        elif isinstance(v, list):
            if all(not isinstance(i, (dict, list)) for i in v):
                # list of primitives: join with comma to be readable
                items.append((new_key, ", ".join(str(i) for i in v) if v else None))
            else:
                for i, item in enumerate(v):
                    if isinstance(item, dict):
                        items.extend(flatten_data(item, f"{new_key}{sep}{i}", sep=sep).items())
                    else:
                        items.append((f"{new_key}{sep}{i}", item))
        else:
            items.append((new_key, v))
    return dict(items)

def create_table_from_columns(cursor, table_name, columns):
    # Typeless columns (NONE affinity)
    cols_def = ", ".join([f'"{col}"' for col in columns])
    create_stmt = f"CREATE TABLE IF NOT EXISTS {table_name} ({cols_def})"
    cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
    cursor.execute(create_stmt)

def insert_items(cursor, table_name, columns, flattened_items):
    if not flattened_items:
        return
    
    placeholders = ", ".join(["?"] * len(columns))
    cols_str = ", ".join([f'"{col}"' for col in columns])
    
    insert_stmt = f"INSERT INTO {table_name} ({cols_str}) VALUES ({placeholders})"
    
    # Executemany for faster batch insertion
    values_list = [[item.get(col) for col in columns] for item in flattened_items]
    cursor.executemany(insert_stmt, values_list)

def main():
    base_url = "https://www.nemoapp.kr/api/store/search-list"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    print("Fetching data from Nemo API...")
    
    all_flattened_items = []
    page_index = 0
    
    while True:
        params = {
            "Subway": "222",
            "Radius": "1000",
            "CompletedOnly": "false",
            "NELat": "37.505878771882756",
            "NELng": "127.02949608551558",
            "SWLat": "37.50027603403071",
            "SWLng": "127.02261800738589",
            "Zoom": "15",
            "SortBy": "29",
            "PageIndex": str(page_index)
        }
        
        print(f"Fetching Page {page_index}...")
        response = requests.get(base_url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        items = data.get('items', [])
        if not items:
            print("No more items found. Ending pagination.")
            break
            
        print(f"Fetched {len(items)} items from Page {page_index}.")
        all_flattened_items.extend([flatten_data(item) for item in items])
        
        page_index += 1
        time.sleep(0.5) # Sleep to be polite to the server

    if not all_flattened_items:
        print("No items collected overall.")
        return
        
    all_columns = []
    for item in all_flattened_items:
        for k in item.keys():
            if k not in all_columns:
                all_columns.append(k)

    # Paths
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    db_path = os.path.join(data_dir, 'nemo.db')
    print(f"Saving to database: {db_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    table_name = "nemo_items"
    create_table_from_columns(cursor, table_name, all_columns)
    insert_items(cursor, table_name, all_columns, all_flattened_items)
    
    conn.commit()
    conn.close()
    
    print(f"Data successfully flattened into {len(all_columns)} columns and saved {len(all_flattened_items)} total items.")

if __name__ == "__main__":
    main()
