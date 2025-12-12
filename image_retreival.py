import os
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
import pandas as pd
from IPython.display import Image, display
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
import json
import ast


load_dotenv()
chroma_auth_credentials = os.getenv("CHROMA_SERVER_AUTHN_CREDENTIALS")
chroma_db_host = os.getenv("CHROMA_DB_HOST")
chroma_db_port = os.getenv("CHROMA_DB_PORT")
openai_api_key=os.getenv("OPENAI_API_KEY")

def get_product_detail(numbered_category):
    df1 = pd.read_csv('./files/fashion_data_detail.csv')
    df1['image_name'] = df1['product_id']+'_'+df1['image_name']

    df2 = pd.read_csv('./files/fashion_dataset_paths.csv')

    df = df1[['image_name', 'product_detail']].merge(df2[['image_name','numbered_category']], 
                                                    on='image_name',
                                                    how = 'left').drop_duplicates()
    # Get the row
    row = df[df['numbered_category'] == numbered_category].iloc[0]
    # Convert string to dict
    product_detail = ast.literal_eval(row['product_detail'])
    
    return product_detail

# Initialize the system
image_folder = "image_database"
descriptions_file = "./description.csv"  # Your CSV file with descriptions


# Load and process your descriptions
def load_and_store_descriptions(vector_store, descriptions_file, image_folder):
    # Read the CSV file
    df = pd.read_csv(descriptions_file)
    
    # Prepare documents with metadata
    documents = []
    metadatas = []
    ids = []
    
    for _, row in df.iterrows():
        # Create document with ID and image path
        doc_id = row['numbered_category']
        image_path = os.path.join(image_folder, f"{doc_id}.jpg")
        
        documents.append(row['product_description'])
        metadatas.append({
            "id": doc_id,
            "image_path": image_path,
            "description": row['product_description']
        })
        ids.append(doc_id)
    
    # Add to vector store
    vector_store.add_texts(
        texts=documents,
        metadatas=metadatas,
        ids=ids
    )
    return vector_store


def get_chroma_client(host=None, port=None, credentials=None):
    """
    Creates and returns a ChromaDB HTTP client with the specified host, port, and credentials.

    Args:
        host (str): The host address of the ChromaDB server.
        port (int): The port number of the ChromaDB server.
        credentials (dict): Authentication credentials for the ChromaDB client.

    Returns:
        chromadb.HttpClient: An instance of the ChromaDB HTTP client.
    """
    chroma_client = chromadb.HttpClient(
        host=host,
        port=port,
        settings=Settings(
            chroma_client_auth_provider="chromadb.auth.token_authn.TokenAuthClientProvider",
            chroma_client_auth_credentials=credentials
        )
    )
    
    return chroma_client

# embedding_model = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
def get_retriever(num):

    chroma_client = get_chroma_client(
        host=chroma_db_host,
        port=chroma_db_port,
        credentials=chroma_auth_credentials
    )

    # Define collection name and metadata
    collection_name = "indian_ethenic_wear_description_embedding"
    collection_metadata = {
        "hnsw:space": "l2",  # Use L2 distance metric
        "dimensions": 1536   # Dimensionality of the embeddings
    }
    # # Load or create collection
    # collection = chroma_client.get_or_create_collection(name=collection_name)

    # Initialize OpenAI embeddings
    embeddings = OpenAIEmbeddings(model="text-embedding-3-large",
                                openai_api_key=openai_api_key)

    # Create or retrieve the vector store collection
    vector_store = Chroma(
        client=chroma_client,
        embedding_function=embeddings,
        collection_name=collection_name,
        collection_metadata=collection_metadata
    )



    # # Initialize the vector store with data
    # if vector_store._collection.count() == 0:
    #     print("Loading descriptions into vector store...")
    #     vector_store = load_and_store_descriptions(vector_store, descriptions_file, image_folder)
    #     print(f"Loaded {vector_store._collection.count()} items")
    # else:
    #     print(f"Vector store already contains {vector_store._collection.count()} items")
        
    
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": num}  # Return top 5 matches
    )
    
    return retriever
 
# Function to search and display results
def search_and_display(query, retriever, image_folder=None):
    # Get relevant documents from retriever
    results = retriever.get_relevant_documents(query)
    
    # Load and prepare the product details data
    df1 = pd.read_csv('./files/fashion_data_detail.csv')
    df1['image_name'] = df1['product_id'] + '_' + df1['image_name']
    df2 = pd.read_csv('./files/fashion_dataset_paths.csv')
    df = df1[['image_name', 'product_detail']].merge(
        df2[['image_name', 'numbered_category']], 
        on='image_name',
        how='left'
    ).drop_duplicates()

    # Prepare the final results list
    product_results = []
    
    for doc in results:
        try:
            # Get matching row from dataframe
            row = df[df['numbered_category'] == doc.metadata['id']].iloc[0]
            product_detail = ast.literal_eval(row['product_detail'])
            
            # Extract the specific fields you want
            result_dict = {
                'product_id': doc.metadata['id'],
                'image_path': doc.metadata['image_path'],
                'title': product_detail.get('Title', ''),
                'design_details': product_detail.get('Design Details', ''),
                'size_fit': product_detail.get('Size & Fit', ''),
                'material_care': product_detail.get('Material & Care', ''),
                'specifications': product_detail.get('Specifications', {})
            }
            
            product_results.append(result_dict)
            
        except Exception as e:
            print(f"Error processing product {doc.metadata.get('id', 'unknown')}: {str(e)}")
            continue
    
    return product_results
        
    # # Convert string to dict

    # # Display image if available
    # image_path = doc.metadata['image_path']
    # # if os.path.exists(image_path):
    # #     from IPython.display import Image, display
    # #     display(Image(filename=image_path, width=300))
    # # else:
    # #     print(f"Image not found at: {image_path}")   
    
    # return id, image_path














    



