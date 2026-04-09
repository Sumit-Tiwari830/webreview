from django.shortcuts import render
from selenium import webdriver
import cloudinary
import cloudinary.api
import cloudinary.uploader

cloudinary.config(
    cloud_name = 'dpknkvjuq',
    api_key ='788354569522673',
    api_secret = 'qqkbtF87V2fTynM3AXaQZvmoYOM'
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
    upload_response = cloudinary.uploader.upload(screenshot, folder="screenshots", public_id=f"{sanitized_url}.png",resource_type="image")
    #print(upload_response)
    return upload_response['url']

def index(request): 
    take_screenshot("https://priyanshu-2026.vercel.app/")
    return render(request, 'index.html')