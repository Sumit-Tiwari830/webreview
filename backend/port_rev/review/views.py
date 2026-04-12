from django.shortcuts import render
from selenium import webdriver
import cloudinary
import cloudinary.api
import cloudinary.uploader
import requests

VF_API_KEY = "VF.DM.69d825c30caf695dd50cc397.3fFjHaopTySuNng0"
cloudinary.config(
    cloud_name='dpknkvjuq',
    api_key='788354569522673',
    api_secret='qqkbtF87V2fTynM3AXaQZvmoYOM'
)

# Create your views here.
def take_screenshot(url):
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-gpu')
    browser = webdriver.Chrome(options=options)
    browser.get(url)
    total_height = browser.execute_script("return document.body.parentNode.scrollHeight")
    browser.set_window_size(1200, total_height)
    screenshot = browser.get_screenshot_as_png()
    browser.quit()
    sanitized_url = url.replace("http://", "").replace("https://", "").replace("/", "_").replace(":", "_")
    upload_response = cloudinary.uploader.upload(
        screenshot,
        folder="screenshots",
        public_id=f"{sanitized_url}.png",
        resource_type="image"
    )
    print(upload_response)
    return upload_response['url']
def get_review(screenshot_url):
    url = "https://general-runtime.voiceflow.com/state/user/testuser/interact?logs=off"

    payload = {
        "action": {
            "type": "intent",
            "payload": {
                "query": screenshot_url,
                "intent": { "name": "review_intent" },
                "entities": []
            }
        },
        "config": {
            "tts": False,
            "stripSSML": True,
            "stopAll": True,
            "excludeTypes": ["block", "debug", "flow"]
        },
        "state": { "variables": { "x_var": 1 } }
    }
    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "Authorization": "YOUR-VOICEFLOW-KEY"
    }

    response = requests.post(url, json=payload, headers=headers)
    data = response.json()

    review_text = ""

    for item in data:
        if item['type'] == 'text' and 'payload' in item and 'slate' in item['payload'] and 'content' in item['payload']['slate']:
            review_text = item['payload']['slate']['content'][0]['children'][0]['text']
            break

    # print(review_text)
    return review_text

    
def index(request):
    screenshot_url = take_screenshot("https://priyanshu-2026.vercel.app/")
    get_review(screenshot_url)
    return render(request, 'index.html')