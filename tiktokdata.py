import re
import requests


def get_tiktok_id(url):
    if "vm.tiktok.com" in url or "vt.tiktok.com" in url:
        response = requests.head(url, allow_redirects=True)
        url = response.url

