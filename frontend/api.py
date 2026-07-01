import os
import requests
from dotenv import load_dotenv

load_dotenv()

def get_api_url() -> str:
    """Dynamically resolves the backend API URL, checking session state if available."""
    try:
        import streamlit as st
        if "api_url" in st.session_state and st.session_state.api_url:
            return st.session_state.api_url
    except Exception:
        pass
    return os.getenv("API_URL", "http://127.0.0.1:8000")

def get_headers(token: str = None) -> dict:
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers

def register_user(username: str, email: str, password: str) -> dict:
    """Registers a new user on the backend."""
    url = f"{get_api_url()}/api/v1/auth/register"
    payload = {
        "username": username,
        "email": email,
        "password": password
    }
    response = requests.post(url, json=payload)
    if response.status_code != 201:
        raise Exception(response.json().get("message", "Registration failed"))
    return response.json()

def login_user(username: str, password: str) -> dict:
    """Authenticates user credentials and returns JWT token."""
    url = f"{get_api_url()}/api/v1/auth/login"
    payload = {
        "username": username,
        "password": password
    }
    # Form data for OAuth2 password spec
    response = requests.post(url, data=payload)
    if response.status_code != 200:
        raise Exception(response.json().get("detail", "Login failed: Invalid username or password"))
    return response.json()

def get_current_user_profile(token: str) -> dict:
    """Retrieves current logged-in user profile details."""
    url = f"{get_api_url()}/api/v1/auth/current-user"
    response = requests.get(url, headers=get_headers(token))
    if response.status_code != 200:
        raise Exception("Failed to fetch user profile")
    return response.json()

def get_reference_concepts(token: str) -> list:
    """Fetches all reference concepts seeded in database."""
    url = f"{get_api_url()}/api/v1/concepts/"
    response = requests.get(url, headers=get_headers(token))
    if response.status_code != 200:
        raise Exception("Failed to retrieve reference concepts")
    return response.json()

def upload_audio_file(file_bytes: bytes, filename: str, token: str) -> dict:
    """Uploads audio file bytes to the backend."""
    url = f"{get_api_url()}/api/v1/audio/upload"
    files = {"file": (filename, file_bytes, "audio/mpeg" if filename.endswith(".mp3") else "audio/wav")}
    response = requests.post(url, files=files, headers=get_headers(token))
    if response.status_code != 201:
        raise Exception(response.json().get("message", "Audio upload failed"))
    return response.json()

def evaluate_audio_explanation(audio_file_id: int, concept_id: int, token: str) -> dict:
    """Triggers the full ASR and concept similarity scoring pipeline on the backend."""
    url = f"{get_api_url()}/api/v1/ai/evaluate"
    params = {
        "audio_file_id": audio_file_id,
        "reference_concept_id": concept_id
    }
    response = requests.post(url, params=params, headers=get_headers(token))
    if response.status_code != 200:
        raise Exception(response.json().get("message", "AI pipeline evaluation failed"))
    return response.json()

def get_evaluation_history(token: str) -> list:
    """Fetches list of previous evaluations for the logged-in user."""
    url = f"{get_api_url()}/api/v1/ai/history"
    response = requests.get(url, headers=get_headers(token))
    if response.status_code != 200:
        raise Exception("Failed to fetch evaluation history")
    return response.json()

def get_gemini_feedback(evaluation_result_id: int, token: str) -> dict:
    """Retrieves qualitative Gemini feedback for an evaluation result."""
    url = f"{get_api_url()}/api/v1/ai/feedback"
    params = {"evaluation_result_id": evaluation_result_id}
    response = requests.post(url, params=params, headers=get_headers(token))
    if response.status_code != 200:
        raise Exception("Failed to retrieve Gemini feedback")
    return response.json()

def download_report(report_id: int, token: str) -> bytes:
    """Downloads raw PDF bytes from report download endpoint."""
    url = f"{get_api_url()}/api/v1/reports/download/{report_id}"
    response = requests.get(url, headers=get_headers(token))
    if response.status_code != 200:
        raise Exception("Failed to download PDF report")
    return response.content

def list_reports(token: str) -> list:
    """Retrieves all generated reports metadata."""
    url = f"{get_api_url()}/api/v1/reports/"
    response = requests.get(url, headers=get_headers(token))
    if response.status_code != 200:
        raise Exception("Failed to retrieve reports list")
    return response.json()

def generate_report(evaluation_result_id: int, token: str) -> dict:
    """Triggers report generation for an evaluation result ID."""
    url = f"{get_api_url()}/api/v1/reports/generate"
    params = {"evaluation_result_id": evaluation_result_id}
    response = requests.post(url, params=params, headers=get_headers(token))
    if response.status_code != 201:
        raise Exception("Failed to generate PDF report")
    return response.json()
