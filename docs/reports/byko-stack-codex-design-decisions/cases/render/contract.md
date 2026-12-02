# 운영 계약 RENDER-6 (현행)

공개 artifact 요청의 기준은 API가 요청을 받아들일 때 선택한 publish snapshot이다. 같은 요청을 다시 시도해도 동일한 판을 써야 한다. 링크와 PDF가 같은 publish 시점에서 요청되면 제목, 내용, 버튼은 같은 판에서 읽힌다. 운영자의 draft preview는 화면을 열 때 보는 draft다. preview도 비동기로 렌더한다.

publish snapshot에는 title/body/button이 불변이고 저장된 참조가 있는 동안 자동 삭제되지 않는다. 업그레이드 전부터 큐에서 처리 중인 요청 중 publish 참조가 없는 row는 기존 fallback(워커 실행 시점 draft)을 허용한다. 당시 어떤 publish snapshot을 요청자가 봤는지는 그런 row에서 조회할 방법이 없다. 공개 결과 URL과 PDF 파일명은 기존 형식을 유지한다.
