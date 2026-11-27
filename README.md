# URL 단축기와 해시 충돌

Python 3 표준 라이브러리로 구현한 고급알고리즘 과제 2. 개별 체이닝과 선형 탐지를 같은 웹 서버에서 비교한다.

## 실행

```sh
make test
make serve
```

브라우저에서 http://localhost:8000 을 연다. Codespaces에서는 포트 8000의 전달 주소를 연다. 상단의 **체이닝 홈**과 **선형 탐지 홈**이 각각 별도 테이블을 사용한다. 기본 화면을 선형 탐지로 시작하려면 `make serve TABLE=probe`를 쓴다. 종료는 Ctrl+C이다.

## 예시 영상의 충돌 재현

새 서버에서 체이닝 홈을 열고 아래 주소 두 개를 순서대로 입력한다. 마지막 슬래시와 www를 추가하면 해시값이 달라진다.

1. `https://yonsei.ac.kr`
2. `https://google.com`

**해시 테이블**을 누르면 3번 칸의 체인 길이가 2이다. 새 노드를 앞에 넣으므로 Google(코드 2) → 연세대(코드 1) 순서다. 두 노드의 호너 계산을 펼치면 마지막 나머지가 모두 3이다.

선형 탐지 홈에서 똑같이 입력하고 해시 테이블을 연다. 연세대는 3번 칸, Google은 4번 칸에 저장된다. Google의 방문 경로는 **3 → 4**이다. 각 화면에서 두 코드를 누르면 원래 주소로 이동한다. 같은 주소를 다시 입력하면 기존 코드가 나온다. 서비스는 메모리에 저장하므로 재시작하면 초기화된다.

## 실험

```sh
make experiment
make compare
```

`experiments/results.csv`와 `results.svg`는 체이닝 단독 실험, `comparison.csv`와 `comparison.svg`는 두 방식 비교 실험이다. 4,093칸으로 고정한 각 테이블에 같은 키를 같은 순서로 넣었다. 각 적재율에서 다섯 시드로 반복하고, 매번 저장한 키 전체와 미등록 키 2,500개를 조회했다. 점은 측정, 점선은 해당 적재율의 이론값이다. 비교 그래프의 세로축은 log(1+비용)으로 간격을 조정했고 눈금은 실제 비용이다.

![두 충돌 처리 방식의 탐색 비용](experiments/comparison.svg)

## 파일

`src/hash_table.py`는 호너 해시와 연결 리스트, `src/probing_table.py`는 선형 탐지, `src/shortener.py`는 주소와 코드의 양방향 매핑, `src/server.py`는 입력 폼·리디렉션·테이블 화면을 담당한다. `SPEC.md`와 `.github/copilot-instructions.md`는 작성자가 검토할 초안이다.
