# Musinsa Review Analysis Flask

무신사 상품 URL을 입력하면 상품 정보와 리뷰를 수집하고, 한국어 전처리와 감성 분석을 거쳐 결과를 보여주는 Flask 기반 웹 서비스입니다.

## What it does
- 무신사 상품 정보와 리뷰를 수집합니다.
- 리뷰를 전처리하고 문장 단위로 분리합니다.
- 저장된 Keras 모델로 속성별 감성 분석을 수행합니다.
- TF-IDF 기반 키워드 데이터를 생성해 결과 화면에 활용합니다.
- 수집과 분석을 비동기 스레드로 처리해 진행 상태를 확인할 수 있습니다.

## Tech Stack
- Backend: Python, Flask
- Crawling / API: Selenium, Requests, BeautifulSoup4
- NLP / ML: TensorFlow, Keras, KoNLPy, KSS, scikit-learn, NumPy, Pandas
- Environment: Windows, Python venv

## Project Structure
```text
flask/
├─ app.py
├─ crawler.py
├─ model_util.py
├─ requirements.txt
├─ install.ps1
├─ run.ps1
├─ run.bat
├─ model/
├─ static/
└─ templates/
```

## Screenshots
아래 이미지는 나중에 추가하면 됩니다.

### Main Page
![Main Page 1](./assets/screenshots/main-page.png)
![Main Page 2](./assets/screenshots/main-page2.png)
![Main Page 3](./assets/screenshots/main-page3.png)
### Analysis Result
![Analysis Result 1](./assets/screenshots/result-page.png)
![Analysis Result 2](./assets/screenshots/result-page2.png)
![Analysis Result 3](./assets/screenshots/result-page3.png)
![Analysis Result 4](./assets/screenshots/result-page4.png)
### Loading State
![Loading State](./assets/screenshots/loading.png)

## Key Files
- `app.py`: Flask 라우팅, 상태 관리, 결과 페이지 연결
- `crawler.py`: 상품 정보/리뷰 수집, 전처리, TF-IDF 키워드 추출
- `model_util.py`: 저장된 모델 로딩 및 리뷰 분석
- `install.ps1`: venv 생성 및 패키지 설치
- `run.ps1`, `run.bat`: 프로젝트 venv로 앱 실행

## Setup
```powershell
.\install.ps1
```

## Run
```powershell
.\run.ps1
```

or

```bat
run.bat
```

## Portfolio Highlights
- Flask 기반 웹 애플리케이션 설계와 라우팅 구현
- 크롤링, API 연동, 한국어 NLP 전처리 파이프라인 구성
- 저장된 모델을 이용한 추론 중심 분석 구조 구현
- 비동기 처리와 상태 체크로 사용자 경험 개선
- Windows 환경에서 재실행 가능한 설치/실행 스크립트 구성

## Notes
- 모델 파일과 실행 환경이 함께 맞아야 안정적으로 동작합니다.

