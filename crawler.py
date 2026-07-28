from selenium import webdriver
from bs4 import BeautifulSoup
import numpy as np
import kss
import pandas as pd
from selenium.webdriver.chrome.options import Options
import requests
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from PIL import Image
from io import BytesIO
from sklearn.feature_extraction.text import TfidfVectorizer
from konlpy.tag import Okt
import matplotlib.pyplot as plt
import json
import re

# url 기반 상품 정보 추출
def extract_goods_no(url):
    goods = url.split("/")[-1]
    return goods


def _get_meta_content(soup, attrs):
    tag = soup.find("meta", attrs=attrs)
    if tag and tag.has_attr("content"):
        content = tag["content"].strip()
        return content if content else None
    return None

# 상품에 대한 기본 정보 추출
def crawl_information(url) -> list:
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--remote-allow-origins=*")
    chrome_options.add_argument("--window-size=1920,1080")

    driver = None
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(5)
        driver.get(url)

        title = "정보 없음"
        sale_price = "정보 없음"
        img_url = None
        scope = None
        review_count = None

        # soup 1차 (제품 상세 정보)
        soup = BeautifulSoup(driver.page_source, "html.parser")

        # 제목 추출
        title_section = soup.find('div', attrs={'class': 'sc-1omefes-0 kInhhK'})
        try:
            if title_section:
                title = title_section.get_text(strip=True) if title_section else "N/A"
            else:
                title = _get_meta_content(soup, {"property": "og:title"}) or soup.title.get_text(strip=True) if soup.title else title
        except Exception as e:
            print(f"제목 추출 실패: {e}")
            title = "정보 없음"

        # 가격 추출
        sale_section = soup.find('div', attrs={'class': 'sc-1hw5bl8-4 EvTxQ'})
        try:
            if sale_section:
                spans = sale_section.find_all('span')
                if spans:
                    if len(spans) >= 2:
                        sale_price = spans[1].get_text(strip=True)
                    else:
                        sale_price = spans[0].get_text(strip=True)
            else:
                sale_price = (
                    _get_meta_content(soup, {"property": "product:price:amount"})
                    or _get_meta_content(soup, {"property": "og:product:price:amount"})
                    or _get_meta_content(soup, {"itemprop": "price"})
                    or sale_price
                )
        except Exception as e:
            print(f"가격 추출 실패: {e}")
            sale_price = "N/A"

        # 이미지 추출
        img_section = soup.find('div', attrs={'class': 'sc-366fl4-3 cRHyEE'})
        try:
            if img_section:
                img_tag = img_section.find('img')
                if img_tag and img_tag.has_attr('src'):
                    img_url = img_tag['src']
            else:
                img_url = _get_meta_content(soup, {"property": "og:image"}) or img_url
        except Exception as e:
            print(f"이미지 추출 실패: {e}")
            img_url = None

        # 별점, 리뷰 개수 추출
        count_section = soup.find('div', attrs={'data-section-name': 'prd_title'})
        try:
            if count_section:
                spans = count_section.find_all('span')
                if len(spans) >= 2:
                    scope = spans[0].get_text(strip=True)
                    review_count = spans[1].get_text(strip=True)
            else:
                print("리뷰 수/별점 영역을 찾지 못함")
        except Exception as e:
            print(f"리뷰 수/별점 추출 실패: {e}")
            scope = None
            review_count = None

        return title, sale_price, img_url, scope, review_count
    finally:
        if driver is not None:
            driver.quit()



# 상품 리뷰 api로 추출
def get_review_api(goods_no, selected_similar_no=None, max_pages=100):
    review_set = set()
    page = 1

    while page <= max_pages:
        url = "https://goods.musinsa.com/api2/review/v1/view/list"
        params = {
            "page": page,
            "pageSize": 10,
            "goodsNo": goods_no,
            "sort": "up_cnt_desc",
            "selectedSimilarNo": selected_similar_no,
            "myFilter": "false",
            "isExperience": "false"
        }

        res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, params=params)

        if res.status_code != 200:
            print(f"요청 실패: {res.status_code}")
            break

        data = res.json()
        items = data.get("data", {}).get("list", [])

        if not items:
            print(f"{page}페이지에 리뷰 없음 → 종료")
            break

        for item in items:
            content = item.get("content")
            if content:
                review_set.add(content.strip()) # 텍스트 기준 중복 제거

        page += 1

    print(f"총 {len(review_set)}개 리뷰 수집 완료")
    return list(review_set)



# 리뷰 전처리하고 짧게 나누기
def preprocessing_review(reviews) -> list:
    reviews = pd.Series(list(reviews))  # set -> 리스트 -> Series 변환(for문 없이 벡터화된 문자 연산 가능)
    # 한글, 공백 제외하고 모두 제거
    reviews = reviews.str.replace("[^ㄱ-ㅎ ㅏ-ㅣ 가-힣]","",regex=True)

    # 애초에 한글이 없이 특수문자로만 이루어져 있었다면 공백만 남아있을텐데 빈값으로 만들기
    reviews = reviews.str.replace('^ +', "", regex=True)

    # 빈값을 null값으로
    reviews.replace("", np.nan, inplace=True)

    # null값 제거
    reviews.dropna(how='any', inplace=True)

    # 문장 단위로 한 번 더 나누기
    split_reviews = []

    for review in reviews:
        split_reviews.extend(kss.split_sentences(review))
    return split_reviews

# 리뷰 tf-idf 분석 후 wordcloud로 시각화
def tf_idf_wordcloud(reviews, font_path="NanumGothic.ttf"):
    preprocessed_reviews = []
    stopwords = [
        '너무', '정말', '근데', '그리고', '이건',
          '이것', '저는', '제가', '그냥', '너무나',
          '자주', '진짜', '조금', '완전']

    try:
        okt = Okt()
        for r in reviews:
            words = okt.nouns(r)
            preprocessed_reviews.append(' '.join([w for w in words if w not in stopwords and len(w) > 1]))
    except Exception as e:
        print(f"형태소 분석 실패, 정규식 기반으로 대체: {e}")
        for r in reviews:
            words = re.findall(r"[가-힣]{2,}", r)
            preprocessed_reviews.append(' '.join([w for w in words if w not in stopwords and len(w) > 1]))

    preprocessed_reviews = [text for text in preprocessed_reviews if text.strip()]

    if not preprocessed_reviews:
        with open("static/wordcloud_data.json", "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)
        return []

    vectorizer = TfidfVectorizer()
    tfidf = vectorizer.fit_transform(preprocessed_reviews)
    terms = vectorizer.get_feature_names_out()
    scores = tfidf.mean(axis=0).A1

    result = [{"name": terms[i], "value": float(scores[i])} for i in range(len(terms))]
    result = sorted(result, key=lambda x: x["value"], reverse=True)

    with open("static/wordcloud_data.json", "w", encoding="utf-8") as f:
        json.dump(result[:80], f, ensure_ascii=False, indent=2)

    return result[:80]