# 보조: 앱 서버 다시 켜기

모아카페 챗봇 앱 서버를 다시 켜 줘. 코드는 고치지 않는다.

1. 8501 포트에서 실행 중인 streamlit 서버가 있으면 끈다.
2. 가상환경 파이썬 `-m streamlit run app.py --server.headless true --server.port 8501`을 백그라운드로 실행한다 (Windows: PowerShell `Start-Process`, Mac: `nohup … > streamlit.log 2>&1 &`).
3. 몇 초 뒤 http://localhost:8501 이 열리는지 확인하고 주소를 알려 준다. 열리지 않으면 오류 내용을 보여 준다.

서버 실행에 허락이 필요하면 나에게 요청한다.
