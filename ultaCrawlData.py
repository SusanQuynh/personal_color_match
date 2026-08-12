from selenium.webdriver.chrome.options import Options
import pandas as pd
import urllib3
import os
import shutil
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import Database
from selenium.webdriver.common.by import By
import multiprocessing
from multiprocess import Pool

class ultaCrawlData:
    def __init__(self):
        self.ulta_url = "https://www.ulta.com"
        self.product_info = {'Lips/Blushes': [], 'SKU_num': [], 'Brands': [], 'Items_name': [], 'Color_name': [], 'Color_URL': [], 'Color_code': []}
        self.counter = 0

    #return the product info dictionary
    def get_dict_product_info(self):
        return self.product_info

    def get_stable_chrome_options(self):
        options = Options()
        
        # --- WSL & Multiprocessing Stability ---
        options.add_argument("--headless=new")       # 'new' is more stable for parallel tasks
        options.add_argument("--no-sandbox")         # Required for WSL
        options.add_argument("--disable-dev-shm-usage") # Uses /tmp instead of /dev/shm
        options.add_argument("--disable-gpu")
        
        # --- Prevent "Offline" & Connection Errors ---
        options.add_argument("--proxy-server='direct://'") # Bypass system proxy checks
        options.add_argument("--proxy-bypass-list=*")
        options.add_argument("--disable-blink-features=AutomationControlled")
        
        # --- Reduce Resource Usage ---
        options.add_argument("--blink-settings=imagesEnabled=false") # Don't load images
        options.add_argument("--disable-extensions")
        options.add_argument("--no-first-run")
        options.add_argument("--no-default-browser-check")
        
        # Force a specific binary if in WSL
        options.binary_location = "/usr/bin/google-chrome" 
        
        return options
    
    def go_to_page(self,url,driver):
        driver.get(url)
        driver.implicitly_wait(10)
        return driver
    
    def get_product_info(self,link,item):
        product_info = {'Lips/Blushes': [], 'SKU_num': [], 'Brands': [], 'Items_name': [], 'Color_name': [], 'Color_URL': [], 'Color_code': []}
        driver = None
        try:
            driver = webdriver.Chrome( options=self.get_stable_chrome_options())
        except Exception as e:
            print("Error initializing driver for link: ", link)
            print(f"Error: {e}")
            return product_info

        while self.counter < 3:
            try:
                driver.implicitly_wait(10)
                # This silences the specific warning
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                driver = self.go_to_page(link, driver)
                driver.implicitly_wait(10)
                #Find the brand and item name of the product
                info = driver.find_element(By.CSS_SELECTOR, ".ProductInformation")
                driver.implicitly_wait(10)
                #Get the text and split it into lines
                info = info.text.split("\n")
                brand = info[0]
                item_name = info[1]

                # Check if the product has color information
                color_info = driver.find_elements(By.CSS_SELECTOR,'.Swatch__image > img')
                driver.implicitly_wait(10)
                if len(color_info) == 0:
                    print("No color information found for this product.")
                #Get the color names and image URLs
                color_name = [name.get_attribute('alt') for name in color_info]
                color_img = [img.get_attribute('src') for img in color_info]
                try:
                    df = Database.Database()
                except Exception as e:
                    print("Error initializing Database class: ", e)
                    return product_info
                #df = pd.read_csv("product_info_final.csv")
                for i in range(len(color_info)):
                    color_img_temp = color_img[i]
                    sku_num = color_img_temp.split('/')[-1].split('_')[0]
                    duplicate_check = False
                    if item == "lip":
                        if(df.duplicate_check("LIP_PRODUCT_INFO", "SKU_NUMBER", sku_num)):
                            duplicate_check = True
                    elif item == "blush":
                        if(df.duplicate_check("BLUSH_PRODUCT_INFO", "SKU_NUMBER", sku_num)):
                            duplicate_check = True
                    color_name_temp = color_name[i]
            
                    if duplicate_check:
                        print("Duplicate SKU found, skipping: ", sku_num)
                        self.counter += 1
                        continue 
                    else:  
                        product_info['Lips/Blushes'].append(item)
                        product_info['SKU_num'].append(sku_num)
                        product_info['Brands'].append(brand)
                        product_info['Items_name'].append(item_name)
                        product_info['Color_name'].append(color_name_temp)
                        product_info['Color_URL'].append(color_img_temp)
                        product_info['Color_code'].append('')
                    print("Current product info: ", product_info)
            except Exception as e:
                print("Error processing link: ", link)
                print(f"Error: {e}")
                return product_info
            finally:
                if driver is not None:
                    driver.quit()
                self.counter = 0    
            return product_info
            
    def find_next_page(self,url):
        driver = None
        next_page_url = None
        try:
            #Open the page with Selenium to find the next page link
            driver = webdriver.Chrome( options=self.get_stable_chrome_options())
            driver.implicitly_wait(10)
            driver = self.go_to_page(url,driver)
            driver.implicitly_wait(10)
            #Find if there is a next page link and get the URL
            next_page = driver.find_element(By.CSS_SELECTOR, ".ProductListingWrapper__LoadContent a")
            next_page_url = next_page.get_attribute('href')
            #return next_page_url
        except Exception as e:
            print("It's all pages loaded.")
            return None
        finally:
            if driver is not None:
                driver.implicitly_wait(10)
                driver.quit()
        return next_page_url
        
    #Crawl all the product links from the starting URL and return a list of links 
    def crawl_all_links(self, start_url):
        driver = None
        links = list()
        try:
            #driver_path = '"//wsl.localhost//Ubuntu//usr//local//bin//chromedriver"' # Path to your chromedriver executable
            driver = webdriver.Chrome( options=self.get_stable_chrome_options())
            driver.implicitly_wait(10)
            driver = self.go_to_page(start_url,driver)
            driver.implicitly_wait(10)
            try:
                #make sure to wait for the product cards to load before trying to find them
                links = driver.execute_script("return Array.from(document.querySelectorAll('.ProductCard a')).map(a => a.href)")
                #return links 
                for link in links:
                    print("Product link found: ", link)
            except Exception as e:
                print("Error finding product links on page: ", start_url)
                print(f"Error: {e}")
        except Exception as e:
            print("Error loading page: ", start_url)
            print(f"Error occurred while finding links: {e}")
        finally:
            if driver is not None:
            #driver.implicitly_wait(10)
                driver.quit()
        return links
        
    def find_lips_and_blush_link(self):
        driver = None
        do_list = list()
        try:
            driver = webdriver.Chrome( options=self.get_stable_chrome_options())
            driver.implicitly_wait(10)
            driver = self.go_to_page(self.ulta_url,driver)
            #Find the link that have lips and blush products
            makeup_link = driver.find_element(By.CSS_SELECTOR, "a[href*='/makeup']")
            driver = self.go_to_page(makeup_link.get_attribute('href'), driver)
            driver.implicitly_wait(10)
            urls = driver.find_elements(By.CSS_SELECTOR, "a[href*='/lips/']")
            for link in urls:
                do_list.append(link.get_attribute('href'))
            face_link = driver.find_element(By.CSS_SELECTOR, "a[href*='/face']")
            driver = self.go_to_page(face_link.get_attribute('href'), driver)
            driver.implicitly_wait(10)
            blush_link = driver.find_element(By.CSS_SELECTOR, "a[href*='/blush']")
            do_list.append(blush_link.get_attribute('href'))
        except Exception as e:
            print("Error finding lips and blush links: ", e)
        finally:
            if driver is not None:
            #driver.implicitly_wait(10)
                driver.quit()
        return do_list
 
    # This function is used to set the multiprocessing start method to 'spawn' which is more stable for web scraping tasks in WSL. It should be called at the beginning of the main function before any multiprocessing tasks are started.
    def multi_test(self):
        try:
            multiprocessing.set_start_method('spawn', force=True)
        except RuntimeError:
            pass
    
    # Main function to run the crawling process and save the product info to a CSV file
    def main(self,filename="product_info_final.csv"): 
        do_list = self.find_lips_and_blush_link()
        #print("Links to crawl: ", len(do_list))
        for url in do_list:
            if "lips" in url:
                item = ["lip"]
            elif "blush" in url:
                item = ["blush"]
            else:
                continue
            temp_url = url  
            while temp_url:
                links = self.crawl_all_links(temp_url)
                #print("Number of product links found: ", len(links))
                with Pool(processes=2) as pool:
                    results = pool.starmap(self.get_product_info, zip(links, item*len(links)),chunksize=2)
                    for res in results:
                        if res: # Check if the result is not None or empty
                            for key in self.product_info.keys():
                                self.product_info[key] += res[key]
                #print("After product info dict: ", self.product_info)
                temp_url = self.find_next_page(temp_url)
                
        df = pd.DataFrame(self.product_info)
        df.to_csv(filename, index=False)


