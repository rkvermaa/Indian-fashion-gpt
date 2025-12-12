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
project_folder = script_folder.parent.parent  # Adjust the number of `.parent` based on your folder structure

# Progress file to save the state
progress_file = os.path.join(project_folder, "progress.txt")

# File to save processed product IDs
processed_products_file = os.path.join(project_folder, "processed_products.txt")

def load_processed_products():
    if os.path.exists(processed_products_file):
        with open(processed_products_file, "r") as f:
            return set(line.strip() for line in f)
    return set()

def save_processed_product(product_id):
    with open(processed_products_file, "a") as f:
        f.write(f"{product_id}\n")

def save_progress(product_count, page_number, product_id):
    with open(progress_file, "w") as f:
        f.write(f"{product_count},{page_number},{product_id}")

# Function to load progress
def load_progress():
    if os.path.exists(progress_file):
        with open(progress_file, "r") as f:
            progress = f.read().strip().split(",")
            return int(progress[0]), int(progress[1]), progress[2]
    return 1, 1, None  # Default values if no progress file exists

# Function to get product image URLs
def get_product_image_url_list(images):
    image_urls = []
    for div in images:
        style = div.get("style")
        if style:
            url = style.split('url("')[1].split('")')[0]
            image_urls.append(url)
    return image_urls

# Function to get product title
def get_product_title(soup):
    title_h = soup.findAll("h1", {"class": "pdp-name"})
    title = title_h[0].text.strip() if title_h else "N/A"
    return title

# Function to save and get images
def save_and_get_image(image_urls, image_type, product_category, product_id):
    all_filename = []
    list_len = min(len(image_urls), 4)  # Download up to 4 images
    for i in range(list_len):
        image_url = image_urls[i]
        filename = image_url.split('/')[-1]
        all_filename.append(filename)
        time.sleep(5)  # Wait for the page to load
        response = requests.get(image_url)
        if response.status_code == 200:
            image_name = f"{product_id}_{filename}"
            image_dir = os.path.join(project_folder, "fashion_dataset", image_type, product_category)
            os.makedirs(image_dir, exist_ok=True)
            with open(os.path.join(image_dir, image_name), "wb") as img_file:
                img_file.write(response.content)
            print(f"Image {image_name} downloaded successfully!")
        else:
            print(f"Failed to download image for product {product_id}.")
    return all_filename

# Function to get design details
def get_design_detail(design_details):
    if design_details:
        for b_tag in design_details.find_all("b"):
            b_tag.extract()  # Remove the <b> tag
        return design_details.get_text(separator=" ").strip()
    return ""

# Function to get size and fit
def get_size_fit(size_fit):
    if size_fit:
        size_fit_content = size_fit.find_next("p", {"class": "pdp-sizeFitDescContent"})
        if size_fit_content:
            return size_fit_content.get_text(separator=" ").strip()
    return ""

# Function to get material and care
def get_material_care(material_care):
    if material_care:
        material_care_content = material_care.find_next("p", {"class": "pdp-sizeFitDescContent"})
        if material_care_content:
            return material_care_content.get_text(separator=" ").strip()
    return ""

# Function to get specifications
def get_specifications(specifications):
    specification_details = {}
    if specifications:
        table = specifications.find_next("div", {"class": "index-tableContainer"})
        if table:
            for row in table.find_all("div", {"class": "index-row"}):
                key = row.find("div", {"class": "index-rowKey"}).get_text(strip=True)
                value = row.find("div", {"class": "index-rowValue"}).get_text(strip=True)
                specification_details[key] = value
    return specification_details

# Main script
try:
    # Load progress
    product_count, page_number, last_product_id = load_progress()

    # Load processed product IDs
    processed_products = load_processed_products()
    # Initialize the Chrome WebDriver
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

    # Open the CSV file to save product details
    product_detail_dir = os.path.join(project_folder, "fashion_dataset")
    os.makedirs(product_detail_dir, exist_ok=True)
    with open(os.path.join(product_detail_dir, "fashion_data_detail.csv"), mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if product_count == 1:  # Write header only if starting from scratch
            writer.writerow(["product_id", "image_name", "product_detail"])

        # Scrape products
        while product_count < 281:
            driver.get(f"https://www.myntra.com/women-ethnic-wear?f=Categories%3ALehenga%20Choli&p={page_number}")
            time.sleep(5)  # Wait for the page to load
            myntra_text = driver.page_source
            myntra_html = bs(myntra_text, "html.parser")
            pclass = myntra_html.findAll("ul", {"class": "results-base"})

            for i in pclass:
                href = i.find_all('a', href=True)
                if not href:
                    continue
                for j in href:
                    t = j['href']
                    productLink = "https://www.myntra.com/" + t
                    product_id = productLink.split('/')[-2]

                    # Skip if this product was already processed
                    if product_id in processed_products:
                        continue
                    # Skip if this product was already processed
                    if last_product_id and product_id == last_product_id:
                        last_product_id = None  # Reset to continue from the next product
                        continue

                    driver.get(productLink)
                    time.sleep(5)  # Wait for the product page to load
                    soup = bs(driver.page_source, "html.parser")

                    # Extract product details
                    images = soup.findAll("div", {"class": "image-grid-image"})
                    image_urls = get_product_image_url_list(images)
                    if product_count < 201:
                        filenames = save_and_get_image(image_urls, "train_image", "lahnga_choli", product_id)
                    elif 200 < product_count < 241:
                        filenames = save_and_get_image(image_urls, "validation_image", "lahnga_choli", product_id)
                    else:
                        filenames = save_and_get_image(image_urls, "test_image", "lahnga_choli", product_id)

                    design_details = soup.find("p", {"class": "pdp-product-description-content"})
                    size_fit = soup.find("h4", text="Size & Fit")
                    material_care = soup.find("h4", text="Material & Care")
                    specifications = soup.find("h4", text="Specifications")

                    product_details = {
                        "Title": get_product_title(soup),
                        "Design Details": get_design_detail(design_details),
                        "Size & Fit": get_size_fit(size_fit),
                        "Material & Care": get_material_care(material_care),
                        "Specifications": get_specifications(specifications)
                    }

                    # Save product details to CSV
                    for filename in filenames:
                        writer.writerow([product_id, filename, product_details])

                    # Save progress
                    save_progress(product_count, page_number, product_id)
                    save_processed_product(product_id)  # Save the product ID
                    print(f"Product {product_count} details extracted successfully!")

                    # Increment product count
                    product_count += 1

                    # Stop if 280 products are scraped
                    if product_count >= 280:
                        break

                if product_count >= 280:
                    break

            # Move to the next page if 280 products are not scraped yet
            page_number += 1

except Exception as e:
    print(f"Error occurred: {e}")
finally:
    # Close the browser
    driver.quit()