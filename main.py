import crop_image
import csvFunctions
import Database
import otherFunction
import ultaCrawlData

if __name__ == "__main__":
    # Create an instance of the ultaCrawlData class
    ulta_crawl_data = ultaCrawlData.ultaCrawlData()
    ulta_crawl_data.multi_test()  # Set multiprocessing start method to 'spawn'
    ulta_crawl_data.main() # This will crawl the data and save it to 'product_info_final.csv'

    csv_product = csvFunctions.csvFunctions("product_info.csv") # This will create an instance of the csvFunctions class with the filename 'product_info_final.csv'

    csv_product.create_and_append_csv(ulta_crawl_data.get_dict_product_info()) # This will create the csv file and append the data to it, if the file already exists, it will append the data to it, if not, it will create a new file and append the data to it
    
    # Create an instance of the csvFunctions class
    csv_product = csvFunctions.csvFunctions("product_info.csv")
    #csv.remove_duplicates_in_csv() # This will remove duplicates in the csv file, you can choose to use this function or the one below that is specific for ulta data
    csv_product.remove_duplicates_in_csv_for_ulta_data()
    # this will call the function to filter the csv file, this function is used to filter out the products that are not suitable for the project, such as the products that are not lip or blush, or the products that are not in the 12 types of colors
    csv_product.rename_in_csv()

    # this will create an instance of the otherFunction class with the filename 'product_info_final.csv', and then call the function to take color information and add it to the csv file
    other_function = otherFunction.otherFunction(csv_product.csv_file_name())
    other_function.create_folder_and_download_image() #create folder and download image, this function is not used in the current version because we are not using the image for the project, but you can uncomment it if you want to use it in the future
    
    # this will create an instance of the crop_image class, and then call the function to crop the image to a circle, this function is not used in the current version because we are not using the image for the project, but you can uncomment it if you want to use it in the future
    crop_image = crop_image.crop_image()
    crop_image.crop_image_to_circle()


    # take color information and add to csv file 
    other_function.take_color_add_to_csv()
    #csv_product = csvFucntions.csvFucntions("product_info_final.csv") # This will create an instance of the csvFucntions class with the filename 'product_info_final.csv'
    
    
    # this will call the function to filter the csv file, this function is used to filter out the products that are not suitable for the project, such as the products that are not lip or blush, or the products that are not in the 12 types of colors
    csv_product.rename_in_csv()
    csv_product.filter_csv()
    
    # filter all product should be figure out color by hand
    csv_product.filter_handling()
    
    # Take all product that have enough information and put in a new csv file called completed.csv, this file will be used to insert data to the database
    csv_product.complete_csv()

    # this will create an instance of the Database class, and then call the function to insert data to the database, this function will read the completed.csv file and insert data to the database, you can change the file name if you want to use a different file
    database = Database.Database()
    
    # Using completed.csv file to insert data to the database, this file is the result after filtering the original csv file, it only contains the products that have enough information to be inserted to the database, such as the products that are lip or blush, and the products that are in the 12 types of colors
    database.insert_data()


    csv_color = csvFunctions.csvFucntions("completed.csv") # This will create an instance of the csvFucntions class with the filename 'color_info.csv'
    csv_color.update_similar_colors_to_database()