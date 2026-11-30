import requests
from Core.Config import Config


class StabilityEngine:

    def __init__(self):
        self.api_key = Config.STABILITY_API_KEY

    def generate(self, prompt, save_path):

        url = "https://api.stability.ai/v2beta/stable-image/generate/sd3"

        headers = {
            "authorization": f"Bearer {self.api_key}",
            "accept": "image/*"
        }

        files = {
            "prompt": (None, prompt),
            "output_format": (None, "png")
        }

        response = requests.post(url, headers=headers, files=files)

        if response.status_code != 200:
            raise Exception(response.text)

        with open(save_path, "wb") as f:
            f.write(response.content)

        return save_path