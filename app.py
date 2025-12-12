from image_caption_generator import generate_fashion_description
from image_retreival import get_retriever, search_and_display
import streamlit as st
import time
import io
import os
import glob
from datetime import datetime, timedelta

# Define the upload directory
UPLOAD_DIR = "upload_search_image"
# Initialize session states
if 'search_mode' not in st.session_state:
    st.session_state.search_mode = "text"
if 'upload_processed' not in st.session_state:
    st.session_state.upload_processed = False
if "text_messages" not in st.session_state:
    st.session_state.text_messages = [{
        "role": "assistant", 
        "content": "Describe the Indian outfit you're looking for..."
    }]
if "image_messages" not in st.session_state:
    st.session_state.image_messages = [{
        "role": "assistant", 
        "content": "Upload an image of an Indian outfit to find similar options"
    }]
if 'num_results' not in st.session_state:
    st.session_state.num_results = 5  # Default number of results

# Sidebar controls
with st.sidebar:
    st.header("Search Mode")
    if st.button("🔍 Text", use_container_width=True, 
                help="Search by text description"):
        st.session_state.search_mode = "text"
    if st.button("🖼️ Image", use_container_width=True,
                help="Search by image upload"):
        st.session_state.search_mode = "image"
    
    st.markdown("---")
    st.caption(f"Current mode: **{st.session_state.search_mode.title()} Search**")
    
    # Add slider for number of results
    st.markdown("---")
    st.subheader("Search Settings")
    num_results = st.slider(
        "Number of results to show",
        min_value=1,
        max_value=20,
        value=st.session_state.num_results,
        step=1,
        help="Adjust how many matching outfits to display"
    )
    st.session_state.num_results = num_results

# Main app
st.title("👗 Indian Fashion Finder")
st.caption("Describe the Indian outfit you're looking for and we'll show you matching options")

# Display appropriate chat history based on mode
current_messages = st.session_state.text_messages if st.session_state.search_mode == "text" else st.session_state.image_messages

for message in current_messages:
    with st.chat_message(message["role"]):
        if "image_bytes" in message:
            st.image(io.BytesIO(message["image_bytes"]), width=150)
        st.markdown(message["content"])
        
        if "results" in message:
            st.markdown("---")
            st.subheader("Search Results", divider="gray")
            for result in message["results"]:
                col1, col2 = st.columns([1, 2])
                with col1:
                    st.image(result["image_path"], width=250, use_container_width=True)
                with col2:
                    st.subheader(result["title"])
                    st.caption(f"**Design:** {result['design_details'][:100]}...")
                    st.caption(f"**Material:** {result['material_care'].replace('\xa0', ' ')[:100]}...")
                    specs_str = ", ".join([f"{k}:{v}" for k,v in result['specifications'].items()])
                    st.caption(f"**Specs:** {specs_str}")
                st.markdown("---")

# Text Search Mode
if st.session_state.search_mode == "text":
    if prompt := st.chat_input("Describe the outfit..."):
        # Add to text chat history
        st.session_state.text_messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            assistant_response = "🔍 Searching for outfits..."
            
            # Simulate typing
            for chunk in assistant_response.split():
                full_response += chunk + " "
                time.sleep(0.05)
                message_placeholder.markdown(full_response + "▌")
            message_placeholder.markdown(full_response)
            
            retriever = get_retriever(st.session_state.num_results)
            results = search_and_display(
                prompt, 
                retriever, 
                "image_database",
                  # Pass the number of results
            )
            
            if results:
                st.session_state.text_messages.append({
                    "role": "assistant",
                    "content": f"Found {len(results)} matching outfits",
                    "results": results[:st.session_state.num_results]  # Limit results
                })
            else:
                st.session_state.text_messages.append({
                    "role": "assistant",
                    "content": "No matching outfits found"
                })
        
        st.rerun()

# Image Search Mode
else:
    # Define upload directory (put this at the top of your script)
    UPLOAD_DIR = "upload_search_image"
    
    # Create the directory if it doesn't exist
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)
        print(f"Created upload directory: {UPLOAD_DIR}")
        
    uploaded_file = st.file_uploader("Upload image", 
                                   type=["jpg", "jpeg", "png"],
                                   label_visibility="collapsed",
                                   key="img_upload")
    
    if uploaded_file and not st.session_state.upload_processed:
        with st.spinner("🖼️ Analyzing image..."):
            image_bytes = uploaded_file.getvalue()
            
            # Create proper path in upload directory
            filename = uploaded_file.name
            temp_path = os.path.join(UPLOAD_DIR, filename)
            
            # Save to upload directory
            with open(temp_path, "wb") as f:
                f.write(image_bytes)
            
            try:
                description = generate_fashion_description(temp_path)
                
                if description:
                    # Add to image chat history
                    st.session_state.image_messages.append({
                        "role": "user",
                        "content": "I found this outfit:",
                        "image_bytes": image_bytes,
                        "saved_path": temp_path  # Store where we saved it
                    })
                    
                    with st.chat_message("assistant"):
                        message_placeholder = st.empty()
                        full_response = ""
                        assistant_response = "Finding similar outfits..."
                        
                        # Simulate typing
                        for chunk in assistant_response.split():
                            full_response += chunk + " "
                            time.sleep(0.05)
                            message_placeholder.markdown(full_response + "▌")
                        message_placeholder.markdown(full_response)
                        
                        retriever = get_retriever(st.session_state.num_results)
                        results = search_and_display(description, retriever, "image_database")
                        
                        if results:
                            st.session_state.image_messages.append({
                                "role": "assistant",
                                "content": f"Found {len(results)} similar outfits",
                                "results": results[:st.session_state.num_results]
                            })
                        else:
                            st.session_state.image_messages.append({
                                "role": "assistant",
                                "content": "No similar outfits found"
                            })
            
            finally:
                # Optional: Uncomment if you want to delete after processing
                # Clean up files older than 7 days
                if os.path.exists(UPLOAD_DIR):
                    now = datetime.now()
                    for filepath in glob.glob(os.path.join(UPLOAD_DIR, "*")):
                        file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
                        if now - file_time > timedelta(days=7):
                            os.remove(filepath)
                pass
            
            st.session_state.upload_processed = True
            time.sleep(0.5)
            st.rerun()
    
    if not uploaded_file:
        st.session_state.upload_processed = False