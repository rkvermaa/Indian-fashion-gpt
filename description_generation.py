import os
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from dotenv import load_dotenv
from langchain.prompts import PromptTemplate
import pandas as pd
from tqdm import tqdm
import time

# from langchain.callbacks import get_openai_callback  # To track tokens/cost
load_dotenv()
# Initialize ChatOpenAI (GPT-3.5 Turbo)
SYSTEM_PROMPT = '''
Generate a concise 50-word description of this fashion product using ONLY the information provided below.
Focus on:
- Fabric/material
- Design/embellishments
- Color/pattern
- Key features
- Size & fit
- Care instructions
- Occasion suitability

Product details: {text}

Description:
'''
# Simple prompt template
prompt = PromptTemplate.from_template(
    """Generate a concise 50-word description of this fashion product using ONLY the information provided below.
Focus on:
- Fabric/material
- Design/embellishments
- Color/pattern
- Key features
- Size & fit
- Care instructions
- Occasion suitability

Product details: {product_details}

Description:"""
)

# Initialize the LLM for data extraction
llm = ChatOpenAI(
    model="gpt-3.5-turbo",
    temperature=0.2,  # Balance creativity vs consistency
    max_tokens=70
)

# description_chain = description_prompt_template | llm
# description_chain.name = "FASHION DESCRIPTION Chain"

# text = "{'Title': 'Beads and Stones Satin Saree', 'Design Details': 'Gold-toned and green saree Solid saree with embellished border Has beads & stones details The saree comes with an unstitched blouse piece The blouse worn by the model might be for modelling purpose only. Check the image of the blouse piece to understand how the actual blouse piece looks like.', 'Size & Fit': 'Length: 5.5 metres plus 0.8 metre blouse piece   Width: 1.06 metres (approx.)', 'Material & Care': 'Saree Fabric : Satin Blouse Fabric :Satin Dry Clean', 'Specifications': {'Print or Pattern Type': 'Solid', 'Occasion': 'Festive', 'Ornamentation': 'Beads and Stones', 'Border': 'Embellished', 'Blouse Fabric': 'Satin', 'Blouse': 'Blouse Piece', 'Saree Fabric': 'Satin', 'Wash Care': 'Dry Clean'}"
# # Prepare input for the extraction chain
# input_preparation = {
#     "text": text,

# }

# # Invoke the extraction chain
# extraction_result = description_chain.invoke(input_preparation)

# extraction_result.content

df = pd.read_csv('fashion_data_detail.csv')

# df = df.head(3)
# Process each row
for idx, row in tqdm(df.iterrows(), total=len(df)):
    try:
        # Pass the raw product_detail string directly
        description = llm.invoke(
                    prompt.format(product_details=row['product_detail'])
                ).content        
        df.at[idx, 'product_description'] = description.strip()
        
        # Basic rate limiting
        if idx % 5 == 0:
            time.sleep(1)
            
    except Exception as e:
        print(f"Error on row {idx}: {e}")
        df.at[idx, 'product_description'] = "Error generating description"
        continue

# Save results
df.to_csv('output_with_descriptions.csv', index=False)
print("Done! Descriptions added to 'output_with_descriptions.csv'")

