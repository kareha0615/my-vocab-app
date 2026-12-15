import json
import os
import random
from datetime import date, timedelta
import streamlit as st

# ページ設定
st.set_page_config(page_title="英単語アプリ", page_icon="📚", layout="centered")

DATA_FILE = "vocab_data.json"

# 初期データの単語帳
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

# 称号・ランク定義
RANK_TIERS = [
    {"level": 1, "icon": "🌱", "title": "ビギナー学習者", "color": "#8FBC8F", "min_total": 0, "min_streak": 0},
    {"level": 2, "icon": "🥉", "title": "ブロンズチャレンジャー", "color": "#CD7F32", "min_total": 3, "min_streak": 3},
    {"level": 3, "icon": "🥈", "title": "シルバーマスター", "color": "#C0C0C0", "min_total": 7, "min_streak": 5},
    {"level": 4, "icon": "🥇", "title": "ゴールドエキスパート", "color": "#FFD700", "min_total": 14, "min_streak": 7},
    {"level": 5, "icon": "💎", "title": "プラチナプロフェッサー", "color": "#00CED1", "min_total": 30, "min_streak": 14},
    {"level": 6, "icon": "👑", "title": "レジェンド・ポリグロット", "color": "#FF69B4", "min_total": 60, "min_streak": 30},
]

# 豆知識・スラングデータベース
SLANG_TRIVIA_DB = [
    {
        "required_level": 1,
        "title": "Piece of cake",
        "meaning": "「朝飯前」「楽勝だよ！」",
        "desc": "直訳すると「ケーキのひと切れ」ですが、すごく簡単で余裕なことを表します。",
        "example": "English test? Piece of cake!"
    },
    {
        "required_level": 1,
        "title": "Chill out",
        "meaning": "「落ち着いて」「まったりする」",
        "desc": "日本語の「チルする」の語源。焦っている人をなだめたり、のんびり過ごす時に使います。",
        "example": "Hey, chill out. Everything will be fine."
    },
    {
        "required_level": 1,
        "title": "Couch potato",
        "meaning": "「ソファでゴロゴロしている人」",
        "desc": "ソファに座ってポテチを食べながらテレビばかり見ている人をユーモラスに表す言葉です。",
        "example": "I was a total couch potato all weekend."
    },
    {
        "required_level": 1,
        "title": "Binge-watch",
        "meaning": "「（ドラマなどを）イッキ見する」",
        "desc": "お気に入りの海外ドラマやアニメを、何話も続けて観てしまう時に使います。",
        "example": "I binge-watched the whole season in one night."
    },
    {
        "required_level": 1,
        "title": "Spill the tea",
        "meaning": "「ゴシップを暴露する」「裏話を教えて」",
        "desc": "「お茶をこぼす」から転じて、最新のウワサや秘密を教えてもらう時の定番スラングです。",
        "example": "Come on, spill the tea! What happened?"
    },
    {
        "required_level": 2,
        "title": "No brainer",
        "meaning": "「考えるまでもないこと」「当然の選択」",
        "desc": "脳（brain）を使わなくても即決できるくらい明らかな正解・選択を指します。",
        "example": "Taking that free trip was a total no brainer."
    },
    {
        "required_level": 2,
        "title": "Hit the books",
        "meaning": "「猛勉強する」",
        "desc": "気合を入れて勉強を始める時に学生がよく使う熟語です。",
        "example": "I have an exam tomorrow, so I need to hit the books."
    },
    {
        "required_level": 3,
        "title": "Once in a blue moon",
        "meaning": "「めったにない」「ごくたまに」",
        "desc": "ブルームーンのように珍しいことから、頻度が極めて低いことを表します。",
        "example": "I only eat fast food once in a blue moon."
    },
    {
        "required_level": 3,
        "title": "Ghost someone",
        "meaning": "「既読無視する」「急に音信不通になる」",
        "desc": "幽霊のようにフッと姿を消し、連絡を一切絶つことを表す現代スラングです。",
        "example": "I thought we were friends, but he totally ghosted me."
    },
    {
        "required_level": 4,
        "title": "FOMO",
        "meaning": "「取り残される不安（取り残され恐怖症）」",
        "desc": "SNSなどで友達が楽しそうにしているのを見て、自分だけ仲間外れな気がする焦りを指します。",
        "example": "Checking social media always gives me FOMO."
    },
    {
        "required_level": 4,
        "title": "GOAT",
        "meaning": "「史上最高（Greatest Of All Time）」",
        "desc": "スポーツ選手やアーティストを絶賛する時に使います。",
        "example": "Michael Jordan is the GOAT of basketball."
    },
    {
        "required_level": 5,
        "title": "Steal someone's thunder",
        "meaning": "「人の手柄を横取りする」「人の見せ場を奪う」",
        "desc": "他人のアイデアや発表の直前に自分の話題を出して、注目をすべて奪うことを指します。",
        "example": "Please don't announce your news today and steal my thunder."
    }
]

# 例文データベース
EXAMPLE_SENTENCES = {
    "apple": ("I eat a red (   ) every morning.", "私は毎朝赤いりんごを1つ食べます。"),
    "banana": ("Monkeys love to eat a sweet (   ).", "サルは甘いバナナを食べるのが大好きです。"),
    "cat": ("My (   ) is sleeping on the warm sofa.", "私のねこは暖かいソファの上で眠っています。"),
    "dog": ("He walks his (   ) in the park every day.", "彼は毎日公園でいぬの散歩をします。"),
    "elephant": ("An (   ) has a very long nose.", "ぞうはとても長い鼻を持っています。"),
    "environment": ("We must protect our natural (   ).", "私たちは自然環境を守らなければなりません。"),
    "influence": ("Parents strongly (   ) their children.", "親は子どもたちに強い影響を与えます。"),
    "improve": ("I want to (   ) my English skills.", "私は英語のスキルを改善・向上させたいです。"),
    "require": ("These plants (   ) a lot of water.", "これらの植物はたくさんの水を必要とします。"),
    "solution": ("We need to find a good (   ) to this problem.", "私たちはこの問題の良い解決策を見つける必要があります。"),
    "suggest": ("I (   ) taking a short break now.", "今少し休憩を取ることを提案します。"),
    "global": ("Climate change is a serious (   ) issue.", "気候変動は深刻な地球規模の問題です。"),
    "success": ("Hard work is the key to (   ).", "努力は成功への鍵です。"),
    "economy": ("Tourism is important for the local (   ).", "観光業は地元の経済にとって重要です。"),
}

# 関連語グループ
RELATED_WORD_GROUPS = [
    [("selfish", "利己的な"), ("selfishness", "利己主義・身勝手"), ("selfishly", "利己的に・勝手に")],
    [("success", "成功"), ("successful", "成功した"), ("succeed", "成功する"), ("successfully", "首尾よく・うまく")],
    [("economy", "経済"), ("economic", "経済の"), ("economical", "経済的な・節約になる")],
    [("influence", "影響"), ("influential", "影響力のある")],
    [("environment", "環境"), ("environmental", "環境の")],
]

def build_related_db(groups):
    db = {}
    for group in groups:
        for eng, _ in group:
            key = eng.lower()
            others = [(e, j) for e, j in group if e.lower() != key]
            db[key] = others
    return db

related_vocabulary_db = build_related_db(RELATED_WORD_GROUPS)

# セッション状態の初期化
if "vocabulary" not in st.session_state:
    st.session_state.vocabulary = dict(DEFAULT_VOCABULARY)
if "stamped_dates" not in st.session_state:
    st.session_state.stamped_dates = []
if "stats_total_answered" not in st.session_state:
    st.session_state.stats_total_answered = 0
if "stats_total_correct" not in st.session_state:
    st.session_state.stats_total_correct = 0
if "wrong_words_normal" not in st.session_state:
    st.session_state.wrong_words_normal = []
if "wrong_words_spelling" not in st.session_state:
    st.session_state.wrong_words_spelling = []
if "wrong_words_fill_blank" not in st.session_state:
    st.session_state.wrong_words_fill_blank = []
