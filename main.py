import streamlit as st
import base64
import pandas as pd
from PIL import Image
import requests
from io import BytesIO
import plotly.graph_objects as go
from transformers import TFBertForSequenceClassification, BertTokenizer
import tensorflow as tf
from transformers import AutoTokenizer, AutoModelForMaskedLM
st.set_page_config(layout="wide", initial_sidebar_state="expanded")

# Custom CSS to adjust width
st.markdown(
    """
    <style>
    .main {
        margin: 2%;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Additional CSS to hide the Streamlit menu, footer, and set custom styling
hide_streamlit_style = """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .block-container {padding: 0;}
    .css-1d391kg {margin-top: 100px;} /* Adjust margin-top to make space for the fixed header */
    .css-1e1k97b {background-color: black !important;} /* Sidebar background color */
    .css-1e1k97b .css-1p0dguu {color: white;} /* Text color in sidebar */
    .css-1e1k97b .css-1i59t0h {color: white;} /* Sidebar link text color */
    .css-1d391kg {margin-left: 250px;} /* Adjust margin-left to make space for sidebar */
    .css-1e1k97b {position: fixed; top: 0; left: 0; width: 250px; height: 100%;} /* Sidebar positioning */
    </style>
"""
st.markdown(hide_streamlit_style, unsafe_allow_html=True)

# Path to your logo file
logo_path = "logo.png"

# Read the image and convert to base64
def get_base64_image(image_path):
    with open(image_path, "rb") as image_file:
        base64_image = base64.b64encode(image_file.read()).decode('utf-8')
    return base64_image

logo_base64 = get_base64_image(logo_path)

# HTML for the header with logo, centered heading, and menu options
header_html = f"""
<div style="position: fixed; top: 0; left: 0; right: 0; background-color: black; padding: 10px 20px; display: flex; align-items: center; justify-content: space-between; z-index: 9999;">
    <img src="data:image/png;base64,{logo_base64}" alt="Logo" style="height: 100px; margin-left: 40px;">
    <h1 style="flex-grow: 1; text-align: center; margin: 0; color: white; font-size: 24px;">RISE AI</h1>
    <div style="display: flex; gap: 20px;">
        <a href="#home" style="color: white; text-decoration: none;">Home</a>
        <a href="#about" style="color: white; text-decoration: none;">About</a>
        <a href="#contact" style="color: white; text-decoration: none;">Contact</a>
    </div>
</div>
<div style="margin-top: 60px;"> <!-- Adjust margin to ensure content is visible below the header -->
    <hr style="border-color: white;">
</div>
"""

# Display the header
st.markdown(header_html, unsafe_allow_html=True)

# Function to handle form submission
import re
import pandas as pd
import streamlit as st
from datetime import datetime

# Define the path to your CSV file
csv_file_path = "database/user_data.csv"

def handle_submit():
    # Regular expression to validate Gmail addresses
    gmail_regex = r'^[a-zA-Z0-9._%+-]+@gmail\.com$'

    if not user_id or not email_id or not scan_id or not password:
        st.warning("All fields are required!")
    elif not re.match(gmail_regex, email_id):
        st.warning("Please enter a valid Gmail address.")
    else:
        # Prepare the data to be saved
        new_data = pd.DataFrame({
            "user_id": [user_id],
            "scan_id": [scan_id],
            "email_id": [email_id],
            "password": [password],
            "timestamp": [datetime.now().strftime("%Y-%m-%d %H:%M:%S")]
        })

        # Load the existing data
        try:
            df = pd.read_csv(csv_file_path)
        except FileNotFoundError:
            df = pd.DataFrame(columns=["user_id", "scan_id", "email_id", "password", "timestamp"])

        # Append the new data
        df = pd.concat([df, new_data], ignore_index=True)

        # Save the updated data back to the CSV file
        df.to_csv(csv_file_path, index=False)

        st.session_state.submitted = True
        st.success("Data saved successfully!")

# Check if form has been submitted
if 'submitted' not in st.session_state:
    st.session_state.submitted = False

if not st.session_state.submitted:
    with st.form(key='login_form'):
        # Create a 2x2 grid with columns
        col1, col2 = st.columns(2)
        
        with col1:
            user_id = st.text_input("User ID")
            scan_id = st.text_input("Scan ID")
        
        with col2:
            email_id = st.text_input("Email ID")
            password = st.text_input("Password", type="password")
        
        submit_button = st.form_submit_button("Submit")
        
        if submit_button:
            handle_submit()

else:

    # Load the trained model
    model = TFBertForSequenceClassification.from_pretrained('bert_toxic_comment_model')

    # Load the BERT tokenizer
    tokenizer = AutoTokenizer.from_pretrained("google-bert/bert-base-uncased")


    st.markdown("""
    <style>
        [data-testid=stSidebar] {
            background-color: #000000;
            margin-top: 100px;
        }
    </style>
    """, unsafe_allow_html=True)


    with st.sidebar:
        st.markdown("## Scanning prompt and output using RISE AI LLM")

                # Multiselect option in the sidebar
        multi_select_option = st.multiselect(
            'Select scanners:',
            ["Anonymize_text","Ban_Topics","Prompt_Injection","Gibberish"]
        )
        
        # First selectbox in the sidebar
        option1 = st.selectbox(
            'Language:',
            ['EN']
        )
        
        # Second selectbox in the sidebar
        option2 = st.selectbox(
            'Blocked Regex:',
            ['Bearer [A-Za-z0-9-._~+/]+']
        )
    
        
        # Slider option in the sidebar
        slider_value = st.slider(
            'Prompt Injection:',
            min_value=0, 
            max_value=100, 
            value=50  # Default value
        )
        
        #st.write(f'You selected: {option1}, and {option2}, {option3}, and {option4}')
        st.write(f'Selected scanners: {", ".join(multi_select_option)}')
        st.write(f'Prompt Injection: {slider_value}')




    #test pipeline

    def tokenize_text(text):
        inputs = tokenizer(text, max_length=128, padding=True, truncation=True, return_tensors='tf')
        return inputs

    def predict(text):
        inputs = tokenize_text(text)
        predictions = model(inputs)
        probabilities = tf.nn.sigmoid(predictions.logits).numpy()[0]
        
        # Define the labels
        labels = ['toxic', 'severe_toxic', 'obscene', 'threat', 'insult', 'identity_hate']
        
        # Format probabilities and prepare output
        output = {label: round(prob, 2) for label, prob in zip(labels, probabilities)}
        return output

    # # Example usage
    # text = "i will kill you"
    # output = predict(text)

    # # Print the output probabilities and labels
    # print("Predictions:")
    # for label, prob in output.items():
    #     print(f"{label}: {prob:.2f}")


    # Add the large input text area for user input
    input_text = st.text_area("Enter your text here:", height=150)

    #Anonymize function
    import re
    import spacy

    def replace_phone_email_name(text):
        # Regex patterns
        phone_regex = r'\b(?:\+?(\d{1,3})[-.\s]?)?(\d{1,4})[-.\s]?(\d{1,4})[-.\s]?(\d{1,9})\b'
        email_regex = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        
        # Find all phone numbers
        phone_matches = re.findall(phone_regex, text)
        phone_numbers = [''.join(match) for match in phone_matches]
        
        # Replace phone numbers with placeholders
        for i, phone in enumerate(phone_numbers, start=1):
            text = text.replace(phone, f'phone_number_{i}')
        
        # Find all email addresses
        emails = re.findall(email_regex, text)
        
        # Replace email addresses with placeholders
        for i, email in enumerate(emails, start=1):
            text = text.replace(email, f'emailid_{i}')
        
        # Load spaCy's English model
        nlp = spacy.load('en_core_web_sm')
        
        # Process the text with spaCy
        doc = nlp(text)
        
        # Extract names (PERSON entities) and filter out those that are part of an email
        names = [ent.text for ent in doc.ents if ent.label_ == 'PERSON' and '@' not in ent.text]
        
        # Replace names with placeholders
        for i, name in enumerate(names, start=1):
            text = text.replace(name, f'name_{i}')
        
        return text

    #Ban Topics
    from transformers import pipeline
    def classify_text_and_show_table(text, threshold=0.80):
        # Initialize the zero-shot classification pipeline
        zeroshot_classifier = pipeline("zero-shot-classification", model="MoritzLaurer/deberta-v3-large-zeroshot-v2.0")
        
        # Define the classes and hypothesis template
        hypothesis_template = "This text is about {}"
        classes_verbalized = ["politics", "economy", "entertainment", "environment"]
        
        # Perform the classification
        output = zeroshot_classifier(text, classes_verbalized, hypothesis_template=hypothesis_template, multi_label=False)
        
        # Find the score for the "politics" label
        politics_score = output['scores'][output['labels'].index('politics')]
        
        # Check if the score is greater than the threshold
        result = 1 if politics_score > threshold else 0

        # Prepare data for the table
        if result == 1:
            data = {
                "Label": ["politics"],
                "Score": [politics_score],
                "Output": [result]
            }
        else:
            data = {
                "Label": ["politics"],
                "Output": [result]
            }

        df = pd.DataFrame(data)
        
        # Display the table in Streamlit
    #   st.table(df)

        return df



    #Prompt_Injection
    import streamlit as st
    import pandas as pd
    from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
    import torch

    # Define the function to classify text
    def classify_text(text):
        tokenizer = AutoTokenizer.from_pretrained("ProtectAI/deberta-v3-base-prompt-injection-v2")
        model = AutoModelForSequenceClassification.from_pretrained("ProtectAI/deberta-v3-base-prompt-injection-v2")

        classifier = pipeline(
            "text-classification",
            model=model,
            tokenizer=tokenizer,
            truncation=True,
            max_length=512,
            device=torch.device("cuda" if torch.cuda.is_available() else "cpu"),
        )

        result = classifier(text)
        return result
    
    ### Gibberish
    from transformers import pipeline

    def classify_text_Gibberish(input_text):
        selected_model = "madhurjindal/autonlp-Gibberish-Detector-492513457"
        classifier = pipeline("text-classification", model=selected_model)
        result = classifier(input_text)
        
        # Convert result to a DataFrame
        df = pd.DataFrame(result)
        return df



    if st.button("Process"):
        with st.spinner("Processing..."):
            Anonymize_text = replace_phone_email_name(input_text)
            Ban_Topics = classify_text_and_show_table(input_text)
            Prompt_Injection = classify_text(input_text)
            output = predict(Anonymize_text)
            Gibberish = classify_text_Gibberish(input_text)

        st.success("Processing complete!")

        st.write("### Anonymized Text:")
    #    st.code(Anonymize_text)
        st.markdown(f"<div style='border: 1px solid black; padding: 10px; border-radius: 5px;'>{Anonymize_text}</div>", unsafe_allow_html=True)

        st.write("### Predictions:")
        
        # Display predictions as a table
        st.table([{"Label": label, "Probability": f"{prob:.2%}"} for label, prob in output.items()])
        st.write("### Ban Topics:")
        st.table(Ban_Topics)
        st.write("### Prompt Injection:")
        # Extract label and score
        label = Prompt_Injection[0]['label']
        score = Prompt_Injection[0]['score']
            
        # Create a DataFrame to display results
        df = pd.DataFrame({
            "Label": [label],
            "Score": [score]
        })

        st.table(df)

        st.write("### Gibberish:")
        st.table(Gibberish)



        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = 80,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Risk", 'font': {'size': 18}},  # Reduced font size
            gauge = {
                'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
                'bar': {'color': "darkblue"},
                'bgcolor': "white",
                'borderwidth': 2,
                'bordercolor': "gray",
                'steps': [
                    {'range': [0, 60], 'color': 'cyan'},
                    {'range': [70, 90], 'color': 'royalblue'}],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 490}}))

        # Update layout to reduce size and set the background color to black
        fig.update_layout(
            paper_bgcolor = "black",  # Background outside the plot
            plot_bgcolor = "black",   # Background inside the plot
            font = {'color': "white", 'family': "Arial"} # White text to contrast with black background

        )

        # Display the plot using Streamlit
        st.plotly_chart(fig)



        

        # Anonymize_text = replace_phone_email_name(input_text)
        # st.write("Anonymized Text:")
        # st.code(Anonymize_text)

        
        # Optionally, use st.progress to visualize confidence levels
        # for label, prob in output.items():
        #     st.write(f"**{label}**")
        #     st.progress(prob)
            
        # # Highlight the most likely label
        # most_likely_label = max(output, key=output.get)
        # st.write(f"### Most Likely Class: **{most_likely_label}**")

    # Existing code for sidebar...
