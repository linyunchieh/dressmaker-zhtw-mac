"""在 Windows 版譯文之上再修正的用語：大陸服裝用語 → 台灣服裝業慣用說法。

fix(text, en, key) 傳回修正後的繁中字串；en 是同一個 key 的英文原文（沒有就給空字串），
用來把只該套用在特定條目的替換限定在對的範圍（例如「裙襬」只在英文是 Skirt 的款式／部件名裡改成「裙」，對話裡真的指下襬的不動）。
"""
import re

# 全域替換（舊 → 新），依序套用；長詞要排在會吃掉它的短詞前面
TERM_FIXES = [
    ('哥特', '哥德'), ('製衣', '裁縫'),
    ('帶腳紐扣', '有腳釦'), ('紐扣', '鈕釦'),
    ('繪製紙樣', '打版'), ('紙樣', '版型'),
    ('打底衫衣身', '內搭衫身片'), ('打底衫', '內搭衫'),
    ('衣身吊帶', '肩帶'), ('吊帶', '肩帶'),
    ('後衣身育克', '上身後剪接片'), ('育克襯衫', '剪接襯衫'), ('育克夾克', '剪接夾克'),
    ('立式育克', '立式剪接'), ('育克抽褶', '剪接抽褶'), ('育克', '剪接片'),
    ('嵌線', '滾邊'), ('漸變', '漸層'), ('海軍領', '水手領'), ('中式立領', '中國領'),
    ('氣眼', '雞眼'), ('波點', '點點'), ('燈芯絨', '燈心絨'), ('晚裝', '晚禮服'),
    ('工裝裙', '工作裙'), ('工裝', '工作服'),
    ('連衣裙', '洋裝'), ('裙裝', '洋裝'), ('尺碼', '尺寸'),
    ('羊毛呢', '毛呢'), ('粗花呢', '斜紋軟呢'), ('農婦袖', '農家袖'), ('蕩領', '垂墜領'),
    ('波萊羅', '波蕾若'), ('搭扣', '扣環'), ('西蘭苔', '青花筍'),
    ('小羊羔', '小羔羊'),  # 薇薇安對玩家的稱呼（lamb）
    ('哪隻是', '哪只是'),  # 普里婭：「你給她做的哪只是一條裙子」（簡轉繁誤字）
    # 戲劇的量詞用「齣」（簡轉繁誤字；「一出場」不是量詞，不能全域換）
    ('這出遊戲', '這齣遊戲'), ('一出鬧劇', '一齣鬧劇'), ('一出鬧鬼', '一齣鬧鬼'),
    ('一出綁架戲', '一齣綁架戲'), ('一出英雄救美', '一齣英雄救美'),
    # 問候語：Good afternoon → 午安（Good evening 的「晚上好」維持原樣）
    ('下午好', '午安'),
    # 「幹活」「活兒」改成台灣說法；逐句限定，避免誤改「生活」「靈活」「苦活」「活招牌」等
    ('勤奮幹活的鳥兒', '勤奮工作的鳥兒'), ('在田裡揮汗幹活', '在田裡揮汗耕作'), ('加班幹活', '加班'),
    ('畢竟是穿來幹活的', '畢竟是工作時穿的'), ('在這兒幹的活', '在這兒做的事'), ('幹著粗活', '做著粗活'),
    ('這份活我可以給你', '這份委託我可以付你'), ('這活我付你', '這件委託我付你'),
    ('需要體力和技術的活兒', '需要體力和技術的事'), ('這活兒苦得', '這差事苦得'),
    ('瑣碎磨人的活兒', '瑣碎磨人的工作'), ('或許有活兒給我做', '或許有工作給我做'),
    ('稀奇古怪的活兒', '稀奇古怪的委託'),
]
# Bodice：衣身 → 上身；部件名的方位改成「上身前片／後片」
BODICE_RE = [
    (re.compile(r'^上([前後])衣身'), r'上身\1上片'),
    (re.compile(r'^側([前後])衣身'), r'上身側\1片'),
    (re.compile(r'^前胸衣身'), '上身前胸片'),
    (re.compile(r'^([前後])衣身'), r'上身\1片'),
]
# Skirt：台灣的「裙襬」是下襬，款式名改成「X 裙」、部件名改成「裙片／裙身」
SKIRT_EXACT = {'裙襬': '裙子', '裙襬底邊': '裙襬', '裙襬腰頭': '裙腰頭', '全圓裙襬': '圓裙', '傘式裙襬': '傘裙'}
SKIRT_RE = [
    (re.compile(r'([上下])裙襬褶邊'), r'裙身\1層褶邊'),
    (re.compile(r'([前後左右層])裙襬'), r'\1裙片'),
    (re.compile(r'^裙襬'), '裙身'),
    (re.compile(r'裙?裙襬'), '裙'),
]
# 「一條連衣裙／晚裝」→「一件洋裝／晚禮服」
DRESS_MEASURE = re.compile(r'([一這那每])條(?=[^，。！？；…\n]{0,15}(?:洋裝|晚禮服|工作服))')
# 單條修正：(表名, id) -> 修正前的字串（套用全域替換之前）
OVERRIDES = {
    ('Content_zh-Hans', 22892765491597339): '黑色棋盤格鑲邊',  # Black Gingham Trim，原譯誤作「藍色」
    ('Content_zh-Hans', 22892765508374532): '蓋袖',            # Cap Sleeve，原譯「短袖」和 Short Sleeve 重複
    # 2.4.1 布料色名：依遊戲材質的實際顏色與顏色分類修正
    ('Content_zh-Hans', 25381225810800707): '駝色真絲',          # Camel Silk，原譯「煙灰色」和 Smoke Grey Silk 撞名
    ('Content_zh-Hans', 25381225810800644): '椰殼棕棉布',        # Coconut Cotton，實際是深棕
    ('Content_zh-Hans', 801922582822916): '天體印花棉布',        # Celeste Cotton，棕底金色太陽紋，不是藍色
    ('Content_zh-Hans', 67952236806245): '銅綠色真絲',           # Aged Copper Silk，實際是銅鏽的灰綠
    ('Content_zh-Hans', 20347480230051848): '極地藍亞麻',        # Arctic Linen，實際淺冰藍
    ('Content_zh-Hans', 20347480234246192): '極地灰藍毛呢',      # Arctic Wool，實際灰藍
    ('Content_zh-Hans', 20347480234246156): '蘭花粉真絲',        # Orchid Silk，實際粉紅（同 Orchid Pink Chiffon）
    ('Content_zh-Hans', 20347480234246181): '藕紫色天鵝絨',      # Mauve Velvet，原譯「淡紫灰」；統一 Mauve＝藕紫色
    ('Content_zh-Hans', 25381225814994975): '藕紫色鳥鳴天鵝絨',  # Mauve Birdsong Velvet，深酒紅底
    ('Content_zh-Hans', 25381225810800696): '晴空亮面真絲',      # Blushing Skies Shimmer Silk，實際藍底，沒有紅色
    ('Content_zh-Hans', 801922587017237): '晴空金銀絲',          # Blushing Skies Lurex（同系列，統一譯名）
    ('Content_zh-Hans', 25381225810800642): '午夜黑銀花卉棉布',  # Midnight and Silver Floral Cotton，黑底銀花
    ('Content_zh-Hans', 20347480234246158): '長春花藍真絲',      # Periwinkle Silk，統一 Periwinkle＝長春花藍
    ('Content_zh-Hans', 67952236806159): '炭灰棉布',             # Charcoal Cotton，統一 Charcoal＝炭灰
}
DOUBLED = re.compile(r'裙裙|洋裝裙|上身身|片片|鈕釦釦')


def fix(text, en='', key=None):
    orig = text
    text = OVERRIDES.get(key, text)
    for old, new in TERM_FIXES:
        text = text.replace(old, new)
    if re.search('洋裝|晚禮服|工作服', text):
        text = DRESS_MEASURE.sub(r'\1件', text)
    if '衣身' in text:
        for rx, rep in BODICE_RE:
            text = rx.sub(rep, text)
        text = text.replace('衣身', '上身')
    if '裙襬' in text and 'Skirt' in en:
        if text in SKIRT_EXACT:
            text = SKIRT_EXACT[text]
        else:
            for rx, rep in SKIRT_RE:
                text = rx.sub(rep, text)
    if 'Gingham' in en:
        text = text.replace('棋盤格', '格子')
    if text != orig and (DOUBLED.search(text) or not text.strip()):
        raise ValueError(f'用語修正產生可疑字串：{key} {text!r}')
    return text
