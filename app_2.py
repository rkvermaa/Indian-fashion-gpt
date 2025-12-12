from image_retreival import get_retriever
from image_retreival import search_and_display
import streamlit as st
import time

# App title and instructions
st.title("Indian Fashion Finder 👗🧵")
st.caption("Describe the Indian outfit you're looking for and we'll show you matching options")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "assistant", 
        "content": "I can help you find beautiful Indian outfits! Describe what you're looking for..."
    }]

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "assistant" and "results" in message:
            for result in message["results"]:
                col1, col2 = st.columns([1, 2])
                with col1:
                    st.image(result["image_path"], width=250, use_container_width=True)
            with col2:
                st.subheader(result["title"])
                st.caption(f"**Design:** {result['design_details'][:100]}...")  # Show first 100 chars
                st.caption(f"**Material:** {result['material_care'].replace('\xa0', ' ')[:100]}...")
                
                # Convert specifications to a compact string
                specs_str = ", ".join([f"{k}:{v}" for k,v in result['specifications'].items()])
                st.caption(f"**Specs:** {specs_str}")
        st.markdown(message["content"])

# User input
if prompt := st.chat_input("Describe the outfit you want..."):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate assistant response
    with st.chat_message("assistant"):
        # Typing animation
        typing_msg = st.empty()
        typing_msg.markdown("Searching for outfits... ▌")
        time.sleep(0.5)
        
        # Get search results
        retriever = get_retriever()
        results = search_and_display(prompt, retriever, image_folder="image_database")
        
        # Update message
        typing_msg.markdown(f"Found {len(results)} outfits matching your description:")
        
        # Display results in columns
        for result in results:
            col1, col2 = st.columns([1, 2])
            with col1:
                st.image(result["image_path"], width=250, use_container_width=True)
            with col2:
                st.subheader(result["title"])
                st.caption(f"**Design:** {result['design_details'][:100]}...")  # Show first 100 chars
                st.caption(f"**Material:** {result['material_care'].replace('\xa0', ' ')[:100]}...")
                
                # Convert specifications to a compact string
                specs_str = ", ".join([f"{k}:{v}" for k,v in result['specifications'].items()])
                st.caption(f"**Specs:** {specs_str}")
        
        # Add results to history
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"Found {len(results)} outfits matching: '{prompt}'",
            "results": results,
        })