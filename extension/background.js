// 저장소 이름을 다르게 만들었다면 이 주소만 바꾸세요.
const APP_URL = 'https://todayplus.github.io/lifemaster-map/';

// 아이콘을 누르면 새 탭으로 엽니다. 별도 권한이 필요 없어요.
chrome.action.onClicked.addListener(() => chrome.tabs.create({ url: APP_URL }));
