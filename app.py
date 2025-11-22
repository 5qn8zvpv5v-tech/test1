import streamlit as st
import pykakasi

# ==========================================
# 核心轉換邏輯 (不含任何爬蟲，速度最快)
# ==========================================

class LyricsConverter:
    def __init__(self):
        self.kks = pykakasi.kakasi()
        self.BASE_CODE = 0xAC00
        # 唱歌專用優化對照表
        self.KANA_MAP = {
            'あ': (11, 0), 'い': (11, 20), 'う': (11, 13), 'え': (11, 5), 'お': (11, 8),
            'か': (15, 0), 'き': (15, 20), 'く': (15, 13), 'け': (15, 5), 'こ': (15, 8),
            'さ': (9, 0),  'し': (9, 20),  'す': (9, 18),  'せ': (9, 5),  'そ': (9, 8),
            'た': (16, 0), 'ち': (14, 20), 'つ': (14, 18), 'て': (16, 5), 'と': (16, 8),
            'な': (2, 0),  'に': (2, 20),  'ぬ': (2, 13),  'ね': (2, 5),  'の': (2, 8),
            'は': (18, 0), 'ひ': (18, 20), 'ふ': (18, 13), 'へ': (18, 5), 'ほ': (18, 8),
            'ま': (6, 0),  'み': (6, 20),  'む': (6, 13),  'め': (6, 5),  'も': (6, 8),
            'や': (11, 2), 'ゆ': (11, 17), 'よ': (11, 12),
            'ら': (5, 0),  'り': (5, 20),  'る': (5, 13),  'れ': (5, 5),  'ろ': (5, 8),
            'わ': (11, 9), 'を': (11, 8),
            'が': (0, 0),  'ぎ': (0, 20),  'ぐ': (0, 13),  'げ': (0, 5),  'ご': (0, 8),
            'ざ': (12, 0), 'じ': (12, 20), 'ず': (12, 18), 'ぜ': (12, 5), 'ぞ': (12, 8),
            'だ': (3, 0),  'ぢ': (12, 20), 'づ': (12, 18), 'で': (3, 5),  'ど': (3, 8),
            'ば': (7, 0),  'び': (7, 20),  'ぶ': (7, 13),  'べ': (7, 5),  'ぼ': (7, 8),
            'ぱ': (17, 0), 'ぴ': (17, 20), 'ぷ': (17, 13), 'ぺ': (17, 5), 'ぽ': (17, 8),
            'きゃ':(15,2), 'きゅ':(15,17), 'きょ':(15,12),
            'しゃ':(9,2),  'しゅ':(9,17),  'しょ':(9,12),
            'ちゃ':(14,2), 'ちゅ':(14,17), 'ちょ':(14,12),
            'にゃ':(2,2),  'にゅ':(2,17),  'にょ':(2,12),
            'ひゃ':(18,2), 'ひゅ':(18,17), 'ひょ':(18,12),
            'みゃ':(6,2),  'みゅ':(6,17),  'みょ':(6,12),
            'りゃ':(5,2),  'りゅ':(5,17),  'りょ':(5,12),
            'ぎゃ':(0,2),  'ぎゅ':(0,17),  'ぎょ':(0,12),
            'じゃ':(12,2), 'じゅ':(12,17), 'じょ':(12,12),
            'びゃ':(7,2),  'びゅ':(7,17),  'びょ':(7,12),
            'ぴゃ':(17,2), 'ぴゅ':(17,17), 'ぴょ':(17,12),
        }

    def compose_hangul(self, cho, jung, jong=0):
        return chr(self.BASE_CODE + (cho * 588) + (jung * 28) + jong)

    def process_full_lyrics(self, raw_text):
        lines = raw_text.split('\n')
        processed_data = []
        for line in lines:
            if not line.strip(): 
                # 保留空行，讓段落更清楚
                processed_data.append({"original": "", "hangul": ""})
                continue
                
            line_result = self.kks.convert(line)
            hira_line = "".join([item['hira'] for item in line_result])
            hangul = self._hira_to_hangul(hira_line)
            processed_data.append({"original": line, "hangul": hangul})
        return processed_data

    def _hira_to_hangul(self, hira_text):
        output = []
        last_char = None 
        i = 0
        while i < len(hira_text):
            char = hira_text[i]
            if i + 1 < len(hira_text):
                pair = hira_text[i:i+2]
                if pair in self.KANA_MAP:
                    if last_char: output.append(self.compose_hangul(*last_char))
                    last_char = [self.KANA_MAP[pair][0], self.KANA_MAP[pair][1], 0]
                    i += 2
                    continue
            if char == 'ん':
                if last_char: last_char[2] = 4
                else: output.append("ㄴ")
                i += 1
                continue
            if char == 'っ':
                if last_char: last_char[2] = 19
                i += 1
                continue
            if char == 'ー':
                i += 1
                continue
            if char in self.KANA_MAP:
                if last_char: output.append(self.compose_hangul(*last_char))
                last_char = [self.KANA_MAP[char][0], self.KANA_MAP[char][1], 0]
            else:
                if last_char:
                    output.append(self.compose_hangul(*last_char))
                    last_char = None
                output.append(char)
            i += 1
        if last_char: output.append(self.compose_hangul(*last_char))
        return "".join(output)

# ==========================================
# 前端介面
# ==========================================

st.set_page_config(page_title="日文 -> 韓文拼音轉換器", layout="wide")
converter = LyricsConverter()

st.title("🇯🇵 日文歌詞 -> 🇰🇷 韓文拼音")
st.caption("把日文歌詞貼在下面，按下轉換，馬上開唱！")

# 左右分欄：左邊輸入，右邊顯示
col1, col2 = st.columns([1, 1])

with col1:
    raw_text = st.text_area("在此貼上日文歌詞 (含漢字沒問題)：", height=500, placeholder="例：\n残響散歌\n誰が袖に咲く幻花")
    btn_convert = st.button("🚀 開始轉換", type="primary", use_container_width=True)

with col2:
    if btn_convert and raw_text:
        results = converter.process_full_lyrics(raw_text)
        
        # 顯示結果
        st.success("轉換完成！")
        
        # 使用容器來裝歌詞，讓它可以捲動
        with st.container(height=500):
            for item in results:
                if item['original'] == "":
                    st.write("") # 空行
                else:
                    # CSS 樣式：原本日文小字灰色，韓文大字亮色
                    st.markdown(f"""
                    <div style="margin-bottom: 12px; border-bottom: 1px solid #333; padding-bottom: 5px;">
                        <div style="color: #888; font-size: 14px;">{item['original']}</div>
                        <div style="color: #00d4ff; font-size: 26px; font-weight: bold; letter-spacing: 1px;">{item['hangul']}</div>
                    </div>
                    """, unsafe_allow_html=True)
    elif btn_convert and not raw_text:
        st.warning("請先貼上歌詞喔！")
    else:
        st.info("👈 請在左邊貼上歌詞，然後按按鈕。")