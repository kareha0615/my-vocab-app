import json
import os
import random
from datetime import date, timedelta
import calendar
import streamlit as st
import streamlit.components.v1 as components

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

# ── データの読み込み・保存関数 ──
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return (
                    data.get("vocabulary", dict(DEFAULT_VOCABULARY)),
                    data.get("stamped_dates", []),
                    data.get("stats_total_answered", 0),
                    data.get("stats_total_correct", 0),
                    data.get("wrong_words", [])
                )
        except Exception:
            pass
    return dict(DEFAULT_VOCABULARY), [], 0, 0, []

def save_data():
    data = {
        "vocabulary": st.session_state.vocabulary,
        "stamped_dates": st.session_state.stamped_dates,
        "stats_total_answered": st.session_state.stats_total_answered,
        "stats_total_correct": st.session_state.stats_total_correct,
        "wrong_words": st.session_state.wrong_words
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# ── 効果音を鳴らすJavaScript関数 ──
def play_sound(sound_type):
    sound_js = f"""
    <script>
    try {{
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        
        function playTone(freq, type, duration, delay = 0) {{
            setTimeout(() => {{
                if (audioCtx.state === 'suspended') {{
                    audioCtx.resume();
                }}
                const osc = audioCtx.createOscillator();
                const gain = audioCtx.createGain();
                osc.type = type;
                osc.frequency.value = freq;
                
                gain.gain.setValueAtTime(0.15, audioCtx.currentTime);
                gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
                
                osc.connect(gain);
                gain.connect(audioCtx.destination);
                
                osc.start();
                osc.stop(audioCtx.currentTime + duration);
            }}, delay);
        }}

        const type = "{sound_type}";
        if (type === "click") {{
            playTone(600, 'sine', 0.05);
        }} else if (type === "correct") {{
            playTone(523.25, 'sine', 0.15, 0);       // ド
            playTone(659.25, 'sine', 0.25, 120);     // ミ
        }} else if (type === "wrong") {{
            playTone(150, 'sawtooth', 0.2, 0);
            playTone(110, 'sawtooth', 0.25, 150);
        }} else if (type === "stamp") {{
            playTone(440, 'triangle', 0.15, 0);      // ラ
            playTone(554.37, 'triangle', 0.15, 120); // 嬰ハ
            playTone(659.25, 'triangle', 0.15, 240); // ミ
            playTone(880, 'triangle', 0.4, 360);     // 高いラ
        }}
    }} catch(e) {{
        console.log(e);
    }}
    </script>
    """
    components.html(sound_js, height=0, width=0)

# 称号・ランク定義
RANK_TIERS = [
    {"level": 1, "icon": "🌱", "title": "ビギナー学習者", "color": "#8FBC8F", "min_total": 0, "min_streak": 0},
    {"level": 2, "icon": "🥉", "title": "ブロンズチャレンジャー", "color": "#CD7F32", "min_total": 3, "min_streak": 3},
    {"level": 3, "icon": "🥈", "title": "シルバーマスター", "color": "#C0C0C0", "min_total": 7, "min_streak": 5},
    {"level": 4, "icon": "🥇", "title": "ゴールドエキスパート", "color": "#FFD700", "min_total": 14, "min_streak": 7},
    {"level": 5, "icon": "💎", "title": "プラチナプロフェッサー", "color": "#00CED1", "min_total": 30, "min_streak": 14},
    {"level": 6, "icon": "👑", "title": "レジェンド・ポリグロット", "color": "#FF69B4", "min_total": 60, "min_streak": 30},
]

# 豆知識・スラングデータベース（全50種・完全版）
SLANG_TRIVIA_DB = [
    {"required_level": 1, "title": "Piece of cake", "meaning": "「朝飯前」「楽勝だよ！」", "desc": "直訳すると「ケーキのひと切れ」ですが、すごく簡単で余裕なことを表します。", "example": "English test? Piece of cake!"},
    {"required_level": 1, "title": "Chill out", "meaning": "「落ち着いて」「まったりする」", "desc": "日本語の「チルする」の語源。焦っている人をなだめたり、のんびり過ごす時に使います。", "example": "Hey, chill out. Everything will be fine."},
    {"required_level": 1, "title": "Couch potato", "meaning": "「ソファでゴロゴロしている人」", "desc": "ソファに座ってポテチを食べながらテレビばかり見ている人をユーモラスに表す言葉です。", "example": "I was a total couch potato all weekend."},
    {"required_level": 1, "title": "Binge-watch", "meaning": "「（ドラマなどを）イッキ見する」", "desc": "お気に入りの海外ドラマやアニメを、何話も続けて観てしまう時に使います。", "example": "I binge-watched the whole season in one night."},
    {"required_level": 1, "title": "Spill the tea", "meaning": "「ゴシップを暴露する」「裏話を教えて」", "desc": "「お茶をこぼす」から転じて、最新のウワサや秘密を教えてもらう時の定番スラングです。", "example": "Come on, spill the tea! What happened?"},
    {"required_level": 1, "title": "Break a leg", "meaning": "「がんばって！」「成功を祈る！」", "desc": "舞台や試験の前に「幸運を祈る！」と励ます時の定番フレーズです。", "example": "You'll do great in the game. Break a leg!"},
    {"required_level": 1, "title": "Hang in there", "meaning": "「諦めずにがんばって！」「踏ん張って！」", "desc": "つらい状況や試練に直面している友達を励ます表現です。", "example": "I know it's hard, but hang in there."},
    {"required_level": 1, "title": "It is what it is", "meaning": "「しょうがない」「仕方ないさ」", "desc": "変えられない出来事に対して受け入れる時の言葉です。", "example": "We lost the match, but it is what it is."},
    {"required_level": 1, "title": "My bad", "meaning": "「ごめん、俺のミス」「悪かった」", "desc": "ちょっとしたミスを軽く謝る時にネイティブが多用します。", "example": "Oh, I dropped your pen. My bad!"},
    {"required_level": 1, "title": "Vibe", "meaning": "「雰囲気」「ノリ」「空気感」", "desc": "カフェの居心地や音楽のノリなど、感覚的な「いい感じの雰囲気」を表します。", "example": "This cafe has a really chill vibe."},

    {"required_level": 2, "title": "No brainer", "meaning": "「考えるまでもないこと」「当然の選択」", "desc": "脳を使わなくても即決できるくらい明らかな正解・選択を指します。", "example": "Taking that free trip was a total no brainer."},
    {"required_level": 2, "title": "Hit the books", "meaning": "「猛勉強する」", "desc": "気合を入れて勉強を始める時に学生がよく使う熟語です。", "example": "I have an exam tomorrow, so I need to hit the books."},
    {"required_level": 2, "title": "Call it a day", "meaning": "「今日はここまでにする」「切り上げる」", "desc": "勉強や作業を「よし、今日は終わり！」と切り上げる時に使います。", "example": "We've studied for three hours. Let's call it a day."},
    {"required_level": 2, "title": "Under the weather", "meaning": "「ちょっと体調が悪い」「気分がすぐれない」", "desc": "体調がいまいちな時の表現です。", "example": "I'm feeling a bit under the weather today."},
    {"required_level": 2, "title": "Beats me", "meaning": "「さっぱりわからない」「お手上げだ」", "desc": "質問されたけれど全然見当がつかない時のフレーズです。", "example": "Why is the train late? — Beats me!"},
    {"required_level": 2, "title": "On the same page", "meaning": "「意見が一致している」「共通認識を持つ」", "desc": "お互いの考えが合っている時に使います。", "example": "Let's talk to make sure we're on the same page."},
    {"required_level": 2, "title": "I'm down", "meaning": "「いいね、賛成！」「俺も乗った！」", "desc": "誘いに対して「ぜひ参加するよ！」と答える時の定番です。", "example": "Want to get pizza tonight? — Yeah, I'm down!"},
    {"required_level": 2, "title": "Salty", "meaning": "「根に持っている」「イライラしている」", "desc": "悔しがって不機嫌になっている様子を表します。", "example": "He's still salty about losing the video game."},
    {"required_level": 2, "title": "Gonna / Wanna / Gotta", "meaning": "「going to / want to 等の省略」", "desc": "実際の英会話や歌詞でほぼ100%この短縮形で発音されます。", "example": "I gotta go now. See you later!"},
    {"required_level": 2, "title": "Rookie mistake", "meaning": "「初心者のミス」「初歩的な凡ミス」", "desc": "経験が浅い人がやりがちな失敗に対して使います。", "example": "Leaving my keys inside the locked car was a rookie mistake."},

    {"required_level": 3, "title": "Once in a blue moon", "meaning": "「めったにない」「ごくたまに」", "desc": "頻度が極めて低いことを表します。", "example": "I only eat fast food once in a blue moon."},
    {"required_level": 3, "title": "Ghost someone", "meaning": "「既読無視する」「連絡を絶つ」", "desc": "連絡を一切絶つことを表す現代スラングです。", "example": "I thought we were friends, but he totally ghosted me."},
    {"required_level": 3, "title": "Flex", "meaning": "「自慢する」「見せびらかす」", "desc": "持ち物や実績を自慢する時に使います。", "example": "Stop flexing your new sneakers!"},
    {"required_level": 3, "title": "Low-key", "meaning": "「ひそかに」「ちょっとだけ」", "desc": "控えめに、あるいは—「実はちょっと〜なんだよね」というニュアンスです。", "example": "I'm low-key excited for tomorrow's trip."},
    {"required_level": 3, "title": "High-key", "meaning": "「めっちゃ」「隠さずに」", "desc": "隠しきれないほど強い気持ちを表すスラングです。", "example": "I high-key love this new song!"},
    {"required_level": 3, "title": "Cut corners", "meaning": "「手抜きをする」「手間を省く」", "desc": "楽をするために大事な手順を省くという意味になります。", "example": "Don't cut corners when you build a house."},
    {"required_level": 3, "title": "Bite the bullet", "meaning": "「嫌なことを我慢してやり遂げる」", "desc": "困難に耐えてやり抜く表現です。", "example": "I hate dentists, but I'll bite the bullet and go."},
    {"required_level": 3, "title": "Spill the beans", "meaning": "「秘密をうっかり喋ってしまう」", "desc": "秘密をばらす定番イディオムです。", "example": "Don't spill the beans about the surprise party."},
    {"required_level": 3, "title": "Burn the midnight oil", "meaning": "「夜遅くまでがんばって勉強する」", "desc": "夜遅くまで励むことの熟語です。", "example": "She burned the midnight oil to finish her essay."},
    {"required_level": 3, "title": "Hit the nail on the head", "meaning": "「図星を突く」「言い得て妙」", "desc": "核心を突いた発言をした時に使います。", "example": "Your analysis hit the nail on the head."},

    {"required_level": 4, "title": "FOMO", "meaning": "「取り残される不安」", "desc": "自分だけ仲間外れな気がする焦りを指します。", "example": "Checking social media always gives me FOMO."},
    {"required_level": 4, "title": "GOAT", "meaning": "「史上最高（Greatest Of All Time）」", "desc": "アスリートやアーティストを絶賛する時に使います。", "example": "Michael Jordan is the GOAT of basketball."},
    {"required_level": 4, "title": "Cost an arm and a leg", "meaning": "「めちゃくちゃ高い」", "desc": "非常に高額であることをユーモラスに表します。", "example": "That new gaming PC costs an arm and a leg."},
    {"required_level": 4, "title": "Let the cat out of the bag", "meaning": "「うっかり秘密をバラす」", "desc": "秘密をポロッと言ってしまうことです。", "example": "Who let the cat out of the bag about the party?"},
    {"required_level": 4, "title": "Cap / No cap", "meaning": "「ウソ / マジで・ガチで」", "desc": "No cap は「本当に、ウソ偽りなく」という意味です。", "example": "That was the best movie ever, no cap."},
    {"required_level": 4, "title": "Throw shade", "meaning": "「遠回しにディる」", "desc": "皮肉な態度で誰かをさりげなく批判する時に使います。", "example": "Why is she throwing shade at him today?"},
    {"required_level": 4, "title": "Add fuel to the fire", "meaning": "「火に油を注ぐ」", "desc": "事態をさらに悪くするお馴染みの表現です。", "example": "Argue back will just add fuel to the fire."},
    {"required_level": 4, "title": "Actions speak louder than words", "meaning": "「行動で示せ」", "desc": "実際の行動こそが真実を語るという格言です。", "example": "Don't just promise; actions speak louder than words."},
    {"required_level": 4, "title": "Blessing in disguise", "meaning": "「一見不運に見えて実はありがたいこと」", "desc": "後になって良い結果をもたらすことの例えです。", "example": "Missing that flight turned out to be a blessing in disguise."},
    {"required_level": 4, "title": "The ball is in your court", "meaning": "「次はあなたの番です（あなたが決めて）」", "desc": "次は相手が決定すべきだという意味です。", "example": "I've made my offer; now the ball is in your court."},

    {"required_level": 5, "title": "Double negative", "meaning": "「強調のための二重否定」", "desc": "「〜なんて全くない」と強調する口語表現です。", "example": "I ain't got no time for that!"},
    {"required_level": 5, "title": "Steal someone's thunder", "meaning": "「人の手柄を横取りする」", "desc": "注目をすべて奪うことを指します。", "example": "Please don't announce your news today and steal my thunder."},
    {"required_level": 5, "title": "A dime a dozen", "meaning": "「どこにでもある・ありふれている」", "desc": "非常に安価でどこにでもあるものを表します。", "example": "Good ideas are a dime a dozen; execution is what matters."},
    {"required_level": 5, "title": "Cut to the chase", "meaning": "「要点を言う・単刀直入に話す」", "desc": "前置きを飛ばして本題に入る表現です。", "example": "Let's cut to the chase—how much will this cost?"},
    {"required_level": 5, "title": "Get out of hand", "meaning": "「収拾がつかなくなる」", "desc": "物事が大暴走してしまう状態を表します。", "example": "The party got completely out of hand."},
    {"required_level": 5, "title": "Rule of thumb", "meaning": "「経験則・だいたいの目安」", "desc": "実用的な大まかな基準を指します。", "example": "As a rule of thumb, bake it for 30 minutes."},
    {"required_level": 5, "title": "Sit on the fence", "meaning": "「態度を決めかねている」", "desc": "どちらの意見につくか決めずに様子見している状態です。", "example": "Stop sitting on the fence and make a decision."},
    {"required_level": 5, "title": "Break the ice", "meaning": "「緊張をほぐす・場を和ませる」", "desc": "初対面の緊張を打ち破るための最初の会話を指します。", "example": "He told a funny joke to break the ice."},
    {"required_level": 5, "title": "Pull someone's leg", "meaning": "「からかう・冗談を言う」", "desc": "ちょっとした嘘で相手をかつぐ時の表現です。", "example": "Are you serious, or are you just pulling my leg?"},
    {"required_level": 5, "title": "To make matters worse", "meaning": "「さらに悪いことに」", "desc": "不運なことが重なった時に使います。", "example": "I missed my train, and to make matters worse, it started raining."}
]

# 例文データベース（約250語完全網羅版）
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
    "selfish": ("It is (   ) of him to eat all the cake.", "ケーキを全部食べてしまうなんて彼は利己的だ。"),
    "selfishness": ("Her (   ) made everyone angry.", "彼女の利己主義はみんなを怒らせた。"),
    "selfishly": ("He acted (   ) and ignored our advice.", "彼は利己的に振る舞い、私たちの助言を無視した。"),
    "successful": ("She became a very (   ) writer.", "彼女はとても成功した作家になりました。"),
    "succeed": ("If you try hard, you will (   ).", "一生懸命努力すれば、きっと成功します。"),
    "successfully": ("They (   ) finished the project on time.", "彼らは時間通りにプロジェクトを首尾よく終えました。"),
    "economic": ("The country is facing serious (   ) problems.", "その国は深刻な経済問題に直面しています。"),
    "economical": ("Small cars are usually very (   ).", "小型車はたいていとても経済的です。"),
    "economize": ("We need to (   ) on electricity this winter.", "この冬は電気を節約する必要があります。"),
    "influential": ("He is an (   ) leader in the community.", "彼は地域社会で影響力のあるリーダーです。"),
    "environmental": ("People are worried about (   ) pollution.", "人々は環境汚染を心配しています。"),
    "environmentally": ("This bag is made of (   ) friendly materials.", "このバッグは環境に優しい素材で作られています。"),
    "differ": ("My opinion (   ) from yours.", "私の意見はあなたの意見と異なります。"),
    "different": ("They live in (   ) cities.", "彼らは違った都市に住んでいます。"),
    "difference": ("Can you tell the (   ) between the two?", "その2つの違いがわかりますか？"),
    "differently": ("People think (   ) about this issue.", "人々はこの問題について異なった考え方をします。"),
    "create": ("Artists (   ) beautiful works of art.", "芸術家たちは美しい芸術作品を創造します。"),
    "creation": ("The (   ) of the new park took two years.", "新しい公園の建設には2年かかりました。"),
    "creative": ("She has many (   ) ideas for the party.", "彼女はパーティーのためにたくさんの創造的なアイデアを持っています。"),
    "creativity": ("Painting helps children develop their (   ).", "絵を描くことは子どもたちが創造性を伸ばすのに役立ちます。"),
    "creature": ("The blue whale is a huge sea (   ).", "シロナガスクジラは巨大な海の生き物です。"),
    "decide": ("I cannot (   ) which shirt to buy.", "どのシャツを買うべきか決められません。"),
    "decision": ("Making a good (   ) is not always easy.", "良い決定を下すことはいつも簡単とは限りません。"),
    "decisive": ("We need (   ) action right now.", "今すぐ決定的な行動が必要です。"),
    "express": ("Words cannot (   ) how happy I am.", "私がどれほど嬉しいか言葉では表現できません。"),
    "expression": ("She had a sad (   ) on her face.", "彼女は顔に悲しそうな表情を浮かべていました。"),
    "expressive": ("His music is deeply emotional and (   ).", "彼の音楽は深く感情的で表現力豊かです。"),
    "attract": ("Bright flowers (   ) many bees.", "鮮やかな花はたくさんのハチを惹きつけます。"),
    "attraction": ("The castle is the main tourist (   ) here.", "そのお城はここの主要な観光名所です。"),
    "attractive": ("The town has many (   ) old buildings.", "その町には魅力的な古い建物がたくさんあります。"),
    "happy": ("She looks very (   ) today.", "彼女は今日とてもうれしそうに見えます。"),
    "glad": ("I am (   ) to hear the good news.", "その良い知らせを聞いてうれしいです。"),
    "cheerful": ("He is always bright and (   ).", "彼はいつも明るく陽気です。"),
    "joyful": ("Christmas is a (   ) time of the year.", "クリスマスは一年の中で喜びにあふれた時期です。"),
    "delighted": ("We were (   ) to see our old friends.", "私たちは旧友に会えて大喜びしました。"),
    "sad": ("It is (   ) to say goodbye to friends.", "友達にさよならを言うのは悲しいです。"),
    "sorrowful": ("She sang a slow and (   ) song.", "彼女はゆっくりとした悲嘆に暮れた歌を歌いました。"),
    "unhappy": ("He looked (   ) with his test score.", "彼は自分のテストの点数に不満そうでした。"),
    "gloomy": ("The rainy weather made me feel (   ).", "雨の天気のせいで憂鬱な気分になりました。"),
    "depressed": ("Don't feel (   ) about one small mistake.", "1つの小さなミスで落ち込まないでください。"),
    "angry": ("My mom was (   ) because I came home late.", "帰宅が遅かったので母は怒っていました。"),
    "mad": ("Are you still (   ) at me?", "まだ私に対して怒っていますか？"),
    "furious": ("The coach was (   ) about the team's lazy play.", "コーチはチームの怠慢なプレーに激怒していました。"),
    "annoyed": ("I was (   ) by the loud noise outside.", "外の大きな騒音にイライラしました。"),
    "irritated": ("She gets (   ) easily when she is hungry.", "彼女は空腹だとすぐに腹を立てます。"),
    "afraid": ("Don't be (   ) of making mistakes.", "間違いをすることを恐れないでください。"),
    "scared": ("The little boy was (   ) of the dark.", "その小さな男の子は暗闇を怖がっていました。"),
    "frightened": ("The sudden thunder (   ) the dog.", "突然の雷がその犬をおびえさせました。"),
    "terrified": ("I am (   ) of spiders.", "私はクモが怖くてたまりません。"),
    "anxious": ("Students feel (   ) before an important exam.", "生徒たちは大切な試験の前に不安を感じます。"),
    "tired": ("I am too (   ) to walk any further.", "疲れすぎてこれ以上歩けません。"),
    "exhausted": ("After running the marathon, he was completely (   ).", "マラソンを走った後、完全に疲れ果てていました。"),
    "weary": ("The travelers sat down to rest their (   ) legs.", "旅人たちはくたびれた足を休めました。"),
    "fatigued": ("The workers looked (   ) after a long day.", "作業員たちは疲労しているようでした。"),
    "surprised": ("I was (   ) to see him at the station.", "駅で彼を見て驚きました。"),
    "amazed": ("Everyone was (   ) by the magician's trick.", "みんな手品師のトリックにびっくりしました。"),
    "astonished": ("We were (   ) at the size of the waterfall.", "私たちは滝の大きさに驚愕しました。"),
    "shocked": ("I was (   ) to hear about the accident.", "その事故について聞いてショックを受けました。"),
    "big": ("Tokyo is a very (   ) city.", "東京はとても大きな都市です。"),
    "large": ("We need a (   ) table for six people.", "6人用の大きなテーブルが必要です。"),
    "huge": ("There is a (   ) tree in front of the school.", "学校の前に巨大な木があります。"),
    "enormous": ("Building a bridge takes an (   ) amount of money.", "橋を架けるには莫大なお金がかかります。"),
    "giant": ("A (   ) panda is eating bamboo.", "ジャイアントパンダが竹を食べています。"),
    "vast": ("The Sahara is a (   ) desert in Africa.", "サハラはアフリカにある広大な砂漠です。"),
    "small": ("I live in a (   ) town near the sea.", "私は海の近くの小さな町に住んでいます。"),
    "little": ("There is a (   ) bird on the branch.", "枝の上に小さな鳥がいます。"),
    "tiny": ("An ant is a very (   ) insect.", "アリはとても小さな昆虫です。"),
    "compact": ("This camera is light and (   ).", "このカメラは軽くて小型です。"),
    "minor": ("It is only a (   ) problem.", "それはほんのわずかな問題にすぎません。"),
    "many": ("There are (   ) books in the library.", "図書館にはたくさんの本があります。"),
    "numerous": ("She has won (   ) awards for her music.", "彼女は音楽で多数の賞を受賞しています。"),
    "countless": ("We saw (   ) stars in the night sky.", "私たちは夜空に無数の星を見ました。"),
    "abundant": ("This region has (   ) rainfall.", "この地域は豊富な雨量があります。"),
    "plenty": ("We have (   ) of time before the train leaves.", "電車出発まで十分な時間があります。"),
    "important": ("Sleep is very (   ) for your health.", "睡眠はあなたの健康にとって非常に重要です。"),
    "significant": ("This is a (   ) discovery in science.", "これは科学における重要な発見です。"),
    "essential": ("Water is (   ) for all living things.", "水はすべての生き物にとって不可欠です。"),
    "crucial": ("Teamwork is (   ) to winning the game.", "チームワークは試合に勝つために極めて重要です。"),
    "vital": ("The heart is a (   ) organ in the body.", "心臓は体の中で極めて重要な器官です。"),
    "difficult": ("This math problem is too (   ) for me.", "この数学の問題は私には難しすぎます。"),
    "hard": ("English grammar is sometimes (   ) to learn.", "英文法は時々学ぶのが難しいです。"),
    "tough": ("He had to make a (   ) choice.", "彼は困難な選択をしなければなりませんでした。"),
    "challenging": ("Climbing that mountain is very (   ).", "あの山に登るのはとてもやりがいがあり難しいです。"),
    "complicated": ("The rules of this game are too (   ).", "このゲームのルールは複雑すぎます。"),
    "easy": ("The test was very (   ) for everyone.", "そのテストはみんなにとって簡単でした。"),
    "simple": ("Please explain it in (   ) words.", "単純な言葉で説明してください。"),
    "effortless": ("Her dancing looked smooth and (   ).", "彼女のダンスは滑らかで楽々としていました。"),
    "plain": ("The meaning of the sentence is quite (   ).", "その文の意味はとても明白です。"),
    "famous": ("Mount Fuji is (   ) all over the world.", "富士山は世界中で有名です。"),
    "well-known": ("He is a (   ) actor in Japan.", "彼は日本でよく知られた俳優です。"),
    "prominent": ("She is a (   ) scientist in her field.", "彼女は自分の分野で著名な科学者です。"),
    "renowned": ("Kyoto is (   ) for its beautiful temples.", "京都は美しいお寺で名高いです。"),
    "strange": ("I heard a (   ) noise last night.", "昨夜奇妙な物音を聞きました。"),
    "weird": ("That movie had a very (   ) ending.", "その映画はとても変な結末でした。"),
    "odd": ("It is (   ) that he hasn't called yet.", "彼がまだ電話してこないのは奇妙です。"),
    "peculiar": ("This fruit has a (   ) smell.", "この果物は独特のにおいがします。"),
    "unusual": ("Snow in April is very (   ) here.", "ここでは4月の雪はとても珍しいです。"),
    "correct": ("Your answer to the question is (   ).", "その質問に対するあなたの答えは正しいです。"),
    "accurate": ("This clock is always (   ).", "この時計はいつも正確です。"),
    "exact": ("Do you know the (   ) time?", "正確な時間がわかりますか？"),
    "precise": ("Scientists need (   ) measurements.", "科学者には正確な測定が必要です。"),
    "proper": ("Please wear (   ) shoes for hiking.", "ハイキングには適切な靴を履いてください。"),
    "fast": ("Cheetahs can run very (   ).", "チーターはとても速く走ることができます。"),
    "quick": ("Let's have a (   ) lunch before the meeting.", "会議の前に素早いランチをとりましょう。"),
    "rapid": ("There has been a (   ) growth in technology.", "テクノロジーの急速な発展がありました。"),
    "swift": ("The rescue team made a (   ) response.", "救助隊は迅速な対応をしました。"),
    "prompt": ("Thank you for your (   ) reply.", "即座のお返事ありがとうございます。"),
    "slow": ("The traffic was very (   ) this morning.", "今朝は交通の流れがとても遅かったです。"),
    "gradual": ("Learning a language is a (   ) process.", "言語を学ぶことは徐々のプロセスです。"),
    "sluggish": ("I always feel (   ) on Monday mornings.", "月曜日の朝はいつも体がだるく感じます。"),
    "delayed": ("The flight was (   ) due to heavy fog.", "濃霧のため飛行機の便が遅れました。"),
    "modern": ("We live in a (   ) society.", "私たちは現代社会に住んでいます。"),
    "contemporary": ("I enjoy reading (   ) literature.", "私は現代文学を読むのが好きです。"),
    "current": ("Who is the (   ) president of the club?", "そのクラブの現在の会長は誰ですか？"),
    "recent": ("Have you seen any (   ) movies?", "最近の映画を何か見ましたか？"),
    "latest": ("She always buys the (   ) smartphone.", "彼女はいつも最新のスマートフォンを買います。"),
    "ancient": ("We studied (   ) Egypt in history class.", "歴史の授業で古代エジプトを学びました。"),
    "antique": ("My grandmother collects (   ) clocks.", "祖母は骨董の時計を集めています。"),
    "historic": ("Today is a (   ) day for our town.", "今天是私たちの町にとって歴史的な日です。"),
    "traditional": ("Kimono is a (   ) Japanese dress.", "着物は日本の伝統的な衣装です。"),
    "think": ("I (   ) it will rain tomorrow.", "明日は雨が降ると思います。"),
    "consider": ("Please (   ) my offer carefully.", "私の申し出をよく考えてください。"),
    "regard": ("Many people (   ) him as a hero.", "多くの人が彼を英雄とみなしています。"),
    "suppose": ("I (   ) you are right.", "あなたの言う通りだと推測します。"),
    "reflect": ("Take some time to (   ) on your future.", "自分の将来について熟考しなさい。"),
    "say": ("What did she (   ) to you?", "彼女はあなたに何と言いましたか？"),
    "state": ("Please (   ) your name and address clearly.", "名前と住所をはっきりと述べてください。"),
    "mention": ("Did he (   ) when he would arrive?", "彼はいつ到着するか言及しましたか？"),
    "remark": ("She (   ) that the soup was delicious.", "彼女はスープがおいしいと発言しました。"),
    "declare": ("The winner was (   ) at the end of the match.", "試合の終わりに勝者が宣言されました。"),
    "ask": ("May I (   ) you a question?", "質問を尋ねてもよろしいですか？"),
    "inquire": ("I called the hotel to (   ) about room rates.", "宿泊料金について問い合わせるために電話しました。"),
    "request": ("Visitors are (   ) not to take photos.", "訪問者は写真を撮らないよう要請されています。"),
    "demand": ("The workers (   ) higher wages.", "労働者たちはより高い賃金を要求しています。"),
    "beg": ("The hungry dog (   ) for food.", "お腹をすかせた犬が食べ物を懇願しました。"),
    "answer": ("Please (   ) my email as soon as possible.", "できるだけ早くメールに返信してください。"),
    "reply": ("He didn't (   ) to my message.", "彼は私のメッセージに返事をしませんでした。"),
    "respond": ("How did she (   ) to the news?", "彼女はその知らせにどのように応答しましたか？"),
    "react": ("People (   ) differently to stress.", "人々はストレスに対して異なった反応をします。"),
    "show": ("Can you (   ) me the way to the station?", "駅への道を教えてくれますか？"),
    "display": ("The shop (   ) fresh fruit outside.", "その店は外に新鮮な果物を陳列しています。"),
    "exhibit": ("Her paintings will be (   ) at the museum.", "彼女の絵画は美術館で展示されます。"),
    "demonstrate": ("The teacher (   ) how to do the experiment.", "先生は実験のやり方を実演しました。"),
    "reveal": ("The magician refused to (   ) his secret.", "手品師は秘密を明らかにすることを拒みました。"),
    "hide": ("The children tried to (   ) behind the tree.", "子どもたちは木の後ろに隠れようとしました。"),
    "conceal": ("He could not (   ) his excitement.", "彼は興奮を隠すことができませんでした。"),
    "cover": ("Snow (   ) the top of the mountain.", "雪が山の頂上を覆っています。"),
    "mask": ("She smiled to (   ) her true feelings.", "彼女は本当の気持ちを隠すために微笑みました。"),
    "help": ("Thank you for (   ) me with my homework.", "宿題を手伝ってくれてありがとう。"),
    "assist": ("Nurses (   ) doctors during operations.", "看護師は手術中に医師を支援します。"),
    "support": ("My family always (   ) my dreams.", "私の家族はいつも私の夢を支えてくれます。"),
    "aid": ("The organization provides food to (   ) the poor.", "その団体は貧しい人々を援助します。"),
    "rescue": ("Firefighters (   ) the cat from the roof.", "消防士たちが屋根から猫を救助しました。"),
    "make": ("Let's (   ) a birthday cake together.", "一緒に誕生日ケーキを作りましょう。"),
    "produce": ("This factory (   ) electric cars.", "この工場は電気自動車を生産しています。"),
    "manufacture": ("They (   ) parts for airplanes.", "彼らは飛行機の部品を製造しています。"),
    "construct": ("Workers are (   ) a new bridge.", "作業員たちは新しい橋を建設しています。"),
    "destroy": ("The fire completely (   ) the old building.", "火事はその古い建物を完全に破壊しました。"),
    "ruin": ("The heavy rain (   ) our picnic.", "大雨のせいでピクニックは台無しになりました。"),
    "damage": ("Smoking can seriously (   ) your lungs.", "喫煙は肺に深刻な損害を与えます。"),
    "demolish": ("They will (   ) the old stadium next month.", "来月古いスタジアムを取り壊します。"),
    "collapse": ("The old roof (   ) under the heavy snow.", "古い屋根が大雪の重みで崩壊しました。"),
    "change": ("Leaves (   ) color in autumn.", "葉は秋に色を変えます。"),
    "alter": ("We had to (   ) our travel plans.", "旅行の計画を変えなければなりませんでした。"),
    "modify": ("You can (   ) the settings on your phone.", "スマホの設定を変更することができます。"),
    "transform": ("The caterpillar (   ) into a butterfly.", "イモムシは蝶へと変身しました。"),
    "shift": ("The wind began to (   ) to the north.", "風が北向きに移り始めました。"),
    "enhance": ("Good lighting can (   ) the mood of a room.", "良い照明は部屋の雰囲気を高めます。"),
    "develop": ("Children (   ) very quickly.", "子どもたちはとても速く成長します。"),
    "progress": ("Work on the new road is (   ) well.", "新しい道路の工事は順調に進歩しています。"),
    "advance": ("Science continues to (   ) every year.", "科学は毎年進歩し続けています。"),
    "increase": ("The population of the city is (   ).", "その都市の人口は増えています。"),
    "rise": ("The sun (   ) in the east.", "太陽は東から昇ります。"),
    "grow": ("Tomatoes (   ) well in sunny places.", "トマトは日当たりの良い場所でよく育ちます。"),
    "expand": ("The company plans to (   ) its business.", "その会社は事業を拡大する計画です。"),
    "boost": ("Winning the game will (   ) our confidence.", "試合に勝つことは自信を押し上げます。"),
    "decrease": ("The number of accidents has (   ).", "事故の数は減りました。"),
    "reduce": ("We should (   ) plastic waste.", "私たちはプラスチックごみを減らすべきです。"),
    "decline": ("Sales (   ) during the winter months.", "冬の間の売り上げは減少しました。"),
    "drop": ("The temperature will (   ) tonight.", "今夜は気温が下がるでしょう。"),
    "shrink": ("This wool sweater might (   ) if you wash it in hot water.", "お湯で洗うとセーターが縮むかもしれません。"),
    "start": ("School (   ) at 8:30 in the morning.", "学校は朝8時半に始まります。"),
    "begin": ("Let's (   ) today's lesson.", "今日のレッスンを始めましょう。"),
    "launch": ("They plan to (   ) a new satellite next year.", "来年新しい人工衛星を打ち上げる計画です。"),
    "initiate": ("The school (   ) a new recycling program.", "学校は新しいリサイクルプログラムに着手しました。"),
    "commence": ("The ceremony will (   ) at noon.", "式典は正午に開始されます。"),
    "stop": ("Please (   ) talking during the movie.", "映画の間は話すのを止めてください。"),
    "cease": ("The rain finally (   ) at midnight.", "雨は真夜中にようやくやみました。"),
    "halt": ("Construction was (   ) due to bad weather.", "悪天候のため建設が停止されました。"),
    "quit": ("He decided to (   ) his job and travel.", "彼は仕事をやめて旅行することに決めました。"),
    "suspend": ("Train services were (   ) because of the typhoon.", "台風のため電車の運行が一時停止されました。"),
    "get": ("Where did you (   ) that cool jacket?", "そのジャケットはどこで手に入れましたか？"),
    "obtain": ("You need a passport to (   ) a visa.", "ビザを取得するにはパスポートが必要です。"),
    "acquire": ("It takes time to (   ) a new skill.", "新しいスキルを習得するには時間がかかります。"),
    "gain": ("Experience helps you (   ) confidence.", "経験は自信を得るのに役立ちます。"),
    "earn": ("She works part-time to (   ) extra money.", "彼女はアルバイトで追加のお金を稼ぎます。"),
    "give": ("Please (   ) me a glass of water.", "私にコップ一杯の水をください。"),
    "provide": ("The hotel (   ) free breakfast for guests.", "ホテルは宿泊客に無料の朝食を提供します。"),
    "supply": ("Trees (   ) us with oxygen.", "木々は私たちに酸素を供給してくれます。"),
    "offer": ("He (   ) to help me carry the heavy box.", "彼は重い箱を運ぶのを手伝うと申し出ました。"),
    "grant": ("The university (   ) him a scholarship.", "大学は彼に奨学金を授与しました。"),
    "use": ("May I (   ) your pen for a moment?", "ちょっとペンを使ってもいいですか？"),
    "utilize": ("We should (   ) solar energy more.", "太陽エネルギーをもっと活用すべきです。"),
    "employ": ("The company (   ) over 500 people.", "その会社は500人以上の人々を雇っています。"),
    "apply": ("You can (   ) this rule to many situations.", "このルールは多くの状況に適用できます。"),
    "consume": ("Big cars (   ) a lot of gasoline.", "大型車はたくさんのガソリンを消費します。"),
    "choose": ("You can (   ) any book you like.", "好きな本をどれでも選ぶことができます。"),
    "select": ("Please (   ) your favorite color.", "お気に入りの色を選択してください。"),
    "pick": ("She (   ) the freshest apples from the basket.", "彼女は一番新鮮なりんごを選び出しました。"),
    "opt": ("Many students (   ) to study abroad.", "多くの学生が留学することを選びます。"),
    "elect": ("Citizens (   ) a new mayor every four years.", "市民は4年ごとに新しい市長を選出します。"),
    "allow": ("My parents don't (   ) me to stay up late.", "両親は夜更かしするのを許可しません。"),
    "permit": ("Smoking is not (   ) inside the building.", "建物の中での喫煙は許可されていません。"),
    "approve": ("The committee (   ) the new plan.", "委員会はその新しい計画を承認しました。"),
    "accept": ("Thank you for (   ) our invitation.", "招待を受け入れてくれてありがとうございます。"),
    "admit": ("He was brave enough to (   ) his mistake.", "彼は自分の間違いを認めるだけの勇気がありました。"),
    "refuse": ("She (   ) to answer the rude question.", "彼女は失礼な質問に答えるのを断りました。"),
    "reject": ("The bank (   ) his loan application.", "銀行は彼の融資申請を拒絶しました。"),
    "deny": ("He (   ) stealing the money.", "彼はお金を盗んだことを否定しました。"),
    "need": ("You (   ) a warm coat in winter.", "冬には暖かいコートが必要です。"),
    "lack": ("Many people (   ) enough sleep.", "多くの人が十分な睡眠を欠いています。"),
    "propose": ("He (   ) a new way to solve the issue.", "彼は問題を解決する新しい方法を提案しました。"),
    "recommend": ("Can you (   ) a good restaurant near here?", "この近くの良いレストランを勧めてもらえますか？"),
    "advise": ("The doctor (   ) him to get more exercise.", "医者はもっと運動するよう忠告しました。"),
    "affect": ("Lack of sleep can (   ) your memory.", "睡眠不足は記憶力に影響します。"),
    "impact": ("Technology has strongly (   ) our daily lives.", "テクノロジーは日常生活に強い影響を与えています。"),
    "inspire": ("Her speech (   ) many young people.", "彼女のスピーチは多くの若者を鼓舞しました。"),
    "understand": ("Do you (   ) what I am saying?", "言っていることを理解できますか？"),
    "comprehend": ("The book was too difficult for me to (   ).", "本は難しすぎて理解できませんでした。"),
    "grasp": ("It took me a while to (   ) the main idea.", "要点を把握するのに時間がかかりました。"),
    "realize": ("I didn't (   ) how late it was.", "こんなに遅い時間だとは気づきませんでした。"),
    "recognize": ("I didn't (   ) him with his new haircut.", "新しい髪型の彼を誰だか認識できませんでした。"),
    "remember": ("Please (   ) to lock the door when you leave.", "出かけるときは鍵をかけるのを覚えていてください。"),
    "recall": ("I cannot (   ) his exact words.", "彼の正確な言葉を思い出すことができません。"),
    "memorize": ("Actors have to (   ) many lines.", "俳優はたくさんのセリフを暗記しなければなりません。"),
    "remind": ("Please (   ) me to call my mom tonight.", "今夜母に電話するのを思い出させてください。"),
    "prevent": ("Washing hands helps (   ) colds.", "手洗いは風邪を防ぐのに役立ちます。"),
    "avoid": ("We left early to (   ) heavy traffic.", "渋滞を避けるために早めに出発しました。"),
    "protect": ("Sunglasses (   ) your eyes from the sun.", "サングラスは太陽から目を守ります。"),
    "prohibit": ("The law (   ) driving without a license.", "法律は無免許運転を禁止しています。"),
    "forbid": ("My parents (   ) me from playing games at night.", "両親は夜のゲームを禁じています。"),
    "nature": ("I love walking in (   ) on weekends.", "週末に自然の中を歩くのが大好きです。"),
    "ecology": ("She studies marine (   ) at university.", "彼女は大学で海洋生態学を学んでいます。"),
    "pollution": ("Air (   ) is a big problem in large cities.", "大気汚染は大都市における大きな問題です。"),
    "climate": ("This region has a mild and pleasant (   ).", "その地域は温暖で快適な気候です。"),
    "international": ("English is an (   ) language.", "英語は国際的な言語です。"),
    "worldwide": ("The singer has millions of fans (   ).", "その歌手には世界中に何百万ものファンがいます。"),
    "universal": ("Music is often called a (   ) language.", "音楽は普遍的な言語と呼ばれます。"),
    "domestic": ("The airline offers both (   ) and international flights.", "国内線と国際線の両方を運行しています。"),
    "resolution": ("The UN passed a peaceful (   ).", "国連は平和的解決案を可決しました。"),
    "remedy": ("Honey and lemon is a good home (   ) for a sore throat.", "喉に良い家庭薬です。"),
    "measure": ("The government took strict (   ) to stop the virus.", "政府は厳しい対策を取りました。"),
    "problem": ("Let's work together to solve this (   ).", "この問題を解決するために協力しましょう。"),
    "issue": ("Education is an important social (   ).", "教育は重要な社会的論点です。"),
    "trouble": ("He had (   ) finding the train station.", "彼は駅を見つけるのに苦労しました。"),
    "crisis": ("The country faced a major financial (   ).", "その国は大きな財政危機に直面しました。"),
    "obstacle": ("Lack of money was a big (   ) to their plan.", "資金不足が計画の大きな障害でした。"),
    "achievement": ("Winning the gold medal was a great (   ).", "金メダル獲得は素晴らしい業績でした。"),
    "accomplishment": ("Graduating from college is a proud (   ).", "大学卒業は誇らしい偉業です。"),
    "triumph": ("The team celebrated their (   ) in the final.", "チームは決勝での勝利を祝いました。"),
    "prosperity": ("Peace brings (   ) to the nation.", "平和は国家に繁栄をもたらします。"),
    "failure": ("Don't be afraid of (   ); learn from it.", "失敗を恐れず、そこから学びましょう。"),
    "defeat": ("The team suffered a painful (   ).", "チームは痛い敗北を喫しました。"),
    "mistake": ("Everyone makes a (   ) sometimes.", "誰しも時々は間違いを犯します。"),
    "error": ("There is a spelling (   ) in this sentence.", "この文にはスペルミスがあります。"),
    "fault": ("It wasn't your (   ) that we were late.", "私たちが遅れたのはあなたのせいではありません。"),
    "finance": ("She works in the department of (   ).", "彼女は財務部門で働いています。"),
    "market": ("We buy fresh vegetables at the local (   ).", "地元の市場で新鮮な野菜を買います。"),
    "trade": ("International (   ) is growing rapidly.", "国際貿易は急速に成長しています。"),
    "industry": ("The car (   ) employs many workers.", "自動車産業は多くの労働者を雇っています。"),
    "result": ("What was the (   ) of your blood test?", "血液検査の結果はどうでしたか？"),
    "outcome": ("We are waiting for the (   ) of the election.", "選挙の結果を待っています。"),
    "consequence": ("Every action has a (   ).", "すべての行動には結果が伴います。"),
    "effect": ("The medicine had an immediate (   ).", "その薬には即効性がありました。"),
    "reason": ("Tell me the (   ) why you are late.", "遅れた理由を教えてください。"),
    "cause": ("Smoking is a major (   ) of lung disease.", "喫煙は肺疾患の主要な原因です。"),
    "motive": ("Police are still looking for a (   ).", "警察は依然として動機を探しています。"),
    "purpose": ("What is the (   ) of your visit to Japan?", "来日の目的は何ですか？"),
    "factor": ("Diet is an important (   ) in good health.", "食生活は健康において重要な要因です。"),
    "advantage": ("Being able to speak English is a big (   ).", "英語が話せることは大きな利点です。"),
    "benefit": ("Regular exercise has many health (   ).", "定期的な運動には多くの健康上の利点があります。"),
    "merit": ("Each plan has its own (   ) and demerits.", "各プランには長所と短所があります。"),
    "profit": ("The company made a huge (   ) this year.", "会社は今年莫大な利益を上げました。"),
    "disadvantage": ("Living far from the station is a (   ).", "駅から遠いことは不利な点です。"),
    "drawback": ("The only (   ) of this phone is its high price.", "この携帯の唯一の欠点は価格が高いことです。"),
    "weakness": ("Everyone has strengths and (   ).", "誰にも長所と短所があります。"),
    "shortcoming": ("He is aware of his own (   ).", "彼は自分の短所を自覚しています。"),
    "way": ("Can you show me the (   ) to the library?", "図書館への道を教えてくれますか？"),
    "method": ("This is a very effective teaching (   ).", "これは非常に効果的な指導方法です。"),
    "means": ("The subway is a fast (   ) of transport.", "地下鉄は素早い移動手段です。"),
    "approach": ("We need a new (   ) to solve this problem.", "新しいアプローチが必要です。"),
    "manner": ("She spoke in a polite and gentle (   ).", "彼女は礼儀正しく穏やかな態度で話しました。"),
    "area": ("There are many parks in this (   ).", "この地域にはたくさんの公園があります。"),
    "region": ("This (   ) is famous for growing apples.", "この地方がりんご栽培で有名です。"),
    "district": ("Shinjuku is a busy business (   ) in Tokyo.", "新宿は東京の忙しい商業地区です。"),
    "zone": ("You cannot park in a no-parking (   ).", "駐車禁止ゾーンに車は止められません。"),
    "territory": ("Wild animals often mark their (   ).", "野生動物は自分の領域に印をつけます。"),
    "fruit": ("Apples and oranges are my favorite (   ).", "りんごとオレンジが一番好きな果物です。"),
    "orange": ("I drank a glass of fresh (   ) juice.", "新鮮なオレンジジュースを飲みました。"),
    "grape": ("These purple (   ) are very sweet.", "この紫色のぶどうはとても甘いです。"),
    "peach": ("A ripe (   ) smells wonderful.", "熟したももは素晴らしい香りがします。"),
    "puppy": ("Our new (   ) loves to play with a ball.", "新しい子犬はボール遊びが大好きです。"),
    "pet": ("Do you have any (   ) at home?", "家に何かペットを飼っていますか？"),
    "companion": ("A dog is a loyal (   ) for humans.", "犬は人間にとって忠実な相棒です。"),
    "kitten": ("The tiny (   ) was drinking milk.", "小さな子猫がミルクを飲んでいました。"),
    "animal": ("Lions are wild (   ) that live in Africa.", "ライオンはアフリカに住む野生動物です。"),
    "give up": ("Never (   ) on your dreams!", "夢を決して諦めないでください！"),
    "abandon": ("They had to (   ) the sinking ship.", "沈む船を放棄しなければなりませんでした。"),
    "surrender": ("The soldiers refused to (   ).", "兵士たちは降伏を拒みました。"),
    "look for": ("I am trying to (   ) my lost keys.", "失くした鍵を探そうとしています。"),
    "search for": ("Police are (   ) the missing child.", "警察が行方不明の子どもを捜索しています。"),
    "seek": ("Many people (   ) happiness in life.", "多くの人が人生の幸せを求めます。"),
    "hunt for": ("Owls (   ) mice at night.", "フクロウは夜にネズミを狩ります。"),
    "take care of": ("Please (   ) yourself while I am away.", "留守の間、体に気をつけてください。"),
    "look after": ("She has to (   ) her younger brother today.", "彼女は弟の世話をしなければなりません。"),
    "attend to": ("A nurse will (   ) your injury soon.", "看護師がすぐに怪我の手当てをしてくれます。"),
    "put off": ("Don't (   ) your homework until tomorrow.", "宿題を明日まで先延ばしにしないでください。"),
    "postpone": ("We decided to (   ) the picnic because of rain.", "雨のためピクニックを延期することにしました。"),
    "delay": ("Heavy traffic (   ) our arrival by an hour.", "渋滞で到着が1時間遅れました。"),
    "defer": ("Let's (   ) the decision until next week.", "決定を来週まで見合わせましょう。"),
    "call off": ("They had to (   ) the baseball game due to snow.", "雪のため野球の試合を中止しなければなりませんでした。"),
    "cancel": ("I need to (   ) my dentist appointment.", "歯医者の予約をキャンセルする必要があります。"),
    "turn up": ("He didn't (   ) at the party last night.", "昨夜彼はパーティーに現れませんでした。"),
    "appear": ("A rainbow (   ) in the sky after the rain.", "雨の後、空に虹が現れました。"),
    "arrive": ("What time does the train (   ) in Tokyo?", "電車は何時に東京に到着しますか？"),
    "show up": ("She always (   ) late for meetings.", "彼女はいつも会議に遅れて姿を現します。"),
    "get over": ("It took him weeks to (   ) the flu.", "インフルエンザから回復するのに何週間もかかりました。"),
    "overcome": ("She worked hard to (   ) her shyness.", "内気さを克服するために懸命に努力しました。"),
    "recover from": ("He is slowly (   ) his surgery.", "彼は手術からゆっくりと回復しています。"),
    "depend on": ("Our plans (   ) the weather tomorrow.", "計画は明日の天気次第です。"),
    "rely on": ("You can always (   ) me for help.", "助けが必要なときはいつでも私を頼ってください。"),
    "count on": ("I know I can (   ) you to keep a secret.", "秘密を守ってくれると当てにしています。"),
    "trust": ("It is important to (   ) your friends.", "友達を信頼することは重要です。"),
    "run out of": ("We have (   ) milk, so I will buy some.", "牛乳を切らしてしまったので買ってきます。"),
    "exhaust": ("The long climb completely (   ) us.", "長い登りで完全に疲れ果てました。"),
    "keep up with": ("He walked so fast that I couldn't (   ) him.", "彼が速く歩いたのでついていけませんでした。"),
    "catch up with": ("I need to study hard to (   ) the rest of the class.", "クラスの残りに追いつくために猛勉強が必要です。"),
    "keep pace with": ("Technology changes so fast that it's hard to (   ) it.", "技術の変化のスピードについていくのは難しいです。")
}

