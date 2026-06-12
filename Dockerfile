# Base image
FROM python:3.10-slim-buster

# Upgrade pip
RUN pip install --upgrade pip 

# Copying all the files to source directory
COPY . /src

# Set working directory to previously added source directory
WORKDIR /src

# Giving permissions to python file
RUN chmod +x main.py

# Install required python dependencies from requirements file
RUN pip install -r requirements.txt

RUN python -m spacy download en_core_web_sm

# Verify Streamlit installation
RUN streamlit --version

# Expose port 8030
EXPOSE 8030

CMD ["streamlit", "run", "main.py", "--server.maxUploadSize", "10240"]


