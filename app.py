from flask import Flask, render_template, request, jsonify
from threading import Thread
import csv

from crawler import crawl_information, get_review_api, preprocessing_review, extract_goods_no, tf_idf_wordcloud
from model_util import analyze_reviews


app = Flask(__name__)


# 작업 상태 변수 (collecting → analyzing → done)
review_status = 'idle'
info_status = 'idle'

# 결과 저장 변수
reviews = []
model_result = {}
goods_information = None


# 기본 페이지
@app.route('/')
def webpage():
    return render_template('murisu.html')

# 사용자가 url 입력 후 분석 버튼 클릭 시
@app.route('/start_crawling', methods=['POST'])
def start_crawling():
    global review_status, info_status, reviews, model_result, goods_information
    
    # 상태 초기화
    review_status = 'collecting'
    info_status = 'collecting'
    reviews = []
    model_result = {}
    goods_information = []

    url = request.form['user_url']

    review_thread = Thread(target=get_reviews, args=(url,))
    info_thread = Thread(target=get_goods_information, args=(url,))
    
    review_thread.start()
    info_thread.start()

    return jsonify({'status': 'started'})

# 리뷰 api를 사용해 리뷰 수집 후 모델 분석
def get_reviews(url):

    global review_status, reviews, model_result, tfidf_wordcloud
    
    try:
        # url에서 상품 번호 추출
        goods_no = extract_goods_no(url)

        # 리뷰 추출
        reviews = get_review_api(goods_no)
        with open("reviews.csv", "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["리뷰"])  # 헤더
            for review in reviews:
                writer.writerow([review])

        print(f"[DEBUG] 수집된 리뷰 수: {len(reviews)}")

        # 리뷰 전처리
        preprocessed_reviews = preprocessing_review(reviews)
        print(f"[DEBUG] 전처리된 리뷰 수: {len(preprocessed_reviews)}")
        if not preprocessed_reviews:
            print("[ERROR] 전처리 결과가 비어 있음")
            return  # 분석 실행하지 않고 종료
        
        # 모델 분석
        review_status = 'analyzing'
        print("[DEBUG] analyze_reviews() 호출 완료")
        model_result = analyze_reviews(preprocessed_reviews)
        
        # tf-idf 분석
        print("[DEBUG] tfidf_wordcloud() 호출 완료")
        try:
            tfidf_wordcloud = tf_idf_wordcloud(preprocessed_reviews)
        except Exception as e:
            print(f"Wordcloud 생성 중 오류: {e}")
            tfidf_wordcloud = []

        # 완료로 상태 변경
        review_status = 'done'

    except Exception as e:
        print(f"Error occurred: {e}")
        review_status = 'error'

def get_goods_information(url):

    global info_status, goods_information

    try:
        goods_information = crawl_information(url)
        info_status = 'done'
    except Exception as e:
        print(f"상품 정보 수집 중 일부 실패: {e}")
        goods_information = ["정보 없음", "정보 없음", None, None, None]
        info_status = 'error'

@app.route('/check')
def check_status():
    global review_status, info_status

    if review_status == 'error' and info_status == 'error':
        return jsonify({'status': 'error'})
    
    if review_status == 'done' and info_status == 'done':
        return jsonify({'status': 'done'})
    
    if review_status == 'analyzing':
        return jsonify({'status': 'analyzing'})
    
    return jsonify({'status' : 'collecting'})

    

@app.route('/result')
def result():
      
    return render_template(
        'result copy.html',
        reviews = reviews,
        goods_info = goods_information,
        model_result = model_result,
        tfidf_result = tfidf_wordcloud
    ) 

if __name__ == '__main__':
    app.run(host = '0.0.0.0',debug=True, use_reloader=False)

