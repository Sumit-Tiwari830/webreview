from django.shortcuts import render
from selenium import webdriver
import cloudinary
import cloudinary.api
import cloudinary.uploader
import requests
from django.views.decorators.http import require_http_methods
import json
from django.http import JsonResponse
from .models import Review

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
    # I changed the user ID slightly so it starts a brand new, clean session
    url = "https://general-runtime.voiceflow.com/state/user/instructor_test_001/interact?logs=off"

    payload = {
        "action": {
            # Since you have no intent, we use 'launch' to hit the Start block
            "type": "launch"
        },
        "config": {
            "tts": False,
            "stripSSML": True,
            "stopAll": True,
            "excludeTypes": ["block", "debug", "flow"]
        },
        "state": { 
            "variables": { 
                # This passes the URL. Ensure your Voiceflow API block uses {screenshot_url}
                "screenshot_url": screenshot_url 
            } 
        }
    }
    
    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "Authorization": "VF.DM.69d825c30caf695dd50cc397.3fFjHaopTySuNng0" # Your key from earlier
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=20)
        data = response.json()
        
        # Printing raw data so you can see exactly what comes back in the terminal
        print("\n--- RAW VOICEFLOW DATA ---")
        print(data)
        
        review_text = "Waiting for AI..."
        
        # I simplified your instructor's text extraction. Voiceflow usually puts the text in 'message'
        for item in data:
            if item.get('type') == 'text':
                if 'message' in item['payload']:
                    review_text = item['payload']['message']
                    break
                elif 'slate' in item['payload']: # Fallback for the instructor's method
                    review_text = item['payload']['slate']['content'][0]['children'][0]['text']
                    break

        return review_text

    except Exception as e:
        print(f"Error: {e}")
        return "Failed to get review."
@require_http_methods(["POST"])
def submit_url(request):
    data = json.loads(request.body)
    domain = data.get('domain')

    website_screenshot = take_screenshot(domain)
    website_review = get_review(website_screenshot)

    new_review_object = Review.objects.create(
        site_url = domain,
        site_image_url = website_screenshot,
        feedback = website_review,
    )

    review_id = new_review_object.id

    response_data = {
        'website_screenshot': website_screenshot,
        'website_review': website_review,
        'review_id': review_id,
    }

    return JsonResponse(response_data)

@require_http_methods(["POST"])
def feedback(request):
    data = json.loads(request.body)
    review_id = data.get('id')
    type = data.get('type')

    try:
        review = Review.objects.get(id=review_id)
        review.user_rating = type
        review.save()

        return JsonResponse({"status": "success", "message": "Feedback submitted"})
    except Review.DoesNotExist:
        return JsonResponse({"status": "error", "message": "Review not found"})  
def index(request):
   # screenshot_url = take_screenshot("https://priyanshu-2026.vercel.app/")
   # get_review(screenshot_url)
    return render(request, 'index.html')