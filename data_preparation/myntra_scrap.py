from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup as bs
import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pathlib import Path
import sys
import os
import csv
import requests
def add_root_to_path():
    path = Path(__file__)
    while not (path / 'requirements.txt').exists():
        path = path.parent
        if path == path.parent:  # Reached root
            raise Exception("Could not find project root")
    sys.path.append(str(path))

add_root_to_path()


# Dynamically determine the project folder
script_folder = Path(__file__).resolve().parent  # Gets the directory where the script is located

# Navigate up the directory tree to the "Project" folder
project_folder = script_folder.parent.parent  # Adjust the number of `.parent` based on your folder structure

def get_product_image_url_list(images):
    image_urls = []
    for div in images:
        style = div.get("style")
        if style:
            url = style.split('url("')[1].split('")')[0]
            image_urls.append(url)
    return image_urls

def get_product_title(soup):
    title_h = soup.findAll("h1", {"class": "pdp-name"})
    title = title_h[0].text.strip() if title_h else "N/A"
    return title

def save_and_get_image(image_url, image_type, product_category):
    all_filename = []
    list_len = len(image_url)
    if list_len >= 4:
        list_len = 4
    else:
        list_len = list_len
    for i in range(list_len):
        print(i)
        image_url = image_urls[i]
        # Split the URL by '/' and get the last part
        filename = image_url.split('/')[-1]
        all_filename.append(filename)
        # Split the filename by '_' and get the second part
        # Wait for the page to load
        time.sleep(5)
        response = requests.get(image_url)
        if response.status_code == 200:
            
            print(f"getting detail of product_id {product_id}")
            image_name = f"{product_id}_{filename}"
            # Ensure the directory exists
            # Define the train_image directory relative to the project folder
            image_dir = os.path.join(project_folder, "fashion_dataset", image_type, product_category)

            # Ensure the directory exists
            os.makedirs(image_dir, exist_ok=True) 
            with open(f"{image_dir}//{image_name}", "wb") as img_file:
                img_file.write(response.content)
            print(f"Image {image_name} downloaded successfully!")
        else:
            print(f"Failed to download image for product {product_count + 1}.")
            continue
    return all_filename
        
def get_design_detail(design_details):
    # Remove the <b> tag if it exists
    if design_details:
        for b_tag in design_details.find_all("b"):
            b_tag.extract()  # Remove the <b> tag

        # Extract the remaining text
        design_detail = design_details.get_text(separator=" ").strip()
    return design_detail

def get_size_fit(size_fit):
    # Extract Size & Fit
    if size_fit:
        size_fit_content = size_fit.find_next("p", {"class": "pdp-sizeFitDescContent"})
        if size_fit_content:
            size_and_fit = size_fit_content.get_text(separator=" ").strip()
    return size_and_fit

def get_material_care(material_care):
    if material_care:
        material_care_content = material_care.find_next("p", {"class": "pdp-sizeFitDescContent"})
        if material_care_content:
            material_care = material_care_content.get_text(separator=" ").strip()
        
    return material_care

def get_specifications(specifications):
    # Extract Specifications
    specification_details = {}
    if specifications:
        table = specifications.find_next("div", {"class": "index-tableContainer"})
        if table:
            for row in table.find_all("div", {"class": "index-row"}):
                key = row.find("div", {"class": "index-rowKey"}).get_text(strip=True)
                value = row.find("div", {"class": "index-rowValue"}).get_text(strip=True)
                specification_details[key] = value
    return specification_details


product_deatil_dir = os.path.join(project_folder, "fashion_dataset")

# Ensure the directory exists
os.makedirs(product_deatil_dir, exist_ok=True) 

# Initialize the Chrome WebDriver
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
# Open the CSV file to save product details
with open(f"{product_deatil_dir}//fashion_data_detail.csv", mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["product_id", "image_name", "product_detail"])

    # Initialize counters
    product_count = 1
    page_number = 1
    
    while product_count < 281:
        driver.get(f"https://www.myntra.com/women-ethnic-wear?f=Categories%3ASarees&p={page_number}")

        # Wait for the page to load
        time.sleep(5)

        # Extract the page's text
        myntra_text = driver.page_source
        
        # Parse the page source with BeautifulSoup
        myntra_html = bs(myntra_text, "html.parser")
        
        # Find all product lists
        pclass = myntra_html.findAll("ul", {"class": "results-base"})
        # Loop through each product and extract details
        for i in pclass:
            # Extract product link
            href = i.find_all('a', href=True)
            if not href:
                continue
            for j in href:
                t = j['href']
                
                productLink = "https://www.myntra.com/" + t
                print(productLink)
                # Split the URL by '/' and extract the second-to-last element
                product_id = productLink.split('/')[-2]
                
                # Navigate to the product page
                driver.get(productLink)
                # Wait for the product page to load
                time.sleep(5)

                # Get the product page source and parse it with BeautifulSoup
                soup = bs(driver.page_source, "html.parser")


                # Extract the product images
                images = soup.findAll("div", {"class": "image-grid-image"})
                image_urls = get_product_image_url_list(images)
                # Download the images
                            # Download the first image (if available)
                if product_count<201:
                    filenames =  save_and_get_image(image_urls, "train_image", "saree")
                elif product_count>200 & product_count<241:
                    filenames = save_and_get_image(image_urls, "validation_image", "saree")
                else:
                    filenames = save_and_get_image(image_urls, "test_image", "saree")
                    
                                # Extract Design Details
                design_details = soup.find("p", {"class": "pdp-product-description-content"})
                size_fit = soup.find("h4", text="Size & Fit")
                material_care = soup.find("h4", text="Material & Care")
                specifications = soup.find("h4", text="Specifications")



                # Extract product details
                product_details = {
                    "Title": get_product_title(soup),
                    "Design Details": get_design_detail(design_details),
                    "Size & Fit": get_size_fit(size_fit),
                    "Material & Care": get_material_care(material_care),
                    "Specifications": get_specifications(specifications)
                }

                print(f"Product {product_count} details extracted successfully!")
                for filename in filenames:
                    writer.writerow([product_id, filename, product_details]) 
                # Increment product count
                product_count += 1

                # Stop if 100 products are scraped
                if product_count >= 280:
                    break
        # Move to the next page if 100 products are not scraped yet
        page_number += 1

# Close the browser
driver.quit()


