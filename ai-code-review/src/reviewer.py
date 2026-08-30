import os
import json
import logging
from google import genai
from google.genai.errors import APIError
from src.validator import validate_env
from src.logger import log_success, log_error, log_warning, log_info, log_highlight, log_step

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class CodeReviewer:
    """
    AI-powered code review tool using Google Gemini API.
    Analyzes source code for bugs, style issues, and complexity improvements.
    """

    def __init__(self, model: str = "gemini-3.6-flash") -> None:
        """
        Initialize the reviewer with Gemini API client.
        
        Args:
            model (str): Gemini model name (default: gemini-3.6-flash)
        """
        self.api_key = validate_env()
        self.client = genai.Client(api_key=self.api_key)
        self.model = model
        log_success(f"Initialized CodeReviewer with model: {model}")

    def __repr__(self) -> str:
        return f"CodeReviewer(model='{self.model}')"

    def review_code(self, code: str, filename: str = "unknown.py") -> dict:
        """
        Review source code using Gemini API.
        
        Args:
            code (str): Source code string to review
            filename (str): Name of the file being reviewed
            
        Returns:
            dict: Dictionary with review results
        """
        if not code or not code.strip():
            return {
                "filename": filename,
                "status": "empty",
                "issues": [],
                "summary": "No code provided for review",
                "suggestions": []
            }

        log_step(f"Reviewing {filename} ({len(code)} characters)")

        # Construct the prompt for code review
        prompt = self._build_review_prompt(code, filename)

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
            )

            if not response or not response.text:
                log_error("Empty response from Gemini API")
                return {
                    "filename": filename,
                    "status": "error",
                    "issues": [],
                    "summary": "Received empty response from AI model",
                    "suggestions": []
                }

            return self._parse_review_response(response.text, filename)

        except APIError as e:
            error_msg = f"Gemini API error: {e.code} {e.status}. {e.message}"
            log_error(error_msg)
            return {
                "filename": filename,
                "status": "error",
                "issues": [{"severity": "FAIL", "line": 0, "message": error_msg, "suggestion": "Check API key or status."}],
                "summary": error_msg,
                "suggestions": []
            }
        except Exception as e:
            log_error(f"Unexpected error: {str(e)}")
            return {
                "filename": filename,
                "status": "error",
                "issues": [],
                "summary": f"API error: {str(e)}",
                "suggestions": []
            }

    def _build_review_prompt(self, code: str, filename: str) -> str:
        """Build the system prompt for code review."""
        return f"""
        You are an expert senior code reviewer. Analyze the following {filename} code and provide constructive feedback.

        Please return your analysis in JSON format with these exact keys:
        - "issues": array of issue objects with "line", "severity" (error/warning/info), "description", "suggestion"
        - "summary": concise summary of the review
        - "strengths": array of what's good in the code
        - "suggestions": array of general improvement suggestions

        Code to review:
        ```python
        {code}
        ```
        """

    def _parse_review_response(self, response_text: str, filename: str) -> dict:
        """
        Parse the Gemini API response.
        
        Args:
            response_text (str): Raw response text from API.
            filename (str): Name of the file being reviewed.
            
        Returns:
            dict: Parsed json review data.
        """
        try:
            # Try to extract JSON from the response
            # Gemini may wrap text, so we look for JSON block
            start_idx = response_text.index('{')
            end_idx = response_text.rindex('}') + 1
            data = json.loads(response_text[start_idx:end_idx])

            # Ensure required keys exist
            data.setdefault("issues", [])
            data.setdefault("summary", "No summary provided")
            data.setdefault("strengths", [])
            data.setdefault("suggestions", [])

            log_success(f"Review complete for {filename}")
            return data

        except (json.JSONDecodeError, ValueError) as e:
            log_warning(f"Could not parse JSON response: {str(e)}")
            return {
                "filename": filename,
                "status": "parsed_error",
                "issues": [],
                "summary": response_text[:200] if response_text else "Empty response",
                "suggestions": []
            }