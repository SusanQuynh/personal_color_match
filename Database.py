import oracledb
import pandas as pd
import os   
from pathlib import Path
from dotenv import load_dotenv
import SimilarColor

class Database:
    def __init__(self, file_name="completed.csv"):
        self.file_name = file_name
        #with open('/run/secrets/db_password', 'r', encoding='utf-8') as f:
        #db_password = f.read().strip()
        # Get connection details from environment or use the repository's Oracle defaults.
        load_dotenv(dotenv_path=Path(__file__).with_name(".env"))
        self.My_user = os.getenv("DB_USER")
        self.My_password = os.getenv("DB_PASSWORD")
        self.My_host = os.getenv("DB_HOST")
        self.My_port = os.getenv("DB_PORT")
        self.My_service_name = os.getenv("DB_SERVICE")

        #oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_19_11")
        self.dsn = oracledb.makedsn(self.My_host, self.My_port, sid=self.My_service_name)
        self.connection = oracledb.connect(
            user=self.My_user,
            password=self.My_password,
            dsn=self.dsn
        )
        self.connection.autocommit = True  # Enable autocommit mode
        

    def _connect(self):
        return oracledb.connect(
            user=self.My_user,
            password=self.My_password,
            dsn=self.dsn
        )
        

    def duplicate_check(self, table_name, column_name, value):
        print(f"Checking for duplicates in table '{table_name}' for column '{column_name}' with value '{value}'")
        query = f"SELECT COUNT(*) FROM {table_name} WHERE {column_name} = :value"
        connection = None
        cursor = None
        try:
            connection = self._connect()
            cursor = connection.cursor()
            cursor.execute(query, value=value)
            count = cursor.fetchone()[0]
            return count > 0  # Return True if duplicate exists, False otherwise
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()

    def duplicate_color_check(self, value1, value2, column_name2 = "base_color_code", column_name1 = "similar_color_code", table_name = "all_similar_color_code"):
            #print(f"Checking for duplicates in table '{table_name}' for column '{column_name}' with value '{value}'")
            query = f"SELECT COUNT(*) FROM {table_name} WHERE {column_name1} = :value1 AND {column_name2} = :value2" 
            connection = None
            cursor = None
            try:
                connection = self._connect()
                cursor = connection.cursor()
                cursor.execute(query, value1=value1, value2=value2)
                count = cursor.fetchone()[0]
                return count > 0  # Return True if duplicate exists, False otherwise
            finally:
                if cursor is not None:
                    cursor.close()
                if connection is not None:
                    connection.close()
    
    def insert_data(self):
        df = pd.read_csv(self.file_name)
        # Replace pandas NaN values with None so that oracledb can insert them as NULL
        df = df.where(pd.notnull(df), None)
        connection = None
        cursor = None
        table_name = ["LIP_PRODUCT_INFO", "BLUSH_PRODUCT_INFO"]
        try:
            # Connect to the Oracle database
            connection = self._connect()
            cursor = connection.cursor()
            for index, row in df.iterrows():
                #check the item to put in the right table
                if row['Lips/Blushes'] == 'lip':
                    #print(row['SKU_num'], row['Brands'], row['Items_name'], row['Color_name'], row['Color_code'])
                    if self.duplicate_check(table_name[0], 'Sku_number', int(row['SKU_num'])):
                        print(f"Duplicate found for SKU_num {row['SKU_num']} in {table_name[0]}. Skipping insertion.")
                    else:
                        if row['SKU_num'] is None or row['Brands'] is None or row['Items_name'] is None or row['Color_name'] is None or row['Color_code'] is None:
                            print(f"Missing data for SKU_num {row['SKU_num']}. Skipping insertion.")
                            continue
                        cursor.execute(f"INSERT INTO {table_name[0]} (Sku_number, Brands, Item_name, Color_name, Color_code) VALUES (:1, :2, :3, :4, :5)", 
                                (int(row['SKU_num']), row['Brands'], row['Items_name'], row['Color_name'], row['Color_code']))
                        connection.commit()
                        print("Data inserted successfully.")
                elif row['Lips/Blushes'] == 'blush':
                    if self.duplicate_check(table_name[1], 'Sku_number', int(row['SKU_num'])):
                        print(f"Duplicate found for SKU_num {row['SKU_num']} in {table_name[1]}. Skipping insertion.")
                    else:
                        cursor.execute(f"INSERT INTO {table_name[1]} (Sku_number, Brands, Item_name, Color_name, Color_code) VALUES (:1, :2, :3, :4, :5)", 
                                    (int(row['SKU_num']), row['Brands'], row['Items_name'], row['Color_name'], row['Color_code']))
                        connection.commit()
                        print("Data inserted successfully.")
            
        except oracledb.DatabaseError as e:
            error, = e.args
            print(f"Database error occurred: {error.message}")
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()
    def fix_similar_color_table(self):
        connection = None
        cursor = None
        try:
            connection = self._connect()
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM all_similar_color_code")
            for row in cursor.fetchall():
                similar_color_code = row[0]
                base_color_code = row[1]
                similar_color = SimilarColor.SimilarColor()
                similar = similar_color.is_similar_rgb(similar_color_code, base_color_code)
                if similar:
                    print(f"Similar color pair: {similar_color_code} and {base_color_code} are similar.")
                else:
                    print(f"Similar color pair: {similar_color_code} and {base_color_code} are NOT similar. Deleting the row.")
                    cursor.execute("DELETE FROM all_similar_color_code WHERE similar_color_code = :1 AND base_color_code = :2", (similar_color_code, base_color_code))
                    connection.commit()
        except oracledb.DatabaseError as e:
            error, = e.args
            print(f"Database error occurred: {error.message}")
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()
    def insert_similar_color_table(self, base_color, similar_color, table_name = "all_similar_color_code"):
        connection = None
        cursor = None
        try:
            connection = self._connect()
            cursor = connection.cursor()
            if self.duplicate_color_check(similar_color, base_color):
                print("Duplicate color found. Skipping insertion.")
                return
            else:
                cursor.execute(f"INSERT INTO {table_name} (Base_color_code, Similar_color_code) VALUES (:1, :2)", (base_color, similar_color))
                connection.commit()
            print("Data inserted successfully.")
        except oracledb.DatabaseError as e:
            error, = e.args
            print(f"Database error occurred: {error.message}")
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()
    # Find similar colors and insert them into the database when delete the update csv 
    def find_similar_color_and_insert(self):
        connection = None
        cursor = None
        try:
            connection = self._connect()
            cursor = connection.cursor()
            update =SimilarColor.SimilarColor()
            for i in ["BLUSH_PRODUCT_INFO", "LIP_PRODUCT_INFO"]:
                cursor.execute(f"SELECT COLOR_CODE FROM {i}")
                similar_colors = cursor.fetchall()
                for color in similar_colors:
                    cursor.execute(f"SELECT COLOR_CODE FROM BASE_COLOR_CODE")
                    base_colors = cursor.fetchall()
                    for base_color in base_colors:
                        #print(f"Checking similarity between {color[0]} and {base_color[0]}")
                        if update.is_similar_rgb(color[0], base_color[0]):
                            print(f"Similar color pair: {color[0]} and {base_color[0]} are similar.")
                            self.insert_similar_color_table(base_color[0], color[0])
                        else:
                            print(f"Non-similar color pair: {color[0]} and {base_color[0]} are not similar.")
        except oracledb.DatabaseError as e:
            error, = e.args
            print(f"Database error occurred: {error.message}")
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()
    #return base colors
    def return_base_colors(self):
        connection = None
        cursor = None
        try:
            connection = self._connect()
            cursor = connection.cursor()
            cursor.execute("SELECT COLOR_CODE FROM BASE_COLOR_CODE")
            base_colors = cursor.fetchall()
            return list(base_colors)
        except oracledb.DatabaseError as e:
            error, = e.args
            print(f"Database error occurred: {error.message}")
        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()

    