import json
import os
import random
from datetime import date, timedelta
import streamlit as st

# ページ設定（スマホでも見やすいようにレイアウト）
st.set_page_config(page_title="英単語アプリ", page_icon="📚", layout="centered")

DATA_FILE = "vocab_data.json"

# 初期データ
DEFAULT_VOCABULARY = {
    "apple": "りんご",
    "banana": "バナナ",
    "cat": "ねこ",
    "dog": "いぬ",
    "elephant": "ぞう",
    "environment": "環境",
    "influence": "影響を与える",
    "improve": "改善する",
    "require": "必要とする",
    "solution": "解決策",
    "suggest": "提案する",
    "global": "地球規模の",
    "success": "成功",
    "economy": "経済"
}

RANK_TIERS = [
    {"level": 1, "icon": "🌱", "title": "ビギナー学習者", "color": "#8FBC8F", "min_total": 0, "min_streak": 0},
    {"level": 2, "icon": "🥉", "title": "ブロンズチャレンジャー", "color": "#CD7F32", "min_total": 3, "min_streak": 3},
    {"level": 3, "icon": "🥈", "title": "シルバーマスター", "color": "#C0C0C0", "min_total": 7, "min_streak": 5},
    {"level": 4, "icon": "🥇", "title": "ゴールドエキスパート", "color": "#FFD700", "min_total": 14, "min_streak": 7},
    {"level": 5, "icon": "💎", "title": "プラチナプロフェッサー", "color": "#00CED1", "min_total": 30, "min_streak": 14},
    {"level": 6, "icon": "👑", "title": "レジェンド・ポリグロット", "color": "#FF69B4", "min_total": 60, "min_streak": 30},
]

# セッション状態の初期化
if "vocabulary" not in st.session_state:
    st.session_state.vocabulary = dict(DEFAULT_VOCABULARY)
if "stamped_dates" not in st.session_state:
    st.session_state.stamped_dates = []
if "stats_total_answered" not in st.session_state:
    st.session_state.stats_total_answered = 0
if "stats_total_correct" not in st.session_state:
    st.session_state.stats_total_correct = 0
if "quiz_state" not in st.session_state:
    st.session_state.quiz_state = None  # None, "playing", "result"

def get_current_streak():
    dates = st.session_state.stamped_dates
    if not dates:
        return 0
    stamped_set = set(dates)
    today = date.today()
    if today.isoformat() in stamped_set:
        check_day = today
    elif (today - timedelta(days=1)).isoformat() in stamped_set:
        check_day = today - timedelta(days=1)
    else:
        return 0

    streak = 0
    while check_day.isoformat() in stamped_set:
        streak += 1
        check_day -= timedelta(days=1)
    return streak

def get_current_rank_info():
    total_days = len(st.session_state.stamped_dates)
    streak = get_current_streak()
    current_tier = RANK_TIERS[0]
    next_tier = None

    for tier in RANK_TIERS:
        if total_days >= tier["min_total"] or streak >= tier["min_streak"]:
            current_tier = tier
        else:
            if next_tier is None:
                next_tier = tier
    return current_tier, next_tier, total_days, streak

# ── メイン画面 ──
st.title("📚 スマホ対応 英単語アプリ")

cur_tier, next_tier, total_days, streak = get_current_rank_info()

# ランク・スタンプカード表示
st.markdown(f"""
<div style="background-color: #1C1C24; padding: 12px; border-radius: 8px; border: 1px solid #333; margin-bottom: 15px;">
    <h4 style="margin: 0; color: {cur_tier['color']};">Rank {cur_tier['level']}：{cur_tier['icon']} {cur_tier['title']}</h4>
    <p style="margin: 5px 0 0 0; font-size: 14px; color: #00D76F;">連続学習: {streak}日 ｜ 累計スタンプ: {total_days}日</p>
</div>
""", unsafe_allow_html=True)

# メニュー選択
menu = st.sidebar.selectbox("メニューを選んでね", ["ホーム（メイン）", "クイズ（英語→意味）", "単語の追加", "登録単語一覧", "成績・スタッツ"])

if menu == "ホーム（メイン）":
    st.subheader("💡 本日の学習")
    if st.button("今日のスタンプを押す（学習完了）", use_container_width=True):
        today_str = date.today().isoformat()
        if today_str not in st.session_state.stamped_dates:
            st.session_state.stamped_dates.append(today_str)
            st.session_state.stamped_dates.sort()
            st.success("★ 本日のスタンプを獲得しました！")
            st.rerun()
        else:
            st.info("本日のスタンプはすでに獲得済みです！")

elif menu == "クイズ（英語→意味）":
    st.subheader("📝 4択クイズ（英語 → 意味）")
    vocab = st.session_state.vocabulary
    
    if len(vocab) < 4:
        st.warning("クイズを始めるには、単語が4つ以上必要です。（「単語の追加」から追加してください）")
    else:
        if st.session_state.quiz_state is None:
            if st.button("クイズスタート！"):
                words = list(vocab.keys())
                random.shuffle(words)
                st.session_state.quiz_words = words[:5]  # 5問テスト
                st.session_state.quiz_index = 0
                st.session_state.quiz_score = 0
                st.session_state.quiz_state = "playing"
                st.rerun()
        
        elif st.session_state.quiz_state == "playing":
            words = st.session_state.quiz_words
            idx = st.session_state.quiz_index
            
            if idx < len(words):
                current_word = words[idx]
                correct_meaning = vocab[current_word]
                
                st.write(f"**第 {idx + 1} 問 / 全 {len(words)} 問**")
                st.markdown(f"### 🔤 {current_word.upper()}")
                
                # 選択肢の作成
                other_meanings = [v for k, v in vocab.items() if v != correct_meaning]
                choices = random.sample(other_meanings, min(3, len(other_meanings)))
                choices.append(correct_meaning)
                random.shuffle(choices)
                
                for choice in choices:
                    if st.button(choice, use_container_width=True):
                        st.session_state.stats_total_answered += 1
                        if choice == correct_meaning:
                            st.success("正解です！ 🎉")
                            st.session_state.quiz_score += 1
                            st.session_state.stats_total_correct += 1
                        else:
                            st.error(f"不正解... 正解は「{correct_meaning}」でした。")
                        
                        st.session_state.quiz_index += 1
                        st.rerun()
            else:
                st.session_state.quiz_state = "result"
                st.rerun()
                
        elif st.session_state.quiz_state == "result":
            st.success("クイズ終了！お疲れ様でした！")
            st.write(f"**スコア: {st.session_state.quiz_score} / {len(st.session_state.quiz_words)} 問正解**")
            
            # スタンプ自動付与
            today_str = date.today().isoformat()
            if today_str not in st.session_state.stamped_dates:
                st.session_state.stamped_dates.append(today_str)
                st.session_state.stamped_dates.sort()
                st.balloons()
            
            if st.button("ホームに戻る"):
                st.session_state.quiz_state = None
                st.rerun()

elif menu == "単語の追加":
    st.subheader("➕ 新しい単語の追加")
    new_eng = st.text_input("英語").strip().lower()
    new_jp = st.text_input("意味").strip()
    
    if st.button("追加する"):
        if new_eng and new_jp:
            st.session_state.vocabulary[new_eng] = new_jp
            st.success(f"「{new_eng} : {new_jp}」を追加しました！")
        else:
            st.error("英語と意味の両方を入力してください。")

elif menu == "登録単語一覧":
    st.subheader("📖 登録単語一覧")
    for eng, jp in sorted(st.session_state.vocabulary.items()):
        col1, col2 = st.columns([3, 1])
        col1.write(f"**{eng}** : {jp}")
        if col2.button("削除", key=f"del_{eng}"):
            del st.session_state.vocabulary[eng]
            st.rerun()

elif menu == "成績・スタッツ":
    st.subheader("📊 成績・スタッツ")
    total = st.session_state.stats_total_answered
    correct = st.session_state.stats_total_correct
    acc = (correct / total * 100) if total > 0 else 0.0
    
    st.write(f"総解答回数: **{total} 回**")
    st.write(f"累計正解数: **{correct} 回**")
    st.write(f"正答率: **{acc:.1f} %**")