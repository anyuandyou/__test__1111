import streamlit as st
import pandas as pd

# 設定頁面資訊
st.set_page_config(
    page_title="江子翠 2 小時拉麵探險地圖",
    page_icon="🍜",
    layout="wide"
)

# --- 自訂專屬色彩樣式 (字體 #11173B / 橘色系 #C36924, #E8904C) ---
st.markdown(
    """
    <style>
    /* 全局字體顏色：#11173B */
    .stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp span, .stApp label, .stApp div {
        color: #11173B;
    }

    /* 主畫面整體背景：#EEEDBD 到 #EEEDBD 淺黃漸層 */
    .stApp {
        background: linear-gradient(135deg, #EEEDBD 0%, #EEEDBD 100%);
    }

    /* 頂部 Header 融入背景 */
    header[data-testid="stHeader"] {
        background-color: rgba(232, 144, 76, 0.85);
    }

    /* 左側邊欄背景：#E8904C 橘色 */
    section[data-testid="stSidebar"] {
        background-color: #E8904C;
        border-right: 2px solid #E8904C;
    }
    section[data-testid="stSidebar"] * {
        color: #11173B !important;
    }
    /* 側邊欄多選下拉框背景提亮，確保 #11173B 字體清晰 */
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: rgba(255, 250, 244, 0.92) !important;
        border-color: #11173B !important;
    }

    /* 店家卡片背景：高不透明度暖白底，讓 #11173B 字體閱讀清晰 */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: rgba(255, 250, 244, 0.94);
        border: 2px solid #C36924 !important;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(17, 23, 59, 0.14);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    div[data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(17, 23, 59, 0.22);
    }

    /* 數據指標 (Metric) 卡片美化 */
    div[data-testid="stMetric"] {
        background-color: rgba(255, 250, 244, 0.94);
        padding: 12px 16px;
        border-radius: 10px;
        border-left: 5px solid #11173B;
        box-shadow: 0 3px 8px rgba(17, 23, 59, 0.12);
    }

    /* 主按鈕（隨機抽選）：深藍 #11173B 底配暖橘亮字，與橘背景形成視覺焦點 */
    button[kind="primary"] {
        background-color: #11173B !important;
        border: 1.5px solid #11173B !important;
        border-radius: 8px !important;
        font-weight: bold !important;
        box-shadow: 0 3px 8px rgba(17, 23, 59, 0.25);
    }
    button[kind="primary"] * {
        color: #FFE0B2 !important;
    }
    button[kind="primary"]:hover {
        background-color: #1E2761 !important;
    }

    /* Google 地圖連結按鈕 */
    a[data-testid="stBaseButton-secondary"] {
        background-color: #E8904C !important;
        color: #11173B !important;
        border: 1.5px solid #11173B !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
    }
    a[data-testid="stBaseButton-secondary"] * {
        color: #11173B !important;
    }
    a[data-testid="stBaseButton-secondary"]:hover {
        background-color: #C36924 !important;
    }

    /* 標籤徽章 (Inline code) */
    code {
        background-color: rgba(232, 144, 76, 0.35) !important;
        color: #11173B !important;
        border: 1px solid #C36924;
        border-radius: 6px;
        padding: 1px 5px;
        font-weight: 700;
    }

    /* 分頁標籤 (Tabs) 底線與文字 */
    button[data-baseweb="tab"] * {
        color: #11173B !important;
        font-weight: 600;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        border-bottom: 3px solid #11173B !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] * {
        font-weight: 800 !important;
    }

    /* 隨機抽選成功提示框背景提亮 */
    div[data-testid="stAlert"] {
        background-color: rgba(255, 250, 244, 0.95) !important;
        border: 1.5px solid #11173B !important;
        border-radius: 10px;
    }

    @media (max-width: 768px) {
        /* 縮小卡片標題 (h3) 內所有行內標籤，並允許換行、不被外層裁切 */
        div[data-testid="stVerticalBlockBorderWrapper"] h3,
        div[data-testid="stVerticalBlockBorderWrapper"] h3 * {
            overflow: visible !important;
            max-width: 100% !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] h3 code {
            font-size: 11px !important;       /* 想更小可改 10px */
            padding: 1px 4px !important;         /* 縮小左右內距 */
            line-height: 1.25 !important;
            white-space: nowrap !important;      /* 單一標籤不拆字 */
            display: inline-block !important;
            margin-top: 2px !important;
            margin-bottom: 2px !important;
        }

        /* 讓標題行高夠寬，標籤換行時上下不會黏在一起或被切到 */
        div[data-testid="stVerticalBlockBorderWrapper"] h3 {
            font-size: 1.15rem !important;
            line-height: 1.65 !important;
            white-space: normal !important;
        }

        /* 讓卡片內的 st.columns 正常堆疊，不強制撐破寬度 */
        div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
            gap: 8px !important;
        }
        div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="column"] {
            min-width: 0 !important;
            flex: 1 1 100% !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True
)

# 建立拉麵資料庫（Google 評論 3.0 星以上，且從江子翠出發 2 小時 / 120 分鐘內可達）
@st.cache_data
def load_data():
    data = [
        # --- 40 分鐘內：雙北生活圈 ---
        {
            "店名": "春㐂拉麵職人",
            "區域": "新北板橋",
            "鄰近站點": "江子翠站",
            "湯頭派系": "豚骨 / 醬油",
            "Google評分": 4.4,
            "大眾運輸時間(分)": 8,
            "機車時間(分)": 4,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:00, 17:00–21:00",
            "推薦亮點": "江子翠在地人氣店，爆量叉燒與濃厚久留米泡系豚骨湯頭，內用可免費續麵。",
            "地址": "新北市板橋區雙十路二段",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=春㐂拉麵職人"
        },
        {
            "店名": "双豚ラーメン (双豚拉麵)",
            "區域": "新北板橋",
            "鄰近站點": "新埔站 / 新埔民生站",
            "湯頭派系": "醬油 / 濃厚豚骨",
            "Google評分": 4.4,
            "大眾運輸時間(分)": 12,
            "機車時間(分)": 6,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "17:00–21:00（部分時段含午餐）",
            "推薦亮點": "師承鷹流體系，瀑布般擺滿整碗的粉嫩叉燒，湯頭極度濃厚，可免費加麵。",
            "地址": "新北市板橋區民生路三段193號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=双豚ラーメン"
        },
        {
            "店名": "懸日拉麵",
            "區域": "新北板橋",
            "鄰近站點": "板橋站 / 府中站",
            "湯頭派系": "雞白湯 / 水果系煮干",
            "Google評分": 4.2,
            "大眾運輸時間(分)": 15,
            "機車時間(分)": 10,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:00, 17:00–21:00",
            "推薦亮點": "獨特水果系拉麵（檸·雞白湯、柚·煮干），搭配舒肥雞與嫩鴨胸，可免費續麵一球。",
            "地址": "新北市板橋區文化路一段31號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=懸日拉麵"
        },
        {
            "店名": "好呷拉麵 (板橋三民店)",
            "區域": "新北板橋",
            "鄰近站點": "江子翠 / 埔墘生活圈",
            "湯頭派系": "豚骨 / 雞白湯",
            "Google評分": 4.4,
            "大眾運輸時間(分)": 25,
            "機車時間(分)": 8,
            "交通方式": ["機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:30, 17:00–21:30",
            "推薦亮點": "高 CP 值代表，內用享麵條無限續加及傳統鹽滷豆花甜點吃到飽。",
            "地址": "新北市板橋區三民路二段203-3號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=好呷拉麵+板橋三民店"
        },
        {
            "店名": "樂麵屋 (板橋環球店)",
            "區域": "新北板橋",
            "鄰近站點": "板橋站",
            "湯頭派系": "豚骨",
            "Google評分": 4.2,
            "大眾運輸時間(分)": 10,
            "機車時間(分)": 8,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:00–21:30（百貨營業時間）",
            "推薦亮點": "板橋車站 B1 交通極便利，湯頭濃淡與麵條軟硬全客製化，可無限免費續細麵。",
            "地址": "新北市板橋區縣民大道二段7號B1",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=樂麵屋+板橋環球店"
        },
        {
            "店名": "三田製麵所 (板橋環球店)",
            "區域": "新北板橋",
            "鄰近站點": "板橋站",
            "湯頭派系": "魚介豚骨 / 沾麵",
            "Google評分": 3.8,
            "大眾運輸時間(分)": 10,
            "機車時間(分)": 8,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:00–21:30（百貨營業時間）",
            "推薦亮點": "沾麵並盛、中盛、大盛均一價（免費升級大碗），粗麵口感紮實且板橋站直達免吹風。",
            "地址": "新北市板橋區縣民大道二段7號B1",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=三田製麵所+板橋環球店"
        },
        {
            "店名": "辰拉麵",
            "區域": "新北永和",
            "鄰近站點": "頂溪站",
            "湯頭派系": "豚骨 / 鹽味雞湯",
            "Google評分": 4.8,
            "大眾運輸時間(分)": 28,
            "機車時間(分)": 16,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "17:00–20:30",
            "推薦亮點": "永和超人氣排隊神店，濃厚豚骨與炙燒叉燒飯必點，可免費加麵，老闆夫婦服務極具熱情。",
            "地址": "新北市永和區文化路110號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=辰拉麵+永和"
        },
        {
            "店名": "長生塩人 (永和店)",
            "區域": "新北永和",
            "鄰近站點": "永安市場站",
            "湯頭派系": "鹽味清湯 / 醬油",
            "Google評分": 4.3,
            "大眾運輸時間(分)": 32,
            "機車時間(分)": 18,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": False,
            "宵夜營業": True,
            "營業時段備註": "17:00–01:00（深夜營業）",
            "推薦亮點": "深夜食堂首選，清澈鮮甜的鹽味湯頭搭配炙燒舒肥叉燒，價格親民（加麵需額外加購）。",
            "地址": "新北市永和區中正路",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=長生塩人+永和"
        },
        {
            "店名": "鳥人拉麵 (西門店)",
            "區域": "台北萬華",
            "鄰近站點": "西門站",
            "湯頭派系": "雞白湯",
            "Google評分": 4.0,
            "大眾運輸時間(分)": 14,
            "機車時間(分)": 12,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": False,
            "宵夜營業": True,
            "營業時段備註": "週五六營業至 04:00，平日至 22:00",
            "推薦亮點": "來自紐約的濃厚雞白湯拉麵，板南線直達西門站，週末夜貓族宵夜好去處。",
            "地址": "台北市萬華區中華路一段108號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=鳥人拉麵+西門店"
        },
        {
            "店名": "吉天元拉麵 (西門店)",
            "區域": "台北萬華",
            "鄰近站點": "西門站",
            "湯頭派系": "雞白湯",
            "Google評分": 3.9,
            "大眾運輸時間(分)": 16,
            "機車時間(分)": 13,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "12:00–15:00, 17:00–21:00",
            "推薦亮點": "西門萬年大樓地下室名店，主打濃郁雞白湯與特製叉燒，內用可免費加麵一次。",
            "地址": "台北市萬華區西寧南路70號B1",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=吉天元拉麵+西門"
        },
        {
            "店名": "屯京拉麵 (凱撒店)",
            "區域": "台北中正",
            "鄰近站點": "台北車站",
            "湯頭派系": "東京豚骨",
            "Google評分": 3.9,
            "大眾運輸時間(分)": 18,
            "機車時間(分)": 16,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:00–21:30",
            "推薦亮點": "台北車站旁交通極方便，點餐時可免費升級大碗麵量，手揉中粗捲麵口感極佳。",
            "地址": "台北市中正區忠孝西路一段38號B1",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=屯京拉麵+凱撒店"
        },
        {
            "店名": "山嵐拉麵 (古亭店)",
            "區域": "台北大安",
            "鄰近站點": "古亭站",
            "湯頭派系": "背脂豚骨",
            "Google評分": 4.3,
            "大眾運輸時間(分)": 25,
            "機車時間(分)": 18,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": False,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:30, 17:15–20:45",
            "推薦亮點": "來自北海道札幌的台灣總店，白湯背脂豚骨香濃順口，可選海味或赤湯。",
            "地址": "台北市大安區杭州南路二段75號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=山嵐拉麵+古亭店"
        },
        {
            "店名": "辣麻味噌拉麵 鬼金棒 (中山店)",
            "區域": "台北中山",
            "鄰近站點": "中山站 / 台北車站",
            "湯頭派系": "辣麻味噌",
            "Google評分": 4.1,
            "大眾運輸時間(分)": 24,
            "機車時間(分)": 20,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": False,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:00, 17:00–20:30",
            "推薦亮點": "台北排隊名店，可自選麻度與辣度，大塊軟嫩角煮叉燒與炒豆芽是靈魂。",
            "地址": "台北市中山區中山北路一段94號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=鬼金棒+中山店"
        },
        {
            "店名": "麵屋千雲",
            "區域": "台北中山",
            "鄰近站點": "中山站",
            "湯頭派系": "雞白湯 / 魚介雞白湯",
            "Google評分": 4.4,
            "大眾運輸時間(分)": 28,
            "機車時間(分)": 22,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": False,
            "宵夜營業": True,
            "營業時段備註": "12:00–15:30, 17:00–03:00（凌晨營業）",
            "推薦亮點": "營業至凌晨 3 點的宵夜救星，濃郁雞白湯搭配雞肉丸、柚子胡椒與煎餃。",
            "地址": "台北市中山區林森北路105-1號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=麵屋千雲"
        },
        {
            "店名": "隱家拉麵 (赤峰店)",
            "區域": "台北大同",
            "鄰近站點": "中山站 / 雙連站",
            "湯頭派系": "豚骨醬油 / 黃金雞湯",
            "Google評分": 4.3,
            "大眾運輸時間(分)": 26,
            "機車時間(分)": 22,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:00, 16:30–22:00",
            "推薦亮點": "點餐時可免費加大麵量，必點豪華叉燒拼盤（舒肥雞、舒肥豬、炙燒雞腿）。",
            "地址": "台北市大同區南京西路25巷28號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=隱家拉麵+赤峰店"
        },
        {
            "店名": "鷹流東京醬油拉麵 蘭丸 (中山店)",
            "區域": "台北大同",
            "鄰近站點": "中山站",
            "湯頭派系": "醬油清湯 / 背脂醬油",
            "Google評分": 3.8,
            "大眾運輸時間(分)": 25,
            "機車時間(分)": 21,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:00, 17:00–21:30",
            "推薦亮點": "內用可無限免費加麵，招牌清湯醬油與叉燒肉山視覺衝擊力十足。",
            "地址": "台北市大同區南京西路18巷6-3號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=鷹流東京醬油拉麵+蘭丸+中山"
        },
        {
            "店名": "一蘭拉麵 (台北本店)",
            "區域": "台北信義",
            "鄰近站點": "象山站 / 市政府站",
            "湯頭派系": "天然豚骨",
            "Google評分": 3.8,
            "大眾運輸時間(分)": 35,
            "機車時間(分)": 30,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": False,
            "宵夜營業": True,
            "營業時段備註": "24 小時營業",
            "推薦亮點": "24 小時全天候營業，隨時想吃都能衝，經典味集中座位與秘製赤紅醬汁。",
            "地址": "台北市信義區松仁路97號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=一蘭拉麵+台北本店"
        },
        {
            "店名": "五之神製作所",
            "區域": "台北信義",
            "鄰近站點": "市政府站",
            "湯頭派系": "濃厚蝦湯 / 沾麵",
            "Google評分": 4.3,
            "大眾運輸時間(分)": 28,
            "機車時間(分)": 30,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": False,
            "宵夜營業": False,
            "營業時段備註": "11:30–15:00, 17:00–21:00（假日全天）",
            "推薦亮點": "板南線一線直達！超濃郁豚骨蝦湯沾麵，Q 彈粗麵條吸附滿滿海味。",
            "地址": "台北市信義區忠孝東路四段553巷6弄6號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=五之神製作所"
        },

        # --- 40～120 分鐘：新北外圍 / 基隆 / 桃園 / 新竹 / 宜蘭跨區名店 ---
        {
            "店名": "雞白湯拉麵 鶏吉君",
            "區域": "台北內湖",
            "鄰近站點": "西湖站",
            "湯頭派系": "濃厚雞白湯",
            "Google評分": 4.4,
            "大眾運輸時間(分)": 45,
            "機車時間(分)": 35,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": False,
            "宵夜營業": False,
            "營業時段備註": "17:30–21:00",
            "推薦亮點": "台北超濃郁「特濃鶏吉君」代表，膠質滿滿的雞白湯搭配舒肥雞叉燒。",
            "地址": "台北市內湖區環山路一段33號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=鶏吉君"
        },
        {
            "店名": "道樂屋台 (士林本店)",
            "區域": "台北士林",
            "鄰近站點": "劍潭站 / 士林站",
            "湯頭派系": "博多豚骨",
            "Google評分": 4.2,
            "大眾運輸時間(分)": 42,
            "機車時間(分)": 32,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "17:00–23:00",
            "推薦亮點": "道地日本屋台攤車氛圍，博多豚骨湯頭香濃順口，內用可免費加麵一次。",
            "地址": "台北市士林區基河路112號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=道樂屋台+士林"
        },
        {
            "店名": "麵屋宣",
            "區域": "基隆仁愛",
            "鄰近站點": "基隆火車站 / 廟口夜市",
            "湯頭派系": "醬油清湯 / 雞白湯",
            "Google評分": 4.5,
            "大眾運輸時間(分)": 65,
            "機車時間(分)": 55,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": False,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:00, 17:00–20:30",
            "推薦亮點": "基隆高評價排隊拉麵，湯頭層次細膩，吃完還能順遊基隆廟口夜市。",
            "地址": "基隆市仁愛區孝三路",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=麵屋宣+基隆"
        },
        {
            "店名": "豚戈屋台拉麵",
            "區域": "桃園桃園區",
            "鄰近站點": "桃園藝文特區",
            "湯頭派系": "濃厚豚骨 / 矢壯拉麵",
            "Google評分": 4.5,
            "大眾運輸時間(分)": 65,
            "機車時間(分)": 45,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:00, 17:30–21:00",
            "推薦亮點": "從攤車起家的桃園超人氣名店，濃郁豚骨湯頭與炙燒叉燒極具水準，可免費續麵。",
            "地址": "桃園市桃園區國際路一段98巷52號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=豚戈屋台拉麵"
        },
        {
            "店名": "山禾堂拉麵 (中壢店)",
            "區域": "桃園中壢",
            "鄰近站點": "中壢火車站商圈",
            "湯頭派系": "博多豚骨",
            "Google評分": 4.3,
            "大眾運輸時間(分)": 75,
            "機車時間(分)": 60,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:00–14:30, 17:30–21:30",
            "推薦亮點": "大份量拉麵吃到飽話題名店，無限續麵與豐富配料，適合大胃王遠征。",
            "地址": "桃園市中壢區長江路136號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=山禾堂拉麵+中壢"
        },
        {
            "店名": "樂山溫泉拉麵 (礁溪公園店)",
            "區域": "宜蘭礁溪",
            "鄰近站點": "礁溪火車站 / 礁溪轉運站",
            "湯頭派系": "豚骨 / 醬油 / 味噌",
            "Google評分": 4.0,
            "大眾運輸時間(分)": 85,
            "機車時間(分)": 80,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": False,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:30, 17:00–21:00",
            "推薦亮點": "客運或北宜跑山 1.5 小時即達！可一邊泡溫泉足湯一邊吃拉麵的特色體驗。",
            "地址": "宜蘭縣礁溪鄉公園路20號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=樂山溫泉拉麵+礁溪"
        },
        {
            "店名": "麵屋浩",
            "區域": "新竹東區",
            "鄰近站點": "新竹火車站 / 北門街",
            "湯頭派系": "清湯醬油 / 濃厚豚骨",
            "Google評分": 4.4,
            "大眾運輸時間(分)": 95,
            "機車時間(分)": 110,
            "交通方式": ["捷運/大眾運輸", "機車"],
            "免費加麵": True,
            "宵夜營業": False,
            "營業時段備註": "11:30–14:00, 17:30–20:30",
            "推薦亮點": "板橋搭台鐵自強號約 1 小時直達新竹！新竹排隊名店，叉燒軟嫩且可免費加麵。",
            "地址": "新竹市北區北門街87號",
            "Map連結": "https://www.google.com/maps/search/?api=1&query=麵屋浩+新竹"
        }
    ]
    return pd.DataFrame(data)

df = load_data()

# --- 側邊欄篩選條件 ---
st.sidebar.header("🛵 交通與口味篩選")
st.sidebar.markdown("**起點**：新北市板橋區（捷運江子翠站）")

transport_mode = st.sidebar.radio(
    "選擇交通工具",
    options=["全部", "捷運/大眾運輸", "機車"],
    index=0
)

max_time = st.sidebar.slider(
    "最大單程交通時間（分鐘）",
    min_value=5,
    max_value=120,
    value=120,
    step=5,
    help="最高 120 分鐘（2 小時），涵蓋雙北、基隆、桃園、新竹與宜蘭礁溪"
)
st.sidebar.caption(f"⏱️ 目前設定上限：**{max_time} 分鐘**（約 {max_time / 60:.1f} 小時）")

min_rating = st.sidebar.slider(
    "最低 Google 評論星級",
    min_value=3.0,
    max_value=5.0,
    value=3.0,
    step=0.1
)

st.sidebar.divider()
st.sidebar.subheader("🏷️ 特色需求標籤")

only_free_noodles = st.sidebar.toggle("🍜 可免費加麵 / 加大", value=False)
only_late_night = st.sidebar.toggle("🌙 宵夜時段營業 (23:00 後)", value=False)

st.sidebar.divider()

all_styles = sorted(list(set(df["湯頭派系"])))
selected_styles = st.sidebar.multiselect(
    "湯頭派系篩選（留空表示全選）",
    options=all_styles,
    default=[]
)

all_areas = sorted(list(set(df["區域"])))
selected_areas = st.sidebar.multiselect(
    "地區篩選（留空表示全選）",
    options=all_areas,
    default=[]
)

# --- 資料過濾邏輯 ---
filtered_df = df[df["Google評分"] >= min_rating].copy()

if transport_mode == "捷運/大眾運輸":
    filtered_df = filtered_df[
        (filtered_df["交通方式"].apply(lambda x: "捷運/大眾運輸" in x)) &
        (filtered_df["大眾運輸時間(分)"] <= max_time)
    ]
elif transport_mode == "機車":
    filtered_df = filtered_df[
        (filtered_df["交通方式"].apply(lambda x: "機車" in x)) &
        (filtered_df["機車時間(分)"] <= max_time)
    ]
else:
    filtered_df = filtered_df[
        (filtered_df["大眾運輸時間(分)"] <= max_time) | 
        (filtered_df["機車時間(分)"] <= max_time)
    ]

if only_free_noodles:
    filtered_df = filtered_df[filtered_df["免費加麵"] == True]

if only_late_night:
    filtered_df = filtered_df[filtered_df["宵夜營業"] == True]

if selected_styles:
    filtered_df = filtered_df[filtered_df["湯頭派系"].isin(selected_styles)]

if selected_areas:
    filtered_df = filtered_df[filtered_df["區域"].isin(selected_areas)]

# --- 主畫面呈現 ---
st.title("🍜 江子翠出發！3 星以上拉麵清單")
st.caption("交通圈擴大至 120 分鐘（涵蓋雙北、基隆、桃園、新竹與宜蘭礁溪），支援捷運/大眾運輸與機車時間篩選。")

# 數據指標卡
col1, col2, col3, col4 = st.columns(4)
col1.metric("符合條件店家", f"{len(filtered_df)} 間")
if not filtered_df.empty:
    col2.metric("平均 Google 評分", f"⭐ {filtered_df['Google評分'].mean():.2f}")
    col3.metric("可免費加麵店數", f"🍜 {filtered_df['免費加麵'].sum()} 間")
    col4.metric("宵夜營業店數", f"🌙 {filtered_df['宵夜營業'].sum()} 間")

st.divider()

# 選擇困難症救星：隨機抽一間
if not filtered_df.empty:
    if st.button("🎲 選擇困難？幫我從清單抽一間！", type="primary"):
        pick = filtered_df.sample(1).iloc[0]
        tags = []
        if pick["免費加麵"]:
            tags.append("🍜 可免費加麵")
        if pick["宵夜營業"]:
            tags.append("🌙 宵夜營業")
        tag_str = " ｜ ".join(tags) if tags else "無特殊標籤"
        
        st.success(
            f"🎉 今天就吃 **{pick['店名']}**（⭐ {pick['Google評分']}）！\n\n"
            f"- **區域 / 站點**：{pick['區域']}（{pick['鄰近站點']}）\n"
            f"- **特色標籤**：{tag_str}\n"
            f"- **預估交通**：🚇 大眾運輸約 {pick['大眾運輸時間(分)']} 分鐘 ｜ 🛵 機車約 {pick['機車時間(分)']} 分鐘\n"
            f"- **推薦亮點**：{pick['推薦亮點']}\n"
            f"- 👉 [開啟 Google 地圖導航]({pick['Map連結']})"
        )

# 顯示模式切換
tab1, tab2 = st.tabs(["📋 店家詳細卡片", "📊 總覽比較表格"])

with tab1:
    if filtered_df.empty:
        st.warning("沒有符合目前篩選條件的拉麵店，試著關閉部分標籤或放寬交通時間吧！")
    else:
        for _, row in filtered_df.iterrows():
            with st.container(border=True):
                c1, c2 = st.columns([3, 1])
                with c1:
                    # 組合特色徽章
                    badges = [f"`⭐ {row['Google評分']}`"]
                    if row["免費加麵"]:
                        badges.append("`🍜 免費加麵`")
                    if row["宵夜營業"]:
                        badges.append("`🌙 宵夜營業`")
                    
                    st.subheader(row["店名"])
                    st.markdown(" ".join(badges))
                    st.markdown(f"**湯頭派系**：{row['湯頭派系']} ｜ **區域**：{row['區域']}（{row['鄰近站點']}）")
                    st.write(row["推薦亮點"])
                    st.caption(f"🕒 參考時段：{row['營業時段備註']} ｜ 📍 {row['地址']}")
                with c2:
                    st.markdown(f"🚇 **大眾運輸**：約 `{row['大眾運輸時間(分)']}` 分")
                    st.markdown(f"🛵 **機車**：約 `{row['機車時間(分)']}` 分")
                    st.link_button("🗺️ Google 地圖", row["Map連結"], use_container_width=True)

with tab2:
    if not filtered_df.empty:
        display_df = filtered_df[[
            "店名", "Google評分", "免費加麵", "宵夜營業", "區域", "鄰近站點", "湯頭派系", "大眾運輸時間(分)", "機車時間(分)", "營業時段備註", "Map連結"
        ]]
        st.dataframe(
            display_df,
            column_config={
                "Google評分": st.column_config.NumberColumn("Google 評分", format="⭐ %.1f"),
                "免費加麵": st.column_config.CheckboxColumn("🍜 免費加麵"),
                "宵夜營業": st.column_config.CheckboxColumn("🌙 宵夜營業"),
                "Map連結": st.column_config.LinkColumn("地圖導航", display_text="開啟地圖")
            },
            hide_index=True,
            use_container_width=True
        )