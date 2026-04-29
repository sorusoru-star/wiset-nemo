# Nemo Scraping Prompt
## 1) HTTP 요청정보와 헤더

https://www.nemoapp.kr/api/store/search-list?Subway=222&Radius=1000&CompletedOnly=false&NELat=37.505878771882756&NELng=127.02949608551558&SWLat=37.50027603403071&SWLng=127.02261800738589&Zoom=15&SortBy=29&PageIndex=0

## 2) Payload 정보
Subway
222
Radius
1000
CompletedOnly
false
NELat
37.505878771882756
NELng
127.02949608551558
SWLat
37.50027603403071
SWLng
127.02261800738589
Zoom
15
SortBy
29
PageIndex
0
## 3) 응답의 일부를 Response 에서 일부를 복사해서 넣어주기 (전체는 토큰 수 제한으로 어렵습니다.)

items 하단의 모든 데이터를 수집할 것

```json
{
    "items": [
        {
```

## 4) 한페이지가 성공적으로 수집되는지 확인하기 sqlitedb에 저장하기
* 수집한 데이터는 data 폴더에 저장하고, 소스코드는 src폴더에 저장할 것 