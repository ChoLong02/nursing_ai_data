# 0단계: 실습 환경 준비와 기본 챗봇(v0) 테스트

이 폴더(모아카페 QnA 챗봇 실습)를 실행할 수 있게 준비하고, 기본 챗봇 v0을 테스트해 줘. 코드와 데이터 파일은 고치지 않는다.

## 할 일
1. 이 폴더에 가상환경 `.venv`가 없으면 만든다 (Windows: `python -m venv .venv`, Mac: `python3 -m venv .venv`). 이미 있으면 그대로 쓴다.
2. 가상환경의 파이썬으로 패키지를 설치한다. 가상환경을 activate하지 말고 경로로 직접 실행한다.
   - Windows: `.venv\Scripts\python -m pip install -r requirements.txt`
   - Mac: `.venv/bin/python -m pip install -r requirements.txt`
3. `.env` 파일의 `OPENAI_API_KEY` 값이 비어 있으면 여기서 멈추고, 나에게 `.env`에 키를 넣어 달라고 알려 준다. 키 값은 절대 화면에 출력하지 않는다.
4. 가상환경의 파이썬으로 `check_env.py`를 실행하고 결과를 보여 준다. ❌가 있으면 원인과 해결 방법을 쉬운 말로 알려 주고 멈춘다.
5. 앱 서버를 백그라운드로 켠다. 이 대화가 서버 때문에 멈추지 않게 한다.
   - 실행할 명령: 가상환경 파이썬 `-m streamlit run app.py --server.headless true --server.port 8501`
   - Windows는 PowerShell의 `Start-Process`로, Mac은 `nohup … > streamlit.log 2>&1 &`로 실행한다.
   - 이미 8501 포트에서 실행 중이면 새로 켜지 않는다.
   - 몇 초 뒤 http://localhost:8501 이 열리는지 확인하고, 이 주소를 브라우저로 열라고 알려 준다.
6. 기본 챗봇 v0을 평가한다: 가상환경 파이썬 `-m eval.evaluate v0_basic`
   - 정답·모름·오답 개수를 보여 준다.
   - 오답 문항 3개를 표로 보여 준다: 번호, 질문, 챗봇 답, 판정 이유.

## 주의
- 패키지 설치, OpenAI 호출(평가), 서버 실행에는 인터넷과 명령 실행 허락이 필요하다. 허락이 필요하면 나에게 요청한다.
- 요청한 일 외에는 하지 않는다. 오류가 나면 추측해서 코드를 고치지 말고, 오류 내용과 해결 방법을 먼저 알려 준다.

## 끝나면
아래 세 가지를 짧게 알려 줘.
- 설치와 점검 결과
- 앱 주소 (http://localhost:8501)
- v0 평가 점수 (정답 / 모름 / 오답)