if "slang_index" not in st.session_state:
    st.session_state.slang_index = 0
if "quiz_state" not in st.session_state:
    st.session_state.quiz_state = None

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

# サイドバーメニュー
st.sidebar.title("📚 メニュー")
menu = st.sidebar.radio("移動先を選択", [
    "ホーム（メイン）",
    "クイズ：英語→意味",
    "クイズ：意味→英語",
    "クイズ：スペル入力",
    "クイズ：例文穴埋め",
    "単語を追加する",
    "登録単語の一覧・削除",
    "成績・スタッツ"
])

cur_tier, next_tier, total_days, streak = get_current_rank_info()

# ── ホーム画面 ──
if menu == "ホーム（メイン）":
    st.title("英単語アプリ")
    
    # ランクカード
    st.markdown(f"""
    <div style="background-color: #1C1C24; padding: 15px; border-radius: 8px; border: 1px solid #333; margin-bottom: 15px;">
        <h3 style="margin: 0; color: {cur_tier['color']};">Rank {cur_tier['level']}：{cur_tier['icon']} {cur_tier['title']}</h3>
        <p style="margin: 8px 0 0 0; font-size: 14px; color: #00D76F;">連続学習: {streak}日 ｜ 累計スタンプ: {total_days}日</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("本日のスタンプを獲得する（学習完了）", use_container_width=True):
        today_str = date.today().isoformat()
        if today_str not in st.session_state.stamped_dates:
            st.session_state.stamped_dates.append(today_str)
            st.session_state.stamped_dates.sort()
            st.success("★ 本日の学習スタンプを獲得しました！")
            st.rerun()
        else:
            st.info("本日のスタンプはすでに獲得済みです！")

    # 豆知識・スラングカード表示
    unlocked_topics = [t for t in SLANG_TRIVIA_DB if cur_tier["level"] >= t["required_level"]]
    if unlocked_topics:
        if st.session_state.slang_index >= len(unlocked_topics):
            st.session_state.slang_index = 0
        current_topic = unlocked_topics[st.session_state.slang_index]
        
        st.markdown("---")
        st.markdown(f"### 💡 豆知識・スラング ({st.session_state.slang_index + 1}/{len(unlocked_topics)}解放)")
        st.markdown(f"**{current_topic['title']}** : {current_topic['meaning']}")
        st.write(current_topic['desc'])
        st.markdown(f"*例文: {current_topic['example']}*")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("◀ 前のトピック"):
                st.session_state.slang_index = (st.session_state.slang_index - 1) % len(unlocked_topics)
                st.rerun()
        with col2:
            if st.button("次のトピック ▶"):
                st.session_state.slang_index = (st.session_state.slang_index + 1) % len(unlocked_topics)
                st.rerun()
                
        # 単語帳に追加ボタン
        t_key = current_topic["title"].lower()
        if t_key not in st.session_state.vocabulary:
            if st.button("＋ このトピックを単語帳に追加する"):
                st.session_state.vocabulary[t_key] = current_topic["meaning"].replace("「", "").replace("」", "").split("／")[0]
                st.success(f"「{current_topic['title']}」を単語帳に追加しました！")
                st.rerun()

# ── クイズ処理（共通関数） ──
def run_quiz(quiz_type):
    vocab = st.session_state.vocabulary
    if len(vocab) < 4 and quiz_type != "spelling":
        st.warning("クイズを始めるには、単語が4つ以上必要です。")
        return

    if st.session_state.quiz_state is None:
        words = list(vocab.keys())
        if quiz_type == "fill_blank":
            words = [w for w in words if w.lower() in EXAMPLE_SENTENCES]
            if not words:
                st.warning("穴埋め問題に対応する例文データがありません。")
                return
        random.shuffle(words)
        st.session_state.quiz_words = words[:5]
        st.session_state.quiz_index = 0
        st.session_state.quiz_score = 0
        st.session_state.quiz_state = "playing"
        st.session_state.quiz_type = quiz_type
        st.rerun()

    elif st.session_state.quiz_state == "playing":
        words = st.session_state.quiz_words
        idx = st.session_state.quiz_index

        if idx < len(words):
            current_word = words[idx]
            correct_meaning = vocab[current_word]

            st.write(f"**第 {idx + 1} 問 / 全 {len(words)} 問**")

            if quiz_type == "normal":
                st.markdown(f"### 🔤 {current_word.upper()}")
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

            elif quiz_type == "meaning_to_eng":
                st.markdown(f"### 📝 {correct_meaning}")
                correct_choice = current_word.upper()
                other_words = [k.upper() for k in vocab.keys() if k != current_word]
                choices = random.sample(other_words, min(3, len(other_words)))
                choices.append(correct_choice)
                random.shuffle(choices)

                for choice in choices:
                    if st.button(choice, use_container_width=True):
                        st.session_state.stats_total_answered += 1
                        if choice == correct_choice:
                            st.success("正解です！ 🎉")
                            st.session_state.quiz_score += 1
                            st.session_state.stats_total_correct += 1
                        else:
                            st.error(f"不正解... 正解は「{correct_choice}」でした。")
                        st.session_state.quiz_index += 1
                        st.rerun()

            elif quiz_type == "spelling":
                st.markdown(f"### 意味: {correct_meaning}")
                user_input = st.text_input("英単語を入力してください（半角）", key=f"spell_{idx}")
                if st.button("回答する"):
                    st.session_state.stats_total_answered += 1
                    if user_input.strip().lower() == current_word.lower():
                        st.success("正解です！ 🎉")
                        st.session_state.quiz_score += 1
                        st.session_state.stats_total_correct += 1
                    else:
                        st.error(f"不正解... 正解は「{current_word.upper()}」です。")
                    st.session_state.quiz_index += 1
                    st.rerun()

            elif quiz_type == "fill_blank":
                eng_sentence, jp_trans = EXAMPLE_SENTENCES[current_word.lower()]
                st.markdown(f"### ✍️ {eng_sentence}")
                st.write(f"訳: {jp_trans}")
                
                correct_choice = current_word.lower()
                other_words = [k.lower() for k in vocab.keys() if k.lower() != correct_choice]
                choices = random.sample(other_words, min(3, len(other_words)))
                choices.append(correct_choice)
                random.shuffle(choices)

                for choice in choices:
                    if st.button(choice, use_container_width=True):
                        st.session_state.stats_total_answered += 1
                        if choice == correct_choice:
                            st.success("正解です！ 🎉")
                            st.session_state.quiz_score += 1
                            st.session_state.stats_total_correct += 1
                        else:
                            st.error(f"不正解... 正解は「{correct_choice}」でした。")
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

if menu == "クイズ：英語→意味":
    st.subheader("📝 4択クイズ（英語 → 意味）")
    run_quiz("normal")

elif menu == "クイズ：意味→英語":
    st.subheader("📝 4択クイズ（意味 → 英語）")
    run_quiz("meaning_to_eng")

elif menu == "クイズ：スペル入力":
    st.subheader("⌨️ スペル入力クイズ（タイピング）")
    run_quiz("spelling")

elif menu == "クイズ：例文穴埋め":
    st.subheader("📖 例文の穴埋め問題")
    run_quiz("fill_blank")

elif menu == "単語を追加する":
    st.subheader("➕ 新しい単語の追加")
    new_eng = st.text_input("英語 / 熟語").strip().lower()
    new_jp = st.text_input("意味").strip()

    if st.button("追加する"):
        if new_eng and new_jp:
            st.session_state.vocabulary[new_eng] = new_jp
            st.success(f"「{new_eng} : {new_jp}」を追加しました！")
        else:
            st.error("英語と意味の両方を入力してください。")

elif menu == "登録単語の一覧・削除":
    st.subheader(f"📖 登録単語一覧 ({len(st.session_state.vocabulary)}語)")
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

    st.write(f"現在の称号: **Rank {cur_tier['level']} {cur_tier['icon']} {cur_tier['title']}**")
    st.write(f"総解答回数: **{total} 回**")
    st.write(f"累計正解数: **{correct} 回**")
    st.write(f"正答率: **{acc:.1f} %**")