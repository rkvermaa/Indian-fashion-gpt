import os
import pandas as pd

# Define dataset path and output file
dataset_path = "fashion_dataset"
output_csv = "files\\fashion_dataset_paths.csv"

# Initialize list to store image paths
image_data = []

# Process each folder (test, train, validation)
for split_folder in ["test", "train", "validation"]:
    split_path = os.path.join(dataset_path, split_folder)
    
    # Process each category folder (saree, dupatta, etc.)
    for category in os.listdir(split_path):
        category_path = os.path.join(split_path, category)
        
        # Process each image in the category folder
        for image_name in os.listdir(category_path):
            if image_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                image_path = os.path.join(category_path, image_name)
                image_data.append({
                    "image_name": image_name,
                    "image_path": image_path,
                    "category": category,
                    "split": split_folder
                })

# Create DataFrame and save to CSV
df = pd.DataFrame(image_data)

description = pd.read_csv('files\\output_with_descriptions.csv')
description = description[['product_id', 'image_name', 'product_description']]
description['image_name'] = description['product_id']+ str("_") + description['image_name']
description  = description[['image_name', 'product_description']]

description = description.merge(df, on='image_name', how='inner')
description = description.drop_duplicates(subset=['image_name', 'product_description'])
description['numbered_category'] = description.groupby('category').cumcount() + 1
description['numbered_category'] = description['category'] + '_' + description['numbered_category'].astype(str)

description.columns
description.to_csv(output_csv, index=False)

print(f"Created CSV file with {len(df)} images at: {output_csv}")







