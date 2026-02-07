import requests
from bs4 import BeautifulSoup

url = "https://en.wikipedia.org/wiki/List_of_newspapers_in_France"
headers = {'User-Agent': 'Mozilla/5.0'}
r = requests.get(url, headers=headers)
soup = BeautifulSoup(r.text, 'html.parser')

print("Page Title:", soup.title.string)
content = soup.find('div', class_='mw-parser-output')
if content:
    print("Found mw-parser-output")
    children = content.find_all(recursive=False)
    print("Children tags (first 20):", [c.name for c in children[:20]])
    for c in children:
        if c.name in ['h2', 'h3', 'ul', 'table']:
             print(f"Tag: {c.name}, text start: {c.get_text()[:30].strip()}")
else:
    print("NOT Found mw-parser-output")
