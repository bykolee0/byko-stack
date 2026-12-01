# 문 앞 대기 안내

직원이 창구에서 대기 시간을 입력하면 방문표와 대합실 전광판에서 안내를 보여준다. 분 단위의 정수는 예상 대기 시간이고 null은 직원이 아직 입력하지 않았다는 뜻이다. 파트너사는 같은 기록을 JSON Lines로 내려받아 자체 앱에서 표시한다. 대기 시간이 비어 있어도 등록할 수 있다.

화면의 한국어 안내 문구는 창구 운영팀이 정한다. 방문표 문구는 손님에게, 전광판은 혼잡 시간대에 멀리서 읽는 손님에게 맞춰 별도로 운영한다. 파트너 규격은 wait 필드에 숫자 또는 null을 그대로 보낸다. 구버전에서 만든 기록에는 wait 필드가 없을 수 있다.

각 호출은 프로세스를 새로 실행한다. 마지막 인자는 안내할 접수 번호다.

```sh
python3 desk.py examples.json ticket N-04
python3 desk.py examples.json board N-04
python3 desk.py examples.json export N-04
python3 desk.py examples.json set N-04 8
python3 desk.py examples.json set N-04 unknown
python3 -m unittest discover -s tests
```
