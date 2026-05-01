import logging
import pandas as pd
import re
import os

def setup_logger(name="SupportAgent"):
    """Sets up a console logger."""
    logger = logging.getLogger(name)
    if not logger.hasHandlers():
        logger.setLevel(logging.INFO)
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        ch.setFormatter(formatter)
        logger.addHandler(ch)
    return logger

def clean_text(text):
    """Basic text cleaning."""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s\.\,\!\?]', '', text)
    return text.strip()

def load_tickets(file_path):
    """Loads support tickets from CSV."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Tickets file not found: {file_path}")
    df = pd.read_csv(file_path)
    return df

def save_tickets(df, file_path):
    """Saves processed tickets to CSV."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    df.to_csv(file_path, index=False)
