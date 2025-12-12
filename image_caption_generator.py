# image_caption_generator.py
from PIL import Image
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
import streamlit as st

@st.cache_resource
def load_blip_model():
    """Load and cache the BLIP model and processor"""
    processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
    model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
    return processor, model

# Initialize the model when module is imported
processor, model = load_blip_model()

def generate_fashion_description(image_path):
    """Generate fashion description from image
    
    Args:
        image_path: Path to the image file
        
    Returns:
        str: Generated description or None if error occurs
    """
    try:
        # Open and convert image
        raw_image = Image.open(image_path).convert('RGB')
        
        # Process image with fashion-specific prompt
        prompt = "describe the cloth"
        inputs = processor(
            raw_image, 
            prompt, 
            return_tensors="pt"
        )
        
        # Generate description
        with torch.no_grad():
            outputs = model.generate(**inputs, max_new_tokens=150)
        
        # Decode and clean output
        description = processor.decode(outputs[0], skip_special_tokens=True)
        
        # Remove prompt if it appears in output
        prompt = "describe the Indian fashion outfit"
        if prompt.lower() in description.lower():
            description = description[len(prompt):].strip()
            
        return description
    
    except Exception as e:
        st.error(f"Error generating description: {e}")
        return None



















############# This is working piece of code ###################
# from image_retreival import get_retriever
# from image_retreival import search_and_display
# import requests
# from PIL import Image  
# from IPython.display import Image, display  
# from transformers import BlipProcessor, BlipForConditionalGeneration
# import torch

# # url = 'https://media.newyorker.com/cartoons/63dc6847be24a6a76d90eb99/master/w_1160,c_limit/230213_a26611_838.jpg'
# # image = Image.open(requests.get(url, stream=True).raw).convert('RGB')  
# # display(image.resize((596, 437)))   

# path_to_model = "Salesforce/blip-image-captioning-base"

# # path_to_model = "patrickjohncyh/fashion-clip"
# # Initialize the model and processor
# processor = BlipProcessor.from_pretrained(path_to_model)
# model = BlipForConditionalGeneration.from_pretrained(path_to_model)

# def generate_fashion_description(image_path, fashion_style="indian"):
#     """
#     Generate Indian fashion description for an image
#     Args:
#         image_path: Path to your image file
#         fashion_style: Type of fashion description (default: "indian")
#     Returns:
#         str: Generated fashion description
#     """
#     try:
#         # Load your image
#         raw_image = Image.open(image_path).convert('RGB')
        
#         prompt = "describe the cloth"
#         # Process the image with our fashion prompt
#         inputs = processor(raw_image, prompt, return_tensors="pt")
        
#         # Generate description
#         with torch.no_grad():
#             outputs = model.generate(**inputs, max_new_tokens=100)
        
#         # Decode and clean the output
#         description = processor.decode(outputs[0], skip_special_tokens=True)
        
#         # Remove the prompt from the output if it's included
#         if prompt.lower() in description.lower():
#             description = description[len(prompt):].strip()
        
#         return description
    
#     except Exception as e:
#         print(f"Error generating description: {e}")
#         return None
    
# # Example usage
# image_path = "image_database/kurta_set_60.jpg"  # Replace with your image path
# description = generate_fashion_description(image_path)

# if description:
#     print("Fashion Description:")
#     print(description)
# else:
#     print("Failed to generate description")

###################### Working peice of code ###########################
# img_url = 'https://storage.googleapis.com/sfr-vision-language-research/BLIP/demo.jpg' 
# raw_image = Image.open(requests.get(img_url, stream=True).raw).convert('RGB')

# # conditional image captioning
# text = "a photography of"
# inputs = processor(raw_image, text, return_tensors="pt")

# out = model.generate(**inputs)
# print(processor.decode(out[0], skip_special_tokens=True))
# # >>> a photography of a woman and her dog

# # unconditional image captioning
# inputs = processor(raw_image, return_tensors="pt")

# out = model.generate(**inputs)
# print(processor.decode(out[0], skip_special_tokens=True))