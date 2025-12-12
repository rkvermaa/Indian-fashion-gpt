import torch
from transformers import AutoImageProcessor, AutoModel
from PIL import Image
import faiss
import numpy as np
import os
import time

# --- SETUP ---
device = torch.device('cuda' if torch.cuda.is_available() else "cpu")
processor = AutoImageProcessor.from_pretrained('facebook/dinov2-small')
model = AutoModel.from_pretrained('facebook/dinov2-small').to(device)

# --- INDEX CREATION ---
def create_faiss_index(image_folder, index_path="vector_image.index"):
    # Get all image paths
    images = []
    for root, _, files in os.walk(image_folder):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                images.append(os.path.join(root, file))
    
    # Initialize FAISS index
    index = faiss.IndexFlatL2(384)  # DINOv2-small has 384-dim embeddings
    
    print(f"Found {len(images)} images. Creating index...")
    t0 = time.time()
    
    for img_path in images:
        try:
            img = Image.open(img_path).convert('RGB')
            with torch.no_grad():
                inputs = processor(images=img, return_tensors="pt").to(device)
                outputs = model(**inputs)
            
            # Get mean-pooled features and prepare for FAISS
            features = outputs.last_hidden_state.mean(dim=1)  # Shape: [1, 384]
            vector = features.detach().cpu().numpy()
            vector = np.float32(vector).reshape(1, -1)  # Ensure shape [1, 384]
            faiss.normalize_L2(vector)  # Normalize for cosine similarity
            
            index.add(vector)
            
        except Exception as e:
            print(f"Skipping {img_path} due to error: {str(e)}")
    
    # Save index
    faiss.write_index(index, index_path)
    print(f"Index created in {time.time()-t0:.2f}s with {index.ntotal} vectors")
    return index

# --- SEARCH FUNCTION ---
def search_similar_images(query_image_path, index_path="vector_image.index", top_k=3):
    # Load index
    index = faiss.read_index(index_path)
    
    # Process query image
    query_img = Image.open(query_image_path).convert('RGB')
    with torch.no_grad():
        inputs = processor(images=query_img, return_tensors="pt").to(device)
        outputs = model(**inputs)
    
    # Prepare query vector
    query_embedding = outputs.last_hidden_state.mean(dim=1)
    query_vector = query_embedding.detach().cpu().numpy()
    query_vector = np.float32(query_vector).reshape(1, -1)
    faiss.normalize_L2(query_vector)
    
    # Search
    distances, indices = index.search(query_vector, top_k)
    
    return distances[0], indices[0]


create_faiss_index("./image_database")

distances, indices = search_similar_images("image_search_test_1.jpg")
# --- MAIN EXECUTION ---
if __name__ == "__main__":
    # Step 1: Create index (only need to do this once)
    # create_faiss_index("./image_database")
    
    # Step 2: Search for similar images
    query_path = "image_search_test_1.jpg"
    distances, indices = search_similar_images(query_path)
    
    print("\nSearch Results:")
    print(f"Query image: {query_path}")
    for i, (dist, idx) in enumerate(zip(distances, indices)):
        print(f"{i+1}. Image index: {idx}, Distance: {dist:.4f}")





















































import torch
from transformers import AutoImageProcessor, AutoModel
from PIL import Image
import faiss
import numpy as np
import os

#load the model and processor
device = torch.device('cuda' if torch.cuda.is_available() else "cpu")
processor = AutoImageProcessor.from_pretrained('facebook/dinov2-small')
model = AutoModel.from_pretrained('facebook/dinov2-small').to(device)

#Populate the images variable with all the images in the dataset folder
images = []
for root, dirs, files in os.walk('./image_database'):
    for file in files:
        if file.endswith('jpg'):
            images.append(root  + '/'+ file)

#Define a function that normalizes embeddings and add them to the index
def add_vector_to_index(embedding, index):
    #convert embedding to numpy
    vector = embedding.detach().cpu().numpy()
    #Convert to float32 numpy
    vector = np.float32(vector)
    #Normalize vector: important to avoid wrong results when searching
    faiss.normalize_L2(vector)
    #Add to index
    index.add(vector)

#Create Faiss index using FlatL2 type with 384 dimensions as this
#is the number of dimensions of the features
index = faiss.IndexFlatL2(384)

import time
t0 = time.time()
for image_path in images:
    img = Image.open(image_path).convert('RGB')
    with torch.no_grad():
        inputs = processor(images=img, return_tensors="pt").to(device)
        outputs = model(**inputs)
    features = outputs.last_hidden_state
    add_vector_to_index( features.mean(dim=1), index)

print('Extraction done in :', time.time()-t0)

#Store the index locally
faiss.write_index(index,"vector_image.index")



# Finiding similarity

import faiss
import numpy as np
import torch
from transformers import AutoImageProcessor, AutoModel
from PIL import Image

#input image
image = Image.open('image_search_test_1.jpg')

#Load the model and processor
device = torch.device('cuda' if torch.cuda.is_available() else "cpu")
processor = AutoImageProcessor.from_pretrained('facebook/dinov2-small')
model = AutoModel.from_pretrained('facebook/dinov2-small').to(device)

#Extract the features
with torch.no_grad():
    inputs = processor(images=image, return_tensors="pt").to(device)
    outputs = model(**inputs)

#Normalize the features before search
embeddings = outputs.last_hidden_state
embeddings = embeddings.mean(dim=1)
vector = embeddings.detach().cpu().numpy()
vector = np.float32(vector)
vector = vector.reshape(1, -1)
faiss.normalize_L2(vector)

#Read the index file and perform search of top-3 images
index = faiss.read_index("vector_image.index")
d,i = index.search(vector,3)
print('distances:', d, 'indexes:', i)

print("Vector shape:", vector.shape)  # Should be (1, d) where d = index.d
print("Index dimension:", index.d)
