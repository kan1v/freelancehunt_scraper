from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import os

SEEN_LINKS_FILE = "seen_links.txt"

def load_seen_links():
    if os.path.exists(SEEN_LINKS_FILE):
        with open(SEEN_LINKS_FILE, 'r') as f:
            return set(line.strip() for line in f)
    return set()

def save_seen_links(links):
    with open(SEEN_LINKS_FILE, 'a') as f:
        for link in links:
            f.write(link + '\n')

def collect_new_orders():
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--no-sandbox')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36')

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

    url = 'https://freelancehunt.com/projects?skills%5B0%5D=103&skills%5B1%5D=169&skills%5B2%5D=170&skills%5B3%5D=180&skills%5B4%5D=22&_gl=1*16dxsyw*_up*MQ..&gclid=Cj0KCQjw267GBhCSARIsAOjVJ4GMjQzjGKhWEqFkQzeDLNHpdXZLLcu___5eg8Q4XWzUAo5CscvqjpcaAkztEALw_wcB&gbraid=0AAAAAodmEEKrGY1yW-fgKiCZIUyjXOtIj'
    driver.get(url)
    time.sleep(3)

    seen_links = load_seen_links()
    order_blocks = driver.find_elements(By.CSS_SELECTOR, 'td.left')
    print(f'🔍 Найдено заказов на странице: {len(order_blocks)}')

    new_orders = []
    new_links = []

    for item in order_blocks:
        try:
            task_link = item.find_element(By.TAG_NAME, 'a')
            href = task_link.get_attribute('href')
            title = task_link.text.strip()
            description = task_link.get_attribute('data-original-title')

            if href and href not in seen_links:
                new_orders.append({
                    'href': href,
                    'title': title,
                    'description': description
                })
                new_links.append(href)
        except Exception as e:
            print("⚠️ Ошибка при обработке элемента:", e)

    driver.quit()

    if new_links:
        save_seen_links(new_links)

    return new_orders
