"""단어 찾기 주제와 낱말 (직접 고른 목록). 한글은 2~4글자, 영어는 3~8글자.
오늘의 판은 날마다 주제 하나를 골라 그 안에서 낱말을 뽑음. assets/words.js가 /assets/words-data.json으로 같은 목록을 받아 자유 플레이 판을 만듦"""

KO = {
    "과일": "사과 바나나 포도 딸기 수박 복숭아 참외 키위 망고 자두 체리 레몬 오렌지 블루베리 석류 앵두 살구 홍시",
    "채소": "당근 감자 고구마 양파 마늘 오이 호박 배추 상추 시금치 브로콜리 가지 고추 버섯 토마토 양배추 콩나물 대파",
    "동물": "호랑이 사자 코끼리 기린 원숭이 토끼 강아지 고양이 다람쥐 여우 늑대 판다 하마 얼룩말 고슴도치 너구리 캥거루 수달",
    "바다": "고래 상어 문어 오징어 해파리 불가사리 거북이 돌고래 꽃게 새우 조개 미역 산호 물개 펭귄 갈매기 파도 모래",
    "날씨": "햇빛 구름 소나기 무지개 천둥 번개 안개 장마 태풍 바람 이슬 서리 우박 황사 함박눈 가랑비 폭염 눈보라",
    "직업": "의사 간호사 선생님 경찰관 소방관 요리사 가수 화가 기자 변호사 농부 어부 배우 작가 미용사 약사 판사 제빵사",
    "탈것": "자동차 버스 기차 비행기 자전거 지하철 택시 트럭 오토바이 유람선 잠수함 구급차 소방차 킥보드 마차 열기구 케이블카 요트",
    "한식": "김치 비빔밥 불고기 떡볶이 김밥 라면 냉면 만두 순대 잡채 삼계탕 갈비 된장국 국수 떡국 파전 호떡 식혜",
    "운동": "축구 야구 농구 배구 수영 탁구 테니스 골프 마라톤 스키 태권도 유도 양궁 볼링 줄넘기 체조 등산 요가",
    "악기": "피아노 기타 바이올린 첼로 드럼 플루트 하프 트럼펫 가야금 장구 꽹과리 해금 대금 실로폰 오카리나 하모니카 탬버린 오르간",
    "색깔": "빨강 주황 노랑 초록 파랑 남색 보라 분홍 하양 검정 회색 갈색 하늘색 연두 은색 금색 살구색 청록",
    "곤충": "나비 개미 꿀벌 잠자리 메뚜기 매미 무당벌레 반딧불이 사마귀 귀뚜라미 모기 파리 풍뎅이 사슴벌레 하늘소 소금쟁이 나방 거미",
    "꽃": "장미 튤립 해바라기 진달래 개나리 국화 백합 무궁화 벚꽃 민들레 코스모스 수선화 동백꽃 라벤더 안개꽃 카네이션 연꽃 나팔꽃",
    "집 안": "냉장고 세탁기 침대 소파 식탁 의자 책상 옷장 거울 커튼 시계 전등 선풍기 청소기 이불 베개 화분 신발장",
    "학교": "교실 칠판 공책 연필 지우개 필통 가방 운동장 급식 방학 숙제 시험 친구 도서관 사물함 체육 음악 미술",
    "우리나라 도시": "서울 부산 대구 인천 광주 대전 울산 세종 수원 전주 제주 강릉 경주 포항 춘천 청주 여수 목포",
    "몸": "머리 어깨 무릎 발가락 손가락 팔꿈치 눈썹 이마 입술 배꼽 허리 손목 발목 엉덩이 손톱 발바닥 콧등 귓불",
    "겨울": "눈사람 썰매 장갑 목도리 털모자 붕어빵 군고구마 호빵 스케이트 눈싸움 난로 고드름 산타 함박눈 핫초코 담요 연말 온천",
    "카페": "커피 라떼 녹차 홍차 우유 케이크 쿠키 마카롱 와플 빙수 주스 머핀 코코아 빨대 머그컵 시럽 크림 바닐라",
    "마음": "기쁨 슬픔 행복 설렘 걱정 분노 놀람 미소 눈물 사랑 그리움 외로움 즐거움 짜증 평온 용기 감사 희망",
}

EN = {
    "Fruit": "APPLE BANANA GRAPE PEACH MANGO LEMON CHERRY MELON KIWI PLUM PEAR ORANGE BERRY LIME FIG",
    "Animals": "TIGER LION ZEBRA PANDA HORSE RABBIT MONKEY KOALA WHALE SHARK OTTER EAGLE SNAKE CAMEL MOUSE",
    "Weather": "RAIN SNOW WIND CLOUD STORM SUNNY FOG FROST HAIL THUNDER BREEZE MIST",
    "Food": "PIZZA PASTA BREAD SALAD SOUP RICE NOODLE CHEESE BURGER TACO CURRY SUSHI COOKIE CAKE",
    "Sports": "SOCCER TENNIS GOLF SKI SWIM RUGBY HOCKEY BOXING CHESS CYCLING ROWING KARATE",
    "Colors": "RED BLUE GREEN YELLOW PURPLE ORANGE PINK BLACK WHITE BROWN GRAY SILVER GOLD",
    "Ocean": "WAVE CORAL CRAB SHELL WHALE SQUID OCTOPUS SEAL TIDE REEF SAND DOLPHIN",
    "Kitchen": "SPOON FORK KNIFE PLATE BOWL OVEN PAN KETTLE TOASTER MUG LADLE WHISK",
    "School": "BOOK PENCIL ERASER DESK CHAIR TEACHER CLASS LUNCH RULER PAPER BOARD QUIZ",
    "Music": "PIANO GUITAR DRUM VIOLIN FLUTE HARP CELLO SONG BAND TRUMPET BASS NOTE",
    "Winter": "SNOWMAN SLED SCARF MITTEN COCOA SKATE ICICLE BLANKET FIRE BOOTS FROST CANDLE",
    "Space": "STAR MOON PLANET COMET ORBIT ROCKET GALAXY SUN MARS SATURN NEBULA METEOR",
    "Travel": "TRAIN PLANE TICKET HOTEL MAP BEACH PASSPORT SUITCASE CAMERA TOUR BUS FERRY",
    "Garden": "ROSE TULIP DAISY LILY SEED SOIL SHOVEL RAKE BEE WORM HOSE FENCE",
    "Feelings": "HAPPY SAD ANGRY CALM PROUD BRAVE SHY JOY FEAR HOPE LOVE KIND",
    "Home": "SOFA TABLE LAMP BED CLOCK MIRROR CURTAIN PILLOW DOOR WINDOW SHELF RUG",
}

KO = {k: v.split() for k, v in KO.items()}
EN = {k: v.split() for k, v in EN.items()}

for _k, _v in KO.items():
    assert all(2 <= len(w) <= 4 for w in _v) and len(set(_v)) == len(_v), _k
for _k, _v in EN.items():
    assert all(3 <= len(w) <= 8 and w.isalpha() and w.isupper() for w in _v) and len(set(_v)) == len(_v), _k
