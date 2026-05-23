from flask import Flask, render_template, request, jsonify
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


import re
import time

app = Flask(__name__)


# ----------------------------------
# REMOVE SUBDOMAINS
# ----------------------------------

def root_domain(domain):

    parts = domain.split('.')

    if len(parts) >= 2:
        return '.'.join(parts[-2:])

    return domain



# ----------------------------------
# SCRAPER
# ----------------------------------

def scrape_domains(url):

    collected_domains = set()

    options = uc.ChromeOptions()

    options.add_argument(r'--user-data-dir=C:\ChromeProfile')
    options.add_argument('--start-maximized')

    driver = uc.Chrome(
        options=options,
        version_main=148
    )

    driver.get(url)

    print('Waiting for page...')

    time.sleep(10)

    page_count = 1

    while True:

        print(f'Processing page {page_count}')

        time.sleep(3)

        body_text = driver.find_element(By.TAG_NAME, 'body').text

        found = re.findall(
            r'[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
            body_text
        )

        for d in found:

            d = d.lower()

            if not any(x in d for x in [
                'senderscore',
                'validity',
                'google',
                'jquery',
                'css',
                'selenium'
            ]):

                collected_domains.add(root_domain(d))

        try:

            next_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((
                    By.CSS_SELECTOR,
                    'a.next, .pagination-next, [aria-label="Next"], .btn-next, .next-page'
                ))
            )

            classes = next_button.get_attribute('class') or ''

            if 'disabled' in classes.lower():
                break

            driver.execute_script(
                'arguments[0].scrollIntoView({block:"center"});',
                next_button
            )

            time.sleep(1)

            driver.execute_script(
                'arguments[0].click();',
                next_button
            )

            page_count += 1

            time.sleep(3)

        except Exception as e:

            print(e)
            break

    driver.quit()

    return sorted(collected_domains)


# ----------------------------------
# HOME
# ----------------------------------

@app.route('/')
def home():
    return render_template('index.html')


# ----------------------------------
# EXTRACT
# ----------------------------------

@app.route('/extract', methods=['POST'])
def extract():

    sender_url = request.form.get('url')

    if not sender_url:

        return jsonify({
            'success': False,
            'message': 'No URL provided'
        })

    try:

        domains = scrape_domains(sender_url)

        return jsonify({
            'success': True,
            'count': len(domains),
            'domains': domains
        })

    except Exception as e:

        return jsonify({
            'success': False,
            'message': str(e)
        })


if __name__ == '__main__':
    app.run(debug=True)