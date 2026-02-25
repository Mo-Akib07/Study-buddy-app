import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai
import pypdf
import docx

# Load environment variables from .env file
load_dotenv()

# --- Helper Functions ---

def configure_api():
    """Configure the Generative AI API with the key from environment variables."""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error("Google API Key not found. Please make sure it's set in your .env file.")
        st.stop()
    genai.configure(api_key=api_key)

def get_gemini_response(prompt, model_name="gemini-2.5-flash"):
    """
    Calls the Gemini Pro model and returns the response.
    Includes error handling for API calls.
    """
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        st.error(f"An error occurred while calling the API: {e}")
        return None

def read_uploaded_file(uploaded_file):
    """Extracts text from an uploaded file (PDF, DOCX, or TXT)."""
    try:
        if uploaded_file.name.endswith('.pdf'):
            pdf_reader = pypdf.PdfReader(uploaded_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return text
        elif uploaded_file.name.endswith('.docx'):
            doc = docx.Document(uploaded_file)
            text = "\n".join([para.text for para in doc.paragraphs])
            return text
        elif uploaded_file.name.endswith('.txt'):
            return uploaded_file.read().decode("utf-8")
    except Exception as e:
        st.error(f"Error reading file: {e}")
        return None
    return ""

# --- Main Application ---

def main():
    # Configure the API at the start
    configure_api()

    # --- Page Configuration ---
    st.set_page_config(
        page_title="AI Study Buddy",
        page_icon="🤖",
        layout="wide"
    )

    st.title("🎓 AI-Powered Study Buddy")
    st.write("Your personal assistant for understanding complex topics, summarizing notes, and testing your knowledge.")

    # --- Sidebar for Navigation ---
    with st.sidebar:
        st.header("Navigation")
        app_mode = st.radio("Choose a tool:", ["Concept Explainer", "Notes Summarizer", "Quiz Generator"])
        st.markdown("---")
        st.info("This app uses Google's Gemini Pro model.")

    # --- App Modes ---

    # 1. Concept Explainer
    if app_mode == "Concept Explainer":
        st.header("🧠 Concept Explainer")
        st.write("Struggling with a difficult topic? Get a simple explanation.")

        topic = st.text_input("Enter the topic or question you want explained:", placeholder="e.g., 'What is quantum computing?'")
        level = st.selectbox("Select the explanation level:", ["High School", "University", "Expert"])

        if st.button("Explain Topic"):
            if topic:
                prompt = f"Explain the following topic in simple and clear terms, tailored for a {level}-level student:\n\nTopic: '{topic}'"
                with st.spinner("Generating explanation..."):
                    explanation = get_gemini_response(prompt)
                    if explanation:
                        st.subheader("Explanation:")
                        st.markdown(explanation)
            else:
                st.warning("Please enter a topic.")

    # 2. Notes Summarizer
    elif app_mode == "Notes Summarizer":
        st.header("📝 Notes & Document Summarizer")
        st.write("Get the key points from your study notes or documents.")

        input_method = st.radio("Choose input method:", ["Paste Text", "Upload File"])
        text_to_summarize = ""

        if input_method == "Paste Text":
            text_to_summarize = st.text_area("Paste your notes here:", height=250)
        else:
            uploaded_file = st.file_uploader("Upload a .txt, .pdf, or .docx file", type=['txt', 'pdf', 'docx'])
            if uploaded_file:
                text_to_summarize = read_uploaded_file(uploaded_file)
                if text_to_summarize:
                    st.success("File uploaded and read successfully!")

        summary_length = st.slider("Select summary length (percentage of original):", 10, 50, 25)

        if st.button("Summarize Notes"):
            if text_to_summarize:
                prompt = f"""
                Summarize the following text to approximately {summary_length}% of its original length.
                Focus on the key concepts, definitions, and main arguments.

                Text to summarize:
                ---
                {text_to_summarize}
                """
                with st.spinner("Generating summary..."):
                    summary = get_gemini_response(prompt)
                    if summary:
                        st.subheader("Summary:")
                        st.markdown(summary)
            else:
                st.warning("Please provide text or upload a file to summarize.")

    # 3. Quiz Generator
    elif app_mode == "Quiz Generator":
        st.header("❓ Interactive Quiz & Flashcard Generator")
        st.write("Test your knowledge based on your study materials.")

        quiz_text = st.text_area("Paste the text you want to be quizzed on:", height=250, placeholder="Paste your notes or an article here.")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            num_questions = st.number_input("Number of questions:", min_value=1, max_value=10, value=3)
        with col2:
            question_type = st.selectbox("Type of questions:", ["Multiple Choice", "Flashcards"])
        with col3:
            # This empty column helps with alignment
            pass

        if st.button("Generate Quiz"):
            if quiz_text:
                if question_type == "Multiple Choice":
                    prompt = f"""
                    Based on the text below, generate {num_questions} multiple-choice questions.
                    For each question, provide four options (A, B, C, D) and clearly indicate the correct answer.
                    Format each question strictly as follows:
                    Q: [Question]
                    A) [Option1]
                    B) [Option2]
                    C) [Option3]
                    D) [Option4]
                    Correct: [Correct Option Letter]

                    ---
                    Text:
                    {quiz_text}
                    """
                else: # Flashcards
                    prompt = f"""
                    Based on the text below, generate {num_questions} flashcards.
                    Each flashcard should have a 'Term' and a 'Definition'.
                    Format each flashcard strictly as follows:
                    Term: [Term]
                    Definition: [Definition]
                    
                    ---
                    Text:
                    {quiz_text}
                    """
                
                with st.spinner("Generating quiz..."):
                    quiz_content = get_gemini_response(prompt)
                    if quiz_content:
                        st.subheader("Your Quiz is Ready!")
                        st.markdown(quiz_content)
                        st.info("You can now copy the quiz or use it to test yourself.")
            else:
                st.warning("Please paste some text to generate a quiz from.")

if __name__ == "__main__":
    main()
