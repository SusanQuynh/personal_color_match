import pandas as pd
import csv 
import os
from unidecode import unidecode
import SimilarColor
import Database

class csvFunctions:
    def __init__(self,file_name=None):
        self.file_name = file_name
        self._FILTER_LIST = ["magic touch", "duo", "trio", "cheek to chic", "dual", "huebeam", "palette"]
        self.handy_file = "handy_file.csv"
        pass
    
    # Method to get the file name
    def csv_file_name(self):
        return self.file_name
    
    #read csv file
    def isExist(self):
        return os.path.exists(self.file_name)

    #append data to csv file
    #this need to be fix by read the name 
    def create_and_append_csv(self, dict_data=None):
        isExist = self.isExist()
        # if file exist, append data only
        data = zip(*dict_data.values())
        if isExist :
            with open(self.file_name, mode='a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                for row in data:
                    writer.writerow(row)
            file.close()
           
        # if file not exist, create file and write header and data
        else:
            with open(self.file_name, mode='w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                header = dict_data.keys()
                writer.writerow(header)
                for row in data:
                    writer.writerow(row)
            file.close()
            

    #remove duplicates in csv file based on SKU_num and Lips/Blushes columns, keep the first occurrence
    def remove_duplicates_in_csv_for_ulta_data(self):
        #read the csv file
        df = pd.read_csv(self.file_name)
        new_csv_path = self.file_name.split('.')[0] + '_non_duplicates.csv'
        if os.path.exists(new_csv_path):
            df1 = pd.read_csv(new_csv_path)
            with open(new_csv_path, 'a', newline='', encoding='utf-8') as csvfile:
                for row  in df.iterrows():
                    if row[1]['SKU_num'] not in df1['SKU_num'].values:
                        writer = csv.writer(csvfile)
                        writer.writerow(row[1])
        else:
        #drop all duplicates
            df.drop_duplicates(subset=['SKU_num', 'Lips/Blushes'], keep='first', inplace=True)
            #user new name for csv
            #new_csv_path = input("Enter the path for the new CSV file: ")
            #save the new csv
            df.to_csv(new_csv_path, index=False)
        self.file_name = new_csv_path

    def rename_folder(self, path):
        new_name = unidecode(path)
        # Code to rename the folder goes here
        return new_name
    
    
    def special_case(self, i):
        if '*AA*' in i:
            i = i.replace('*AA*', '')
        elif 'A"' in i:
            i = i.replace('A"', 'a')
        return i
    
    def rename_in_csv(self):
        df = pd.read_csv(self.file_name)
        #go through each row in the dataframe
        #change name that contains special characters cannot allow create folder
        for i in df.iterrows():
            df.at[i[0], 'Brands'] = self.rename_folder(i[1]['Brands'])
            df.at[i[0], 'Brands'] = self.special_case(df.at[i[0], 'Brands'])
            df.at[i[0], 'Items_name'] = self.rename_folder(i[1]['Items_name'])
            df.at[i[0], 'Items_name'] = self.special_case(df.at[i[0], 'Items_name'])
            df.at[i[0], 'Color_name'] = self.rename_folder(i[1]['Color_name'])
            df.at[i[0], 'Color_name'] = self.special_case(df.at[i[0], 'Color_name'])
        df.to_csv(self.file_name, index=False)
    
    def complete_csv(self):
        filter_list = ['color gap','filter']
        df = pd.read_csv(self.file_name)
        df = df.loc[~df['Color_code'].isin(filter_list)]
        df.to_csv('completed.csv', index=False)

    def filter_csv(self):
    #read csv file
        df = pd.read_csv(self.file_name)
        df = df.copy()

        #filter all sku products has in the list
        '''for i in sku_filter_list:
            sku = int(i)
            condition = (df['SKU_num'] == sku) & (df['Color_code'].isnull())
            df.loc[condition, 'Color_code'] = 'filter' '''

        #filter all product base on name
        for i in self._FILTER_LIST:
            text = i
            df1 = df[df['Items_name'].str.contains(text, case=False, na=False)]
            for row in df1.iterrows():
                sku = row[1]['SKU_num']
                condition = (df['SKU_num'] == sku) & (df['Color_code'].isnull())
                df.loc[condition, 'Color_code'] = 'filter'  # Example color code
                
        #filter special item can find color using other def
        ''' for i in special_put_back:
            condition = (df['Items_name'].str.contains(i, case=False, na=False)) & (df['Color_code'].notnull())
            df.loc[condition, 'Color_code'] = None'''
        df.to_csv(self.file_name, index=False)

    # filter the csv file and save the new csv file with only the product that need to figure out color by hand
    def filter_handling(self):
        filter_list = ['color gap','filter']
        df = pd.read_csv(self.file_name)
        #if the file exists then just add new to the exist file
        if os.path.exists(self.handy_file):
            #read existing file
            df1 = pd.read_csv(self.handy_file)
            #remove all data already in the existing file
            df = df.loc[~df['SKU_num'].isin(df1['SKU_num'])]
            pd.concat([df1, df], ignore_index=True).to_csv(self.handy_file, index=False)
        #file not exists
        else: 
            print("No existing file found. Creating a new one.")
            #create new file with filtered data need to collect color by hand
            df = df.loc[df['Color_code'].isin(filter_list)]
            df.to_csv(self.handy_file, index=False)

    def update_similar_colors_to_database(self):
        df = pd.read_csv(self.file_name)
        db = Database.Database()
        color = df['Color_code']
        base_color = db.return_base_colors()
        similar_check = SimilarColor.SimilarColor()
        for c in color:
            for b in base_color:
                base = " ".join(b)
                if similar_check.is_similar_rgb(c, base):
                    db.insert_similar_color_table(base, c)