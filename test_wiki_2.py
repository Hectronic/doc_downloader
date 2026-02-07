import requests
from bs4 import BeautifulSoup

url = "https://en.wikipedia.org/wiki/List_of_newspapers_in_France"
headers = {'User-Agent': 'Mozilla/5.0'}
r = requests.get(url, headers=headers)
soup = BeautifulSoup(r.text, 'html.parser')

h2 = soup.find('h2')
if h2:
    print("H2 found:", h2.get_text())
    print("H2 parent:", h2.parent.name, h2.parent.get('class'))
    # Print siblings
    print("H2 siblings tags:", [s.name for s in h2.find_next_siblings()[:10]])
