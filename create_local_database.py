import os
import shutil
from collections import defaultdict
import pandas as pd
# Paths
source_csv = "files\\fashion_dataset_paths.csv"  # Your CSV with image paths
target_folder = "image_database"

# Create target folder
os.makedirs(target_folder, exist_ok=True)

# Counters for each category in train/test/val
counters = defaultdict(lambda: defaultdict(int))

# Read CSV and process images
for _, row in pd.read_csv(source_csv).iterrows():
    print(row)
    try:
        new_name = row['numbered_category']+'.jpg'
        image_pathe = row['image_path']
        
        
        # Copy with new name
        shutil.copy2(
            image_pathe, 
            os.path.join(target_folder, new_name)
        )
        
    except Exception as e:
        print(f"Failed {row['image_path']}: {e}")

print(f"Copied images to {target_folder} with new names")

df  =pd.read_csv(source_csv)
df = df[['numbered_category', 'product_description']]
df.to_csv('description.csv', index=False)
# ################# image_description #######################

# categories = pd.read_csv('files\\fashion_dataset_paths.csv')

# categories = categories[['image_name', 'category']]

# description = pd.read_csv('files\\output_with_descriptions.csv')
# description = description[['product_id', 'image_name', 'product_description']]
# description['image_name'] = description['product_id']+ str("_") + description['image_name']

# image_with_description = pd.merge(categories, description, on='image_name', how='left')
# image_with_description = image_with_description[['category','product_description']].drop_duplicates()

