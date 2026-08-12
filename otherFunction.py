from fileinput import filename

import pandas as pd
import os 
import cv2
import numpy as np
from selenium import webdriver
from selenium.webdriver.common.by import By
import color_convert
import random
class otherFunction:
    def __init__(self, file_name=None):
        self.file_name = file_name
        pass

    #make other file which need to collect color by hand
        #download the image from url from the csv 
    def download_image(self, image_url, path, sku_num):
        #initialize the Chrome driver
        driver = webdriver.Chrome()
        driver.implicitly_wait(2)
        # Get to the webpage
        driver.get(image_url)
        # Find the image element
        image = driver.find_element(By.TAG_NAME, 'img')
        image.screenshot(f'{path}/{sku_num}.png')
        driver.quit()

    def create_directory(self, path):
        if not os.path.exists(path):
            os.makedirs(path)
    
    # Download image from url and save to the path with the name of sku number for future use to figure out the color code
    def create_folder_and_download_image(self):
        df = pd.read_csv(self.file_name)
        #go through each row in the dataframe
        for i in df.iterrows():
            #get the item name
            item = i[1]['Lips/Blushes']
            #create a directory for the item if it doesn't exist
            path = os.path.join(item)
            self.create_directory(path)
            #get the brand name
            brand = i[1]['Brands']
            #check if the brand name contains a '/'
            if '/' in brand:
                brand = brand.replace('/', '-')
            #create a directory for the brand if it doesn't exist
            path = os.path.join(path, brand)
            self.create_directory(path)
            #get the item name
            item_name = i[1]['Items_name']
            if '/' in item_name:
                item_name = item_name.replace('/', '-')
            if item_name.startswith("'"):
                item_name = item_name.split("'")[1]
            #check if the item name contains a ':'
            if ':' in item_name:
                item_name = item_name.replace(':', '-')
            #create a directory for the item if it doesn't exist
            path = os.path.join(path, item_name)
            self.create_directory(path)
            #get the color name
            color_name = i[1]['Color_name']
            #Get the image URL
            image_url = i[1]['Color_URL'].split('&')[0]
            #Get the SKU number
            sku_num = i[1]['SKU_num']
            #Download image if it doesn't exist
            path1 = os.path.join(path, str(sku_num)) + '.png'
            if not os.path.exists(path1):
                self.download_image(image_url, path, sku_num)

    def _check_circle_color(self, image):
        # 1. Get image shape to find the center and radius
        height, width = image.shape[:2]
        center_x = width // 2
        center_y = height // 2
        
        # Assuming the circle fits completely within the image dimensions
        radius = min(center_x, center_y)
        
        # 2. Find BGR code at the middle pixel
        # Convert to float to avoid uint8 overflow when adding and averaging later
        middle_bgr = image[center_y, center_x].astype(np.float32)
        
        # 3. Find 2 random pixels within the circle
        random_bgrs = []
        for _ in range(5): # Try up to 5 times to find 2 valid random pixels
            while len(random_bgrs) < 2:
                rand_x = random.randint(0, width - 1)
                rand_y = random.randint(0, height - 1)
                
                # Check if the generated point is inside the circle: (x - cx)^2 + (y - cy)^2 <= r^2
                if (rand_x - center_x) ** 2 + (rand_y - center_y) ** 2 <= radius ** 2:
                    random_bgrs.append(image[rand_y, rand_x].astype(np.float32))
                    
            # 4. Find the average BGR of the 3 pixels (middle + 2 random)
            avg_bgr = (middle_bgr + random_bgrs[0] + random_bgrs[1]) / 3.0
            if not np.allclose(avg_bgr, middle_bgr):
                return 'color gap'
            # 5. Check if the average BGR equals the middle pixel's BGR
            # Using np.allclose to safely handle floating-point comparisons
        if np.allclose(avg_bgr, middle_bgr):
            # 6. If equal, return the BGR code of the middle pixel
            code = color_convert.color_convert().rgb_to_hex(int(middle_bgr[2]), int(middle_bgr[1]), int(middle_bgr[0]))  # Convert BGR to RGB for hex
            return code
        else:
            # 7. If not equal, return the color gap (absolute difference)
            #color_gap = np.abs(avg_bgr - middle_bgr)
            return 'color gap'

    def take_color_add_to_csv(self):
        df = pd.read_csv(self.file_name)
        for i in df.iterrows():
            sku_num = i[1]['SKU_num']
            item = i[1]['Lips/Blushes']
            brand = i[1]['Brands']
            item_name = i[1]['Items_name']
            path = os.path.join(item, brand, item_name, str(sku_num) + '.png')
            if os.path.exists(path):
                image = cv2.imread(path)
                color_code = self._check_circle_color(image)
                df.loc[i[0], 'Color_code'] = color_code
        df.to_csv(self.file_name, index=False)



    