# 関連語グループ（全網羅版）
RELATED_WORD_GROUPS = [
    [("selfish", "利己的な"), ("selfishness", "利己主義・身勝手"), ("selfishly", "利己的に・勝手に")],
    [("success", "成功"), ("successful", "成功した"), ("succeed", "成功する"), ("successfully", "首尾よく・うまく")],
    [("economy", "経済"), ("economic", "経済の"), ("economical", "経済的な・節約になる"), ("economize", "節約する")],
    [("influence", "影響"), ("influential", "影響力のある")],
    [("environment", "環境"), ("environmental", "環境の"), ("environmentally", "環境的に")],
    [("differ", "異なる"), ("different", "違った"), ("difference", "違い"), ("differently", "異なって")],
    [("create", "創造する"), ("creation", "創造・作品"), ("creative", "創造的な"), ("creativity", "創造性"), ("creature", "生き物")],
    [("decide", "決める"), ("decision", "決定"), ("decisive", "決定的な・断固とした")],
    [("express", "表現する"), ("expression", "表現・表情"), ("expressive", "表現力豊かな")],
    [("attract", "惹きつける"), ("attraction", "魅力・アトラクション"), ("attractive", "魅力的な")],
    [("happy", "うれしい"), ("glad", "うれしい"), ("cheerful", "陽気な"), ("joyful", "喜びにあふれた"), ("delighted", "大喜びした")],
    [("sad", "悲しい"), ("sorrowful", "悲嘆に暮れた"), ("unhappy", "不幸な"), ("gloomy", "憂鬱な"), ("depressed", "落ち込んだ")],
    [("angry", "怒った"), ("mad", "怒った"), ("furious", "激怒した"), ("annoyed", "イライラした"), ("irritated", "腹を立てた")],
    [("afraid", "恐れて"), ("scared", "怖がって"), ("frightened", "おびえた"), ("terrified", "恐怖に襲われた"), ("anxious", "不安な")],
    [("tired", "疲れた"), ("exhausted", "疲れ果てた"), ("weary", "くたびれた"), ("fatigued", "疲労した")],
    [("surprised", "驚いた"), ("amazed", "びっくりした"), ("astonished", "驚愕した"), ("shocked", "ショックを受けた")],
    [("big", "大きい"), ("large", "大きい"), ("huge", "巨大な"), ("enormous", "莫大な"), ("giant", "巨大な"), ("vast", "広大な")],
    [("small", "小さい"), ("little", "小さい"), ("tiny", "非常に小さな"), ("compact", "小型の"), ("minor", "わずかな")],
    [("many", "多くの"), ("numerous", "多数の"), ("countless", "無数の"), ("abundant", "豊富な"), ("plenty", "十分な")],
    [("important", "重要な"), ("significant", "重要な"), ("essential", "不可欠な"), ("crucial", "極めて重要な"), ("vital", "極めて重要な")],
    [("difficult", "難しい"), ("hard", "難しい"), ("tough", "困難な"), ("challenging", "やりがいのある"), ("complicated", "複雑な")],
    [("easy", "簡単な"), ("simple", "単純な"), ("effortless", "楽な"), ("plain", "明白な")],
    [("famous", "有名な"), ("well-known", "よく知られた"), ("prominent", "著名な"), ("renowned", "名高い")],
    [("strange", "奇妙な"), ("weird", "変な"), ("odd", "奇妙な"), ("peculiar", "独特の"), ("unusual", "珍しい")],
    [("correct", "正しい"), ("accurate", "正確な"), ("exact", "精密な"), ("precise", "正確な"), ("proper", "適切な")],
    [("fast", "速い"), ("quick", "素早い"), ("rapid", "急速な"), ("swift", "迅速な"), ("prompt", "即座の")],
    [("slow", "遅い"), ("gradual", "徐々の"), ("sluggish", "のろまな"), ("delayed", "遅れた")],
    [("modern", "現代の"), ("contemporary", "現代の"), ("current", "現在の"), ("recent", "最近の"), ("latest", "最新の")],
    [("ancient", "古代の"), ("antique", "骨董の"), ("historic", "歴史的な"), ("traditional", "伝統的な")],
    [("think", "考える"), ("consider", "よく考える"), ("regard", "みなす"), ("suppose", "推測する"), ("reflect", "熟考する")],
    [("say", "言う"), ("state", "述べる"), ("mention", "言及する"), ("remark", "発言する"), ("declare", "宣言する")],
    [("ask", "尋ねる"), ("inquire", "問い合わせる"), ("request", "要請する"), ("demand", "要求する"), ("beg", "懇願する")],
    [("answer", "答える"), ("reply", "返事をする"), ("respond", "応答する"), ("react", "反応する")],
    [("show", "示す"), ("display", "展示する"), ("exhibit", "展示する"), ("demonstrate", "実証する"), ("reveal", "明らかにする")],
    [("hide", "隠す"), ("conceal", "隠す"), ("cover", "覆う"), ("mask", "隠す")],
    [("help", "助ける"), ("assist", "支援する"), ("support", "支える"), ("aid", "援助する"), ("rescue", "救助する")],
    [("make", "作る"), ("create", "創造する"), ("produce", "生産する"), ("manufacture", "製造する"), ("construct", "建設する")],
    [("destroy", "破壊する"), ("ruin", "台無しにする"), ("damage", "損害を与える"), ("demolish", "取り壊す"), ("collapse", "崩壊する")],
    [("change", "変える"), ("alter", "変える"), ("modify", "修正する"), ("transform", "変形させる"), ("shift", "移す")],
    [("improve", "改善する"), ("enhance", "高める"), ("develop", "発展させる"), ("progress", "進歩する"), ("advance", "前進する")],
    [("increase", "増える"), ("rise", "上がる"), ("grow", "成長する"), ("expand", "拡大する"), ("boost", "押し上げる")],
    [("decrease", "減る"), ("reduce", "減らす"), ("decline", "減少する"), ("drop", "落ちる"), ("shrink", "縮む")],
    [("start", "始める"), ("begin", "始める"), ("launch", "開始する"), ("initiate", "着手する"), ("commence", "開始する")],
    [("stop", "止める"), ("cease", "やめる"), ("halt", "停止する"), ("quit", "やめる"), ("suspend", "一時停止する")],
    [("get", "得る"), ("obtain", "手に入れる"), ("acquire", "習得する"), ("gain", "得る"), ("earn", "稼ぐ")],
    [("give", "与える"), ("provide", "提供する"), ("supply", "供給する"), ("offer", "申し出る"), ("grant", "授与する")],
    [("use", "使う"), ("utilize", "活用する"), ("employ", "用いる"), ("apply", "適用する"), ("consume", "消費する")],
    [("choose", "選ぶ"), ("select", "選択する"), ("pick", "選び出す"), ("opt", "選ぶ"), ("elect", "選出する")],
    [("allow", "許可する"), ("permit", "許可する"), ("approve", "承認する"), ("accept", "受け入れる"), ("admit", "認める")],
    [("refuse", "断る"), ("reject", "拒絶する"), ("deny", "否定する"), ("turn down", "却下する")],
    [("require", "必要とする"), ("need", "必要とする"), ("lack", "欠いている"), ("necessitate", "必要とする")],
    [("suggest", "提案する"), ("propose", "提案する"), ("recommend", "勧める"), ("advise", "忠告する")],
    [("influence", "影響を与える"), ("affect", "影響する"), ("impact", "強い影響を与える"), ("inspire", "鼓舞する")],
    [("understand", "理解する"), ("comprehend", "理解する"), ("grasp", "把握する"), ("realize", "悟る"), ("recognize", "認識する")],
    [("remember", "覚えている"), ("recall", "思い出す"), ("memorize", "暗記する"), ("remind", "思い出させる")],
    [("prevent", "防ぐ"), ("avoid", "避ける"), ("protect", "守る"), ("prohibit", "禁止する"), ("forbid", "禁じる")],
    [("environment", "環境"), ("nature", "自然"), ("ecology", "生態系"), ("pollution", "汚染"), ("climate", "気候")],
    [("global", "地球規模の"), ("international", "国際的な"), ("worldwide", "世界的な"), ("universal", "普遍的な"), ("domestic", "国内の")],
    [("solution", "解決策"), ("resolution", "解決"), ("remedy", "治療法"), ("measure", "対策")],
    [("problem", "問題"), ("issue", "論点"), ("trouble", "困難"), ("crisis", "危機"), ("obstacle", "障害")],
    [("success", "成功"), ("achievement", "達成"), ("accomplishment", "偉業"), ("triumph", "勝利"), ("prosperity", "繁栄")],
    [("failure", "失敗"), ("defeat", "敗北"), ("mistake", "間違い"), ("error", "誤り"), ("fault", "過失")],
    [("economy", "経済"), ("finance", "財政"), ("market", "市場"), ("trade", "貿易"), ("industry", "産業")],
    [("result", "結果"), ("outcome", "成果"), ("consequence", "重大な結果"), ("effect", "効果")],
    [("reason", "理由"), ("cause", "原因"), ("motive", "動機"), ("purpose", "目的"), ("factor", "要因")],
    [("advantage", "利点"), ("benefit", "利益"), ("merit", "長所"), ("profit", "収益")],
    [("disadvantage", "不利な点"), ("drawback", "欠点"), ("weakness", "弱点"), ("shortcoming", "短所")],
    [("way", "方法"), ("method", "方法"), ("means", "手段"), ("approach", "取り組み"), ("manner", "作法")],
    [("area", "地域"), ("region", "地方"), ("district", "地区"), ("zone", "地帯"), ("territory", "領土")],
    [("apple", "りんご"), ("fruit", "果物"), ("orange", "オレンジ"), ("grape", "ぶどう"), ("peach", "もも")],
    [("dog", "いぬ"), ("puppy", "子犬"), ("pet", "ペット"), ("companion", "仲間")],
    [("cat", "ねこ"), ("kitten", "子猫"), ("animal", "動物"), ("creature", "生き物")],
    [("give up", "諦める"), ("abandon", "放棄する"), ("quit", "やめる"), ("surrender", "降伏する")],
    [("look for", "探す"), ("search for", "捜す"), ("seek", "探し求める"), ("hunt for", "捜索する")],
    [("take care of", "世話をする"), ("look after", "世話をする"), ("cared for", "大切にされる"), ("attend to", "対処する")],
    [("put off", "延期する"), ("postpone", "延期する"), ("delay", "遅らせる"), ("defer", "見合わせる")],
    [("call off", "中止する"), ("cancel", "取り消す"), ("abandon", "中止する")],
    [("turn up", "現れる"), ("appear", "現れる"), ("arrive", "到着する"), ("show up", "姿を現す")],
    [("get over", "乗り越える"), ("overcome", "克服する"), ("recover from", "回復する")],
    [("depend on", "次第である"), ("rely on", "頼る"), ("count on", "当てにする"), ("trust", "信頼する")],
    [("run out of", "切らす"), ("exhaust", "使い果たする"), ("consume", "消費する")],
    [("keep up with", "ついていく"), ("catch up with", "追いつく"), ("keep pace with", "歩調を合わせる")]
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

# ── セッション状態の初期化 ──
if "vocabulary" not in st.session_state:
    vocab, stamps, answered, correct, wrongs = load_data()
    st.session_state.vocabulary = vocab
    st.session_state.stamped_dates = stamps
    st.session_state.stats_total_answered = answered
    st.session_state.stats_total_correct = correct
    st.session_state.wrong_words = wrongs

if "wrong_words" not in st.session_state:
    st.session_state.wrong_words = []
if "last_added_word" not in st.session_state:
    st.session_state.last_added_word = None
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
    "❌ 間違えた問題の復習",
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
        play_sound("stamp")
        today_str = date.today().isoformat()
        if today_str not in st.session_state.stamped_dates:
            st.session_state.stamped_dates.append(today_str)
            st.session_state.stamped_dates.sort()
            save_data()
            st.success("★ 本日の学習スタンプを獲得しました！")
            st.rerun()
        else:
            st.info("本日のスタンプはすでに獲得済みです！")

    # スタンプカレンダー（スマホ対応レスポンシブHTML表示）
    st.markdown("### 📅 学習スタンプカレンダー")
    now = date.today()
    cal = calendar.monthcalendar(now.year, now.month)
    stamped_set = set(st.session_state.stamped_dates)
    
    cal_html = f"""
    <div style="overflow-x: auto; background-color: #111; padding: 10px; border-radius: 8px; border: 1px solid #333;">
        <div style="text-align: center; font-weight: bold; margin-bottom: 8px; color: #fff;">{now.year}年 {now.month}月</div>
        <table style="width: 100%; border-collapse: collapse; text-align: center; color: #fff; font-size: 14px;">
            <tr>
                <th style="color: #ff69b4;">月</th><th>火</th><th>水</th><th>木</th><th>金</th><th>土</th><th style="color: #00ced1;">日</th>
            </tr>
    """
    for week in cal:
        cal_html += "<tr>"
        for day in week:
            if day == 0:
                cal_html += "<td style='padding: 6px; color: #555;'>-</td>"
            else:
                d_str = f"{now.year}-{now.month:02d}-{day:02d}"
                if d_str in stamped_set:
                    cal_html += f"<td style='padding: 6px; background-color: #1e4620; border-radius: 4px; color: #52b788; font-weight: bold;'>🌟<br>{day}</td>"
                else:
                    cal_html += f"<td style='padding: 6px;'>{day}</td>"
        cal_html += "</tr>"
    cal_html += "</table></div>"
    
    st.markdown(cal_html, unsafe_allow_html=True)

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
                play_sound("click")
                st.session_state.slang_index = (st.session_state.slang_index - 1) % len(unlocked_topics)
                st.rerun()
        with col2:
            if st.button("次のトピック ▶"):
                play_sound("click")
                st.session_state.slang_index = (st.session_state.slang_index + 1) % len(unlocked_topics)
                st.rerun()
                
        t_key = current_topic["title"].lower()
        if t_key not in st.session_state.vocabulary:
            if st.button("＋ このトピックを単語帳に追加する"):
                play_sound("click")
                st.session_state.vocabulary[t_key] = current_topic["meaning"].replace("「", "").replace("」", "").split("／")[0]
                save_data()
                st.success(f"「{current_topic['title']}」を単語帳に追加しました！")
                st.rerun()

# ── クイズ処理 ──
def run_quiz(quiz_type, target_words=None):
    vocab = st.session_state.vocabulary
    
    if target_words is None:
        words = list(vocab.keys())
    else:
        words = target_words

    if len(words) < 4 and quiz_type != "spelling" and target_words is None:
        st.warning("クイズを始めるには、単語が4つ以上必要です。")
        return
    elif len(words) == 0:
        st.info("現在、対象となる単語がありません！")
        return

    if st.session_state.quiz_state is None:
        if quiz_type == "fill_blank":
            words = [w for w in words if w.lower() in EXAMPLE_SENTENCES]
            if not words:
                st.warning("穴埋め問題に対応する例文データがありません。")
                return
        random.shuffle(words)
        st.session_state.quiz_words = words[:min(5, len(words))]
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
            correct_meaning = vocab.get(current_word, "意味不明")

            st.write(f"**第 {idx + 1} 問 / 全 {len(words)} 問**")

            # フィードバック表示エリア
            if "last_result" in st.session_state:
                if st.session_state.last_result == "correct":
                    st.success("🎉 正解です！素晴らしい！")
                else:
                    st.error(f"❌ 不正解... 正解は 「{st.session_state.last_correct_ans}」 でした。")
                
                if st.button("次へ進む ➔", use_container_width=True):
                    play_sound("click")
                    del st.session_state.last_result
                    st.session_state.quiz_index += 1
                    st.rerun()
                return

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
                            play_sound("correct")
                            st.session_state.quiz_score += 1
                            st.session_state.stats_total_correct += 1
                            st.session_state.last_result = "correct"
                            if current_word in st.session_state.wrong_words:
                                st.session_state.wrong_words.remove(current_word)
                        else:
                            play_sound("wrong")
                            st.session_state.last_result = "wrong"
                            st.session_state.last_correct_ans = f"{current_word.upper()} : {correct_meaning}"
                            if current_word not in st.session_state.wrong_words:
                                st.session_state.wrong_words.append(current_word)
                        save_data()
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
                            play_sound("correct")
                            st.session_state.quiz_score += 1
                            st.session_state.stats_total_correct += 1
                            st.session_state.last_result = "correct"
                            if current_word in st.session_state.wrong_words:
                                st.session_state.wrong_words.remove(current_word)
                        else:
                            play_sound("wrong")
                            st.session_state.last_result = "wrong"
                            st.session_state.last_correct_ans = f"{correct_choice}"
                            if current_word not in st.session_state.wrong_words:
                                st.session_state.wrong_words.append(current_word)
                        save_data()
                        st.rerun()

            elif quiz_type == "spelling":
                st.markdown(f"### 意味: {correct_meaning}")
                user_input = st.text_input("英単語を入力してください（半角）", key=f"spell_{idx}")
                if st.button("回答する"):
                    play_sound("click")
                    st.session_state.stats_total_answered += 1
                    if user_input.strip().lower() == current_word.lower():
                        play_sound("correct")
                        st.session_state.quiz_score += 1
                        st.session_state.stats_total_correct += 1
                        st.session_state.last_result = "correct"
                        if current_word in st.session_state.wrong_words:
                            st.session_state.wrong_words.remove(current_word)
                    else:
                        play_sound("wrong")
                        st.session_state.last_result = "wrong"
                        st.session_state.last_correct_ans = f"{current_word.upper()}"
                        if current_word not in st.session_state.wrong_words:
                            st.session_state.wrong_words.append(current_word)
                    save_data()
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
                            play_sound("correct")
                            st.session_state.quiz_score += 1
                            st.session_state.stats_total_correct += 1
                            st.session_state.last_result = "correct"
                            if current_word in st.session_state.wrong_words:
                                st.session_state.wrong_words.remove(current_word)
                        else:
                            play_sound("wrong")
                            st.session_state.last_result = "wrong"
                            st.session_state.last_correct_ans = f"{correct_choice}"
                            if current_word not in st.session_state.wrong_words:
                                st.session_state.wrong_words.append(current_word)
                        save_data()
                        st.rerun()
        else:
            st.session_state.quiz_state = "result"
            st.rerun()

    elif st.session_state.quiz_state == "result":
        st.success("クイズ終了！お疲れ様でした！")
        st.write(f"**スコア: {st.session_state.quiz_score} / {len(st.session_state.quiz_words)} 問正解**")
        
        today_str = date.today().isoformat()
        if today_str not in st.session_state.stamped_dates:
            play_sound("stamp")
            st.session_state.stamped_dates.append(today_str)
            st.session_state.stamped_dates.sort()
            save_data()
            st.balloons()

        if st.button("ホームに戻る"):
            play_sound("click")
            if "last_result" in st.session_state:
                del st.session_state.last_result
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

elif menu == "❌ 間違えた問題の復習":
    st.subheader("❌ 間違えた問題の復習（間違い直し）")
    if not st.session_state.wrong_words:
        st.info("現在、復習が必要な間違えた単語はありません！素晴らしいです！")
    else:
        st.write(f"現在、復習リストに **{len(st.session_state.wrong_words)} 語** 登録されています。")
        run_quiz("normal", target_words=st.session_state.wrong_words)

elif menu == "単語を追加する":
    st.subheader("➕ 新しい単語の追加")
    
    with st.form("add_word_form"):
        new_eng = st.text_input("英語 / 熟語").strip().lower()
        new_jp = st.text_input("意味").strip()
        submitted = st.form_submit_button("追加する")

    if submitted:
        if new_eng and new_jp:
            play_sound("click")
            st.session_state.vocabulary[new_eng] = new_jp
            st.session_state.last_added_word = new_eng
            save_data()
            st.success(f"「{new_eng} : {new_jp}」を追加しました！")
        else:
            st.error("英語と意味の両方を入力してください。")

    # 関連語の自動提案
    last_added = st.session_state.get("last_added_word", None)
    if last_added and last_added in related_vocabulary_db:
        st.markdown("---")
        st.info(f"💡 「{last_added}」に関連する派生語・類義語があります！")
        for r_eng, r_jp in related_vocabulary_db[last_added]:
            if r_eng not in st.session_state.vocabulary:
                if st.button(f"追加: {r_eng} ({r_jp})", key=f"add_rel_{r_eng}"):
                    play_sound("click")
                    st.session_state.vocabulary[r_eng] = r_jp
                    save_data()
                    st.success(f"「{r_eng}」も追加しました！")
                    st.rerun()

elif menu == "登録単語の一覧・削除":
    st.subheader(f"📖 登録単語一覧 ({len(st.session_state.vocabulary)}語)")
    for eng, jp in sorted(st.session_state.vocabulary.items()):
        col1, col2 = st.columns([3, 1])
        col1.write(f"**{eng}** : {jp}")
        if col2.button("削除", key=f"del_{eng}"):
            play_sound("click")
            del st.session_state.vocabulary[eng]
            if eng in st.session_state.wrong_words:
                st.session_state.wrong_words.remove(eng)
            save_data()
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
    st.write(f"復習リスト（苦手な単語）: **{len(st.session_state.wrong_words)} 語**")