

```python
import streamlit as st
import pypdf
import google.generativeai as genai
import os

# Page Configuration
st.set_page_config(
    page_title="Hindware Technician Assistant",
    page_icon="🔧",
    layout="centered"
)

# Custom CSS for Hindware branding (Red/Blue professional style)
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    h1 {
        color: #003366;
        font-family: 'Helvetica Neue', sans-serif;
    }
    .stButton>button {
        background-color: #e31e24;
        color: white;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🔧 Hindware Smart Technician Portal")
st.subheader("Instant Answers from Product Manuals")

# Sidebar for Setup
with st.sidebar:
    st.header("Setup & Configuration")
    
    # API Key Input
    api_key = st.text_input("Enter your Google Gemini API Key", type="password", help="Get a free key from Google AI Studio")
    st.markdown("[Get a Free Gemini API Key 🔑](https://aistudio.google.com/)")
    
    st.divider()
    
    # PDF Upload Source
    st.write("### Load Product Manual")
    uploaded_file = st.file_uploader("Upload a new Manual (PDF)", type=["pdf"], accept_multiple_files=False)
    
    # Check for default manual
    default_manual_path = "manual.pdf"
    has_default = os.path.exists(default_manual_path)
    
    if has_default:
        st.info("💡 A default manual (manual.pdf) is pre-loaded. Uploading a new PDF will override it.")

# Extract text function
@st.cache_data
def extract_text_from_pdf(file_path_or_obj):
    try:
        pdf_reader = pypdf.PdfReader(file_path_or_obj)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Error extracting text: {str(e)}"

# Logic to load manual text
manual_text = ""
source_name = ""

if uploaded_file is not None:
    with st.spinner("Reading uploaded manual..."):
        manual_text = extract_text_from_pdf(uploaded_file)
        source_name = uploaded_file.name
elif has_default:
    with st.spinner("Reading pre-loaded manual..."):
        manual_text = extract_text_from_pdf(default_manual_path)
        source_name = "pre-loaded manual (manual.pdf)"

if not api_key:
    st.info("⚠️ Please enter your Gemini API Key in the sidebar to get started.")
elif not manual_text:
    st.info("📂 Please upload a Hindware Product Manual (PDF) or place a 'manual.pdf' in the folder to build the database.")
else:
    st.sidebar.success(f"✅ Loaded: {source_name}")
    
    # Chat Interface
    st.write("---")
    st.write(f"💬 **Technician Chatbot** (Grounded in: *{source_name}*)")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # React to user input
    if prompt := st.chat_input("How do I troubleshoot error code E1?"):
        # Display user message in chat message container
        st.chat_message("user").markdown(prompt)
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Generate response using Gemini
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            
            # Construct a safe, grounded prompt
            system_instruction = f"""
            You are an expert Hindware Technical Assistant. Your job is to help service technicians troubleshoot and install Hindware appliances using ONLY the provided manual text.
            If the answer cannot be found in the manual text, state clearly that the manual does not contain this information. Do not make up answers.
            
            Manual Context:
            {manual_text}
            """
            
            with st.spinner("Searching database..."):
                response = model.generate_content(
                    f"{system_instruction}\n\nTechnician Question: {prompt}"
                )
                
            # Display assistant response in chat message container
            with st.chat_message("assistant"):
                st.markdown(response.text)
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": response.text})
            
        except Exception as e:
            st.error(f"Error generating answer: {str(e)}")
