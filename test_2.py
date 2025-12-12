import openai
import requests
from PIL import Image
import cv2
import numpy as np
import io
from dotenv import load_dotenv
import os

# Set your OpenAI API key
load_dotenv()
openai_api_key=os.getenv("OPENAI_API_KEY")

# 1. Generate an image using DALL·E 3
def generate_image_with_dalle(prompt):
    response = openai.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size="1024x1024",
        quality="standard",
        n=1,
    )
    image_url = response.data[0].url
    return image_url

# 2. Download the image and convert to a sketch (conditioning image)
def url_to_sketch(image_url):
    # Download the image
    response = requests.get(image_url)
    img = Image.open(io.BytesIO(response.content))
    
    # Convert to grayscale and detect edges (simplified sketch)
    img_np = np.array(img)
    gray = cv2.cvtColor(img_np, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 100, 200)  # Adjust thresholds as needed
    
    # Invert edges (black lines on white background)
    edges_inv = 255 - edges
    sketch = Image.fromarray(edges_inv)
    
    return sketch

# Example usage
if __name__ == "__main__":
    prompt = """generate output based on conditon
    condotion: pale golden rod circle with old lace background
    input image lokks like: black backgeounf with white outline circle position below right corner"""
    
    # Generate image with DALL·E
    image_url = generate_image_with_dalle(prompt)
    print("Generated Image URL:", image_url)
    
    # Convert to a sketch (conditioning image for ControlNet)
    conditioning_image = url_to_sketch(image_url)
    conditioning_image.save("00.png")
    print("Conditioning sketch saved as 'conditioning_sketch.png'")
    
    
    
    
import openai
from langchain.llms import OpenAI
from langchain.prompts import PromptTemplate
import cv2
import numpy as np
from PIL import Image
from io import BytesIO
import requests

# Initialize OpenAI and LangChain
# Set your OpenAI API key
load_dotenv()
openai_api_key=os.getenv("OPENAI_API_KEY")
llm = OpenAI(temperature=0.7, openai_api_key=openai.api_key)

# 1. Generate a refined prompt using LangChain
def generate_enhanced_prompt(user_prompt):
    template = """Transform this into a detailed image generation prompt: {user_prompt}"""
    prompt = PromptTemplate(template=template, input_variables=["user_prompt"])
    refined_prompt = llm(prompt.format(user_prompt=user_prompt))
    return refined_prompt.strip()

# 2. Generate an image with DALL·E
def generate_dalle_image(prompt):
    response = openai.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size="1024x1024",
        quality="standard",
        n=1,
    )
    return response.data[0].url

# 3. Convert image to conditioning (sketch)
def image_to_sketch(image_url):
    response = requests.get(image_url)
    img = Image.open(BytesIO(response.content))
    
    # Convert to sketch using edge detection
    img_np = np.array(img)
    gray = cv2.cvtColor(img_np, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 100, 200)
    sketch = Image.fromarray(255 - edges)  # Invert colors
    
    return sketch

# 4. Run ControlNet with the conditioning image
def run_controlnet(prompt, conditioning_image):
    controlnet = ControlNetModel.from_pretrained(
        "lllyasviel/control_v11p_sd15_scribble",
        torch_dtype=torch.float16
    )
    
    pipe = StableDiffusionControlNetPipeline.from_pretrained(
        "runwayml/stable-diffusion-v1-5",
        controlnet=controlnet,
        torch_dtype=torch.float16
    ).to("cuda")
    
    result = pipe(
        prompt=prompt,
        image=conditioning_image,
        num_inference_steps=20
    ).images[0]
    
    return result

# Main workflow
user_prompt = "a cyberpunk cityscape at night"
enhanced_prompt = generate_enhanced_prompt(user_prompt)
print(f"Enhanced Prompt: {enhanced_prompt}")

dalle_image_url = generate_dalle_image(enhanced_prompt)
conditioning_img = image_to_sketch(dalle_image_url)
conditioning_img.save("conditioning.png")

final_image = run_controlnet(enhanced_prompt, conditioning_img)
final_image.save("final_output.png")