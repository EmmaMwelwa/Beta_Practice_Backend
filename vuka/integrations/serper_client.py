import os
import httpx
from dotenv import load_dotenv

load_dotenv()

SERPER_SEARCH_URL= os.getenv("SERPER_SEARCH_URL")

class SerperClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("SERPER_API_KEY")
        if not self.api_key:
            raise RuntimeError(
                "No Serper API key provided. Please set the SERPER_API_KEY environment variable.")

    def search(self, query: str, num_results: int = 10) -> list[dict]:
        payload = {"q": query, "num": num_results}
        headers = {"X-API-KEY": self.api_key, "Content-Type": "application/json"}

        with httpx.Client(timeout=15.0) as client:
            response = client.post(SERPER_SEARCH_URL, json=payload, headers=headers)
            response.raise_for_status()

        return response.json().get("organic", [])