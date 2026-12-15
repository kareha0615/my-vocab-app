import calendar
from datetime import date, timedelta
import json
import os
import random
import subprocess
import tempfile
import threading
import tkinter as tk

streamlit
# 保存用ファイル名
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

vocabulary = dict(DEFAULT_VOCABULARY)

# 称号・ランク定義 (required_level: 1～6)
RANK_TIERS = [
    {"level": 1, "icon": "🌱", "title": "ビギナー学習者", "color": "#8FBC8F", "min_total": 0, "min_streak": 0},
    {"level": 2, "icon": "🥉", "title": "ブロンズチャレンジャー", "color": "#CD7F32", "min_total": 3, "min_streak": 3},
    {"level": 3, "icon": "🥈", "title": "シルバーマスター", "color": "#C0C0C0", "min_total": 7, "min_streak": 5},
    {"level": 4, "icon": "🥇", "title": "ゴールドエキスパート", "color": "#FFD700", "min_total": 14, "min_streak": 7},
    {"level": 5, "icon": "💎", "title": "プラチナプロフェッサー", "color": "#00CED1", "min_total": 30, "min_streak": 14},
    {"level": 6, "icon": "👑", "title": "レジェンド・ポリグロット", "color": "#FF69B4", "min_total": 60, "min_streak": 30},
]

# 豆知識・スラングデータベース（全50種・ランク解放条件付き）
SLANG_TRIVIA_DB = [
    # --- Rank 1 (ビギナー学習者 - 解放レベル 1) ---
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
        "required_level": 1,
        "title": "Break a leg",
        "meaning": "「がんばって！」「成功を祈る！」",
        "desc": "舞台や試験の前に「幸運を祈る！」と励ます時の定番フレーズです。",
        "example": "You'll do great in the game. Break a leg!"
    },
    {
        "required_level": 1,
        "title": "Hang in there",
        "meaning": "「諦めずにがんばって！」「踏ん張って！」",
        "desc": "つらい状況や試練に直面している友達を「くじけずに耐えてがんばれ！」と応援する表現です。",
        "example": "I know it's hard, but hang in there."
    },
    {
        "required_level": 1,
        "title": "It is what it is",
        "meaning": "「しょうがない」「仕方ないさ」",
        "desc": "変えられない出来事に対して「起きてしまったことは仕方ない」と受け入れる時の言葉です。",
        "example": "We lost the match, but it is what it is."
    },
    {
        "required_level": 1,
        "title": "My bad",
        "meaning": "「ごめん、俺のミス」「悪かった」",
        "desc": "I'm sorry よりもカジュアルで、ちょっとしたミスを軽く謝る時にネイティブが多用します。",
        "example": "Oh, I dropped your pen. My bad!"
    },
    {
        "required_level": 1,
        "title": "Vibe",
        "meaning": "「雰囲気」「ノリ」「空気感」",
        "desc": "カフェの居心地や音楽のノリなど、感覚的な「いい感じの雰囲気」を表す時に便利です。",
        "example": "This cafe has a really chill vibe."
    },

    # --- Rank 2 (ブロンズチャレンジャー - 解放レベル 2) ---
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
        "desc": "「本を叩く」ではなく、気合を入れて勉強を始める時に学生がよく使う熟語です。",
        "example": "I have an exam tomorrow, so I need to hit the books."
    },
    {
        "required_level": 2,
        "title": "Call it a day",
        "meaning": "「今日はここまでにする」「切り上げる」",
        "desc": "勉強や作業を「よし、今日は終わり！」と切り上げる時に使います。",
        "example": "We've studied for three hours. Let's call it a day."
    },
    {
        "required_level": 2,
        "title": "Under the weather",
        "meaning": "「ちょっと体調が悪い」「気分がすぐれない」",
        "desc": "I'm sick と言うほど重くはないけれど、なんだか体調がいまいちな時の表現です。",
        "example": "I'm feeling a bit under the weather today."
    },
    {
        "required_level": 2,
        "title": "Beats me",
        "meaning": "「さっぱりわからない」「お手上げだ」",
        "desc": "I don't know の代わりに使える、質問されたけど全然見当がつかない時のフレーズです。",
        "example": "Why is the train late? — Beats me!"
    },
    {
        "required_level": 2,
        "title": "On the same page",
        "meaning": "「意見が一致している」「共通認識を持っている」",
        "desc": "同じ本の同じページを開いているイメージから、お互いの考えが合っている時に使います。",
        "example": "Let's talk to make sure we're on the same page."
    },
    {
        "required_level": 2,
        "title": "I'm down",
        "meaning": "「いいね、賛成！」「俺も乗った！」",
        "desc": "down は「落ち込む」だけでなく、誘いに対して「ぜひ参加するよ！」と答える時の定番です。",
        "example": "Want to get pizza tonight? — Yeah, I'm down!"
    },
    {
        "required_level": 2,
        "title": "Salty",
        "meaning": "「根に持っている」「イライラしている」",
        "desc": "ゲームに負けたり嫌なことがあったりして、悔しがって不機嫌になっている様子を表します。",
        "example": "He's still salty about losing the video game."
    },
    {
        "required_level": 2,
        "title": "Gonna / Wanna / Gotta",
        "meaning": "「going to / want to 等の省略」",
        "desc": "テストでは減点されますが、実際の英会話や歌詞ではほぼ100%この短縮形で発音されます。",
        "example": "I gotta go now. See you later!"
    },
    {
        "required_level": 2,
        "title": "Rookie mistake",
        "meaning": "「初心者のミス」「初歩的な凡ミス」",
        "desc": "経験が浅い人がやりがちな、恥ずかしいけれど笑える失敗に対して使います。",
        "example": "Leaving my keys inside the locked car was a rookie mistake."
    },

    # --- Rank 3 (シルバーマスター - 解放レベル 3) ---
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
        "required_level": 3,
        "title": "Flex",
        "meaning": "「自慢する」「見せびらかす」",
        "desc": "もともとは筋肉を誇示する意味でしたが、今では持ち物や実績を自慢する時に使われます。",
        "example": "Stop flexing your new sneakers!"
    },
    {
        "required_level": 3,
        "title": "Low-key",
        "meaning": "「ひそかに」「ちょっとだけ」「実は」",
        "desc": "大げさではなく控えめに、あるいは「実はちょっと〜なんだよね」というニュアンスで使います。",
        "example": "I'm low-key excited for tomorrow's trip."
    },
    {
        "required_level": 3,
        "title": "High-key",
        "meaning": "「めっちゃ」「隠さずに」「ガチで」",
        "desc": "Low-key の逆で、隠しきれないほど強い気持ちやテンションを表すスラングです。",
        "example": "I high-key love this new song!"
    },
    {
        "required_level": 3,
        "title": "Cut corners",
        "meaning": "「手抜きをする」「手間を省く」",
        "desc": "角をショートカットすることから、楽をするために大事な手順を省くという意味になります。",
        "example": "Don't cut corners when you build a house."
    },
    {
        "required_level": 3,
        "title": "Bite the bullet",
        "meaning": "「嫌なことを我慢してやり遂げる」「腹をくくる」",
        "desc": "昔、麻酔なしで手術する際に弾丸を噛んで痛みに耐えたことが由来の表現です。",
        "example": "I hate dentists, but I'll bite the bullet and go."
    },
    {
        "required_level": 3,
        "title": "Spill the beans",
        "meaning": "「秘密をうっかり喋ってしまう」",
        "desc": "古代ギリシャの投票豆をこぼした話が由来とされる、秘密をばらす定番イディオムです。",
        "example": "Don't spill the beans about the surprise party."
    },
    {
        "required_level": 3,
        "title": "Burn the midnight oil",
        "meaning": "「夜遅くまでがんばって勉強・作業する」",
        "desc": "昔、夜中にランプのオイルを燃やして明かりをとっていた名残の熟語です。",
        "example": "She burned the midnight oil to finish her essay."
    },
    {
        "required_level": 3,
        "title": "Hit the nail on the head",
        "meaning": "「図星を突く」「言い得て妙である」",
        "desc": "釘の頭をハンマーで一発で正確に打つことから、核心を突いた発言をした時に使います。",
        "example": "Your analysis hit the nail on the head."
    },

    # --- Rank 4 (ゴールドエキスパート - 解放レベル 4) ---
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
        "desc": "ヤギではなく頭文字をとった言葉で、スポーツ選手やアーティストを絶賛する時に使います。",
        "example": "Michael Jordan is the GOAT of basketball."
    },
    {
        "required_level": 4,
        "title": "Cost an arm and a leg",
        "meaning": "「めちゃくちゃ高い」「高価である」",
        "desc": "腕と足を差し出すほど価値がある＝非常に高額であることをユーモラスに表します。",
        "example": "That new gaming PC costs an arm and a leg."
    },
    {
        "required_level": 4,
        "title": "Let the cat out of the bag",
        "meaning": "「うっかり秘密をバラす」",
        "desc": "サプライズパーティーの計画などを、間違えて本人に言ってしまう時などに使います。",
        "example": "Who let the cat out of the bag about the party?"
    },
    {
        "required_level": 4,
        "title": "Cap / No cap",
        "meaning": "「ウソ・盛りすぎ / マジで・ガチで」",
        "desc": "若者の間で大人気のスラング。No cap は「本当に、ウソ偽りなく」という意味です。",
        "example": "That was the best movie ever, no cap."
    },
    {
        "required_level": 4,
        "title": "Throw shade",
        "meaning": "「遠回しにディる」「冷たい態度をとる」",
        "desc": "公にではなく、皮肉な発言や態度で誰かをさりげなく批判・侮辱する時に使います。",
        "example": "Why is she throwing shade at him today?"
    },
    {
        "required_level": 4,
        "title": "Add fuel to the fire",
        "meaning": "「火に油を注ぐ」「事態を悪化させる」",
        "desc": "燃えている火にさらに燃料をくべて、状況をさらに悪くするお馴染みの表現です。",
        "example": "Argue back will just add fuel to the fire."
    },
    {
        "required_level": 4,
        "title": "Actions speak louder than words",
        "meaning": "「口先だけでなく行動で示せ」",
        "desc": "言葉で「やる」と言うよりも、実際の行動や結果こそが真実を語るという格言です。",
        "example": "Don't just promise; actions speak louder than words."
    },
    {
        "required_level": 4,
        "title": "Blessing in disguise",
        "meaning": "「一見不運に見えて、実はありがたいこと」",
        "desc": "最初は最悪だと思った出来事が、後になって良い結果をもたらすことの例えです。",
        "example": "Missing that flight turned out to be a blessing in disguise."
    },
    {
        "required_level": 4,
        "title": "The ball is in your court",
        "meaning": "「次はあなたの番です（あなたが決定して）」",
        "desc": "テニスなどで相手コートに球を返した状態から、次は相手が返球・決断すべきだという意味です。",
        "example": "I've made my offer; now the ball is in your court."
    },

    # --- Rank 5 (プラチナプロフェッサー - 解放レベル 5) ---
    {
        "required_level": 5,
        "title": "Double negative (Ain't got no...)",
        "meaning": "「強調のための二重否定」",
        "desc": "文法テストでは誤りですが、洋楽や映画では「〜なんて全くない」と強調する口語表現です。",
        "example": "I ain't got no time for that!"
    },
    {
        "required_level": 5,
        "title": "Steal someone's thunder",
        "meaning": "「人の手柄を横取りする」「人の見せ場を奪う」",
        "desc": "他人のアイデアや発表の直前に自分の話題を出して、注目をすべて奪うことを指します。",
        "example": "Please don't announce your news today and steal my thunder."
    },
    {
        "required_level": 5,
        "title": "A dime a dozen",
        "meaning": "「どこにでもある」「ありふれていて価値が低い」",
        "desc": "1ダースで10セント（非常に安価）で買えるほど、どこにでも転がっているものを表します。",
        "example": "Good ideas are a dime a dozen; execution is what matters."
    },
    {
        "required_level": 5,
        "title": "Cut to the chase",
        "meaning": "「要点を言う」「単刀直入に話す」",
        "desc": "昔の退屈なアクション映画で、前置きを飛ばしてスリリングな追跡シーン（chase）に飛びろ、が由来です。",
        "example": "Let's cut to the chase—how much will this cost?"
    },
    {
        "required_level": 5,
        "title": "Get out of hand",
        "meaning": "「手がつけられなくなる」「収拾がつかなくなる」",
        "desc": "コントロールの範囲（手の中）から物事が外れて、大暴走してしまう状態を表します。",
        "example": "The party got completely out of hand."
    },
    {
        "required_level": 5,
        "title": "Rule of thumb",
        "meaning": "「経験則」「だいたいの目安」",
        "desc": "厳密な計算ではなく、長年の経験や大まかな基準に基づく実用的なルールを指します。",
        "example": "As a rule of thumb, bake it for 30 minutes."
    },
    {
        "required_level": 5,
        "title": "Sit on the fence",
        "meaning": "「態度を決めかねている」「日和見する」",
        "desc": "フェンスの上にまたがって、どちらのチームや意見につくか決めずに様子見している状態です。",
        "example": "Stop sitting on the fence and make a decision."
    },
    {
        "required_level": 5,
        "title": "Break the ice",
        "meaning": "「緊張をほぐす」「場を和ませる」",
        "desc": "初対面のパーティーや会議などで、硬い空気や緊張を打ち破るための最初の会話を指します。",
        "example": "He told a funny joke to break the ice."
    },
    {
        "required_level": 5,
        "title": "Pull someone's leg",
        "meaning": "「からかう」「冗談を言う」",
        "desc": "相手の足を引っ張るのではなく、ちょっとした嘘や冗談で相手をかつぐ時の表現です。",
        "example": "Are you serious, or are you just pulling my leg?"
    },
    {
        "required_level": 5,
        "title": "To make matters worse",
        "meaning": "「さらに悪いことに」「追い打ちをかけるように」",
        "desc": "すでに悪い状況が起きているところに、さらに不運なことが重なった時に使います。",
        "example": "I missed my train, and to make matters worse, it started raining."
    }
]

# 例文データベース（全網羅版）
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
    "economical": ("Small cars are usually very (   ).", "小型車はたいていとても経済的（節約になる）です。"),
    "economize": ("We need to (   ) on electricity this winter.", "この冬は電気を節約する必要があります。"),
    "influential": ("He is an (   ) leader in the community.", "彼は地域社会で影響力のあるリーダーです。"),
    "environmental": ("People are worried about (   ) pollution.", "人々は環境汚染を心配しています。"),
    "environmentally": ("This bag is made of (   ) friendly materials.", "このバッグは環境に優しい素材で作られています。"),
    "differ": ("My opinion (   ) from yours.", "私の意見はあなたの意見と異なります。"),
    "different": ("They live in (   ) cities.", "彼らは違った都市に住んでいます。"),
    "difference": ("Can you tell the (   ) between the two?", "その2つの違いがわかりますか？"),
    "differently": ("People think (   ) about this issue.", "人々はこの問題について異なった考え方をします。"),
    "create": ("Artists (   ) beautiful works of art.", "芸術家たちは美しい芸術作品を創造します。"),
    "creation": ("The (   ) of the new park took two years.", "新しい公園の創造（建設）には2年かかりました。"),
    "creative": ("She has many (   ) ideas for the party.", "彼女はパーティーのためにたくさんの創造的なアイデアを持っています。"),
    "creativity": ("Painting helps children develop their (   ).", "絵を描くことは子どもたちが創造性を伸ばすのに役立ちます。"),
    "creature": ("The blue whale is a huge sea (   ).", "シロナガスクジラは巨大な海の生き物です。"),
    "decide": ("I cannot (   ) which shirt to buy.", "どのシャツを買うべきか決められません。"),
    "decision": ("Making a good (   ) is not always easy.", "良い決定を下すことはいつも簡単とは限りません。"),
    "decisive": ("We need (   ) action right now.", "今すぐ決断力のある（決定的な）行動が必要です。"),
    "express": ("Words cannot (   ) how happy I am.", "私がどれほど嬉しいか言葉では表現できません。"),
    "expression": ("She had a sad (   ) on her face.", "彼女は顔に悲しそうな表情を浮かべていました。"),
    "expressive": ("His music is deeply emotional and (   ).", "彼の音楽は深く感情的で表現力豊かです。"),
    "attract": ("Bright flowers (   ) many bees.", "鮮やかな花はたくさんのハチを惹きつけます。"),
    "attraction": ("The castle is the main tourist (   ) here.", "そのお城はここの主要な観光名所（魅力）です。"),
    "attractive": ("The town has many (   ) old buildings.", "その町には魅力的な古い建物がたくさんあります。"),
    "happy": ("She looks very (   ) today.", "彼女は今日とてもうれしそうに見えます。"),
    "glad": ("I am (   ) to hear the good news.", "その良い知らせを聞いてうれしいです。"),
    "cheerful": ("He is always bright and (   ).", "彼はいつも明るく陽気です。"),
    "joyful": ("Christmas is a (   ) time of the year.", "クリスマスは一年の中で喜びにあふれた時期です。"),
    "delighted": ("We were (   ) to see our old friends.", "私たちは旧友に会えて大喜びしました。"),
    "sad": ("It is (   ) to say goodbye to friends.", "友達にさよならを言うのは悲しいです。"),
    "sorrowful": ("She sang a slow and (   ) song.", "彼女はゆっくりとした悲嘆に暮れた歌を歌いました。"),
    "unhappy": ("He looked (   ) with his test score.", "彼は自分のテストの点数に不満そう（不幸そう）でした。"),
    "gloomy": ("The rainy weather made me feel (   ).", "雨の天気のせいで私は憂鬱な気分になりました。"),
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
    "exhausted": ("After running the marathon, he was completely (   ).", "マラソンを走った後、彼は完全に疲れ果てていました。"),
    "weary": ("The travelers sat down to rest their (   ) legs.", "旅人たちはくたびれた足を休めるために座りました。"),
    "fatigued": ("The workers looked (   ) after a long day.", "長い一日の後、作業員たちは疲労しているようでした。"),
    "surprised": ("I was (   ) to see him at the station.", "駅で彼を見て驚きました。"),
    "amazed": ("Everyone was (   ) by the magician's trick.", "みんなその手品師のトリックにびっくりしました。"),
    "astonished": ("We were (   ) at the size of the waterfall.", "私たちはその滝の大きさに驚愕しました。"),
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
    "plenty": ("We have (   ) of time before the train leaves.", "電車が出発するまで十分な時間があります。"),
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
    "easy": ("The test was very (   ) for everyone.", "そのテストはみんなにとってとても簡単でした。"),
    "simple": ("Please explain it in (   ) words.", "単純な（わかりやすい）言葉で説明してください。"),
    "effortless": ("Her dancing looked smooth and (   ).", "彼女のダンスは滑らかで楽々としているように見えました。"),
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
    "exact": ("Do you know the (   ) time?", "正確な（精密な）時間がわかりますか？"),
    "precise": ("Scientists need (   ) measurements.", "科学者には正確な測定が必要です。"),
    "proper": ("Please wear (   ) shoes for hiking.", "ハイキングには適切な靴を履いてください。"),
    "fast": ("Cheetahs can run very (   ).", "チーターはとても速く走ることができます。"),
    "quick": ("Let's have a (   ) lunch before the meeting.", "会議の前に素早いランチをとりましょう。"),
    "rapid": ("There has been a (   ) growth in technology.", "テクノロジーの急速な発展がありました。"),
    "swift": ("The rescue team made a (   ) response.", "救助隊は迅速な対応をしました。"),
    "prompt": ("Thank you for your (   ) reply.", "即座のお返事ありがとうございます。"),
    "slow": ("The traffic was very (   ) this morning.", "今朝は交通の流れがとても遅かったです。"),
    "gradual": ("Learning a language is a (   ) process.", "言語を学ぶことは徐々のプロセスです。"),
    "sluggish": ("I always feel (   ) on Monday mornings.", "月曜日の朝はいつも体がだるくのろまに感じます。"),
    "delayed": ("The flight was (   ) due to heavy fog.", "濃霧のため飛行機の便が遅れました。"),
    "modern": ("We live in a (   ) society.", "私たちは現代社会に住んでいます。"),
    "contemporary": ("I enjoy reading (   ) literature.", "私は現代文学を読むのが好きです。"),
    "current": ("Who is the (   ) president of the club?", "そのクラブの現在の会長は誰ですか？"),
    "recent": ("Have you seen any (   ) movies?", "最近の映画を何か見ましたか？"),
    "latest": ("She always buys the (   ) smartphone.", "彼女はいつも最新のスマートフォンを買います。"),
    "ancient": ("We studied (   ) Egypt in history class.", "私たちは歴史の授業で古代エジプトを学びました。"),
    "antique": ("My grandmother collects (   ) clocks.", "祖母は骨董の時計を集めています。"),
    "historic": ("Today is a (   ) day for our town.", "今日は私たちの町にとって歴史的な日です。"),
    "traditional": ("Kimono is a (   ) Japanese dress.", "着物は日本の伝統的な衣装です。"),
    "think": ("I (   ) it will rain tomorrow.", "明日は雨が降ると思います。"),
    "consider": ("Please (   ) my offer carefully.", "私の申し出をよく考えてください。"),
    "regard": ("Many people (   ) him as a hero.", "多くの人が彼を英雄とみなしています。"),
    "suppose": ("I (   ) you are right.", "あなたの言う通りだと推測します（思います）。"),
    "reflect": ("Take some time to (   ) on your future.", "自分の将来について熟考する時間を持ちなさい。"),
    "say": ("What did she (   ) to you?", "彼女はあなたに何と言いましたか？"),
    "state": ("Please (   ) your name and address clearly.", "お名前と住所をはっきりと述べてください。"),
    "mention": ("Did he (   ) when he would arrive?", "彼はいつ到着するか言及しましたか？"),
    "remark": ("She (   ) that the soup was delicious.", "彼女はスープがおいしいと発言しました。"),
    "declare": ("The winner was (   ) at the end of the match.", "試合の終わりに勝者が宣言されました。"),
    "ask": ("May I (   ) you a question?", "質問を尋ねてもよろしいですか？"),
    "inquire": ("I called the hotel to (   ) about room rates.", "宿泊料金について問い合わせるためにホテルに電話しました。"),
    "request": ("Visitors are (   ) not to take photos.", "訪問者は写真を撮らないよう要請されています。"),
    "demand": ("The workers (   ) higher wages.", "労働者たちはより高い賃金を要求しています。"),
    "beg": ("The hungry dog (   ) for food.", "お腹をすかせた犬が食べ物を懇願しました。"),
    "answer": ("Please (   ) my email as soon as possible.", "できるだけ早く私のメールに答えて（返信して）ください。"),
    "reply": ("He didn't (   ) to my message.", "彼は私のメッセージに返事をしませんでした。"),
    "respond": ("How did she (   ) to the news?", "彼女はその知らせにどのように応答しましたか？"),
    "react": ("People (   ) differently to stress.", "人々はストレスに対して異なった反応をします。"),
    "show": ("Can you (   ) me the way to the station?", "駅への道を私に見せて（教えて）くれますか？"),
    "display": ("The shop (   ) fresh fruit outside.", "その店は外に新鮮な果物を展示（陳列）しています。"),
    "exhibit": ("Her paintings will be (   ) at the museum.", "彼女の絵画は美術館で展示される予定です。"),
    "demonstrate": ("The teacher (   ) how to do the experiment.", "先生は実験のやり方を実証（実演）しました。"),
    "reveal": ("The magician refused to (   ) his secret.", "その手品師は自分の秘密を明らかにすることを拒みました。"),
    "hide": ("The children tried to (   ) behind the tree.", "子どもたちは木の後ろに隠れようとしました。"),
    "conceal": ("He could not (   ) his excitement.", "彼は興奮を隠すことができませんでした。"),
    "cover": ("Snow (   ) the top of the mountain.", "雪が山の頂上を覆っています。"),
    "mask": ("She smiled to (   ) her true feelings.", "彼女は本当の気持ちを隠すために微笑みました。"),
    "help": ("Thank you for (   ) me with my homework.", "宿題を手伝って（助けて）くれてありがとう。"),
    "assist": ("Nurses (   ) doctors during operations.", "看護師は手術中に医師を支援します。"),
    "support": ("My family always (   ) my dreams.", "私の家族はいつも私の夢を支えてくれます。"),
    "aid": ("The organization provides food to (   ) the poor.", "その団体は貧しい人々を援助するために食料を提供しています。"),
    "rescue": ("Firefighters (   ) the cat from the roof.", "消防士たちが屋根から猫を救助しました。"),
    "make": ("Let's (   ) a birthday cake together.", "一緒に誕生日ケーキを作りましょう。"),
    "produce": ("This factory (   ) electric cars.", "この工場は電気自動車を生産しています。"),
    "manufacture": ("They (   ) parts for airplanes.", "彼らは飛行機の部品を製造しています。"),
    "construct": ("Workers are (   ) a new bridge.", "作業員たちは新しい橋を建設しています。"),
    "destroy": ("The fire completely (   ) the old building.", "火事はその古い建物を完全に破壊しました。"),
    "ruin": ("The heavy rain (   ) our picnic.", "大雨のせいで私たちのピクニックは台無しになりました。"),
    "damage": ("Smoking can seriously (   ) your lungs.", "喫煙は肺に深刻な損害を与えることがあります。"),
    "demolish": ("They will (   ) the old stadium next month.", "来月その古いスタジアムを取り壊す予定です。"),
    "collapse": ("The old roof (   ) under the heavy snow.", "古い屋根が大雪の重みで崩壊しました。"),
    "change": ("Leaves (   ) color in autumn.", "葉は秋に色を変えます。"),
    "alter": ("We had to (   ) our travel plans.", "私たちは旅行の計画を変えなければなりませんでした。"),
    "modify": ("You can (   ) the settings on your phone.", "スマホの設定を修正（変更）することができます。"),
    "transform": ("The caterpillar (   ) into a butterfly.", "そのイモムシは蝶へと変形（変身）しました。"),
    "shift": ("The wind began to (   ) to the north.", "風が北向きに移り始めました。"),
    "enhance": ("Good lighting can (   ) the mood of a room.", "良い照明は部屋の雰囲気を高めることができます。"),
    "develop": ("Children (   ) very quickly.", "子どもたちはとても速く発達（成長）します。"),
    "progress": ("Work on the new road is (   ) well.", "新しい道路の工事は順調に進歩しています。"),
    "advance": ("Science continues to (   ) every year.", "科学は毎年進歩（前進）し続けています。"),
    "increase": ("The population of the city is (   ).", "その都市の人口は増えています。"),
    "rise": ("The sun (   ) in the east.", "太陽は東から昇ります（上がります）。"),
    "grow": ("Tomatoes (   ) well in sunny places.", "トマトは日当たりの良い場所でよく成長します。"),
    "expand": ("The company plans to (   ) its business.", "その会社は事業を拡大する計画です。"),
    "boost": ("Winning the game will (   ) our confidence.", "試合に勝つことは私たちの自信を押し上げるでしょう。"),
    "decrease": ("The number of accidents has (   ).", "事故の数は減りました。"),
    "reduce": ("We should (   ) plastic waste.", "私たちはプラスチックごみを減らすべきです。"),
    "decline": ("Sales (   ) during the winter months.", "冬の間の売り上げは減少しました。"),
    "drop": ("The temperature will (   ) tonight.", "今夜は気温が下がる（落ちる）でしょう。"),
    "shrink": ("This wool sweater might (   ) if you wash it in hot water.", "このウールのセーターはお湯で洗うと縮むかもしれません。"),
    "start": ("School (   ) at 8:30 in the morning.", "学校は朝8時半に始まります。"),
    "begin": ("Let's (   ) today's lesson.", "今日のレッスンを始めましょう。"),
    "launch": ("They plan to (   ) a new satellite next year.", "彼らは来年新しい人工衛星を打ち上げる（開始する）計画です。"),
    "initiate": ("The school (   ) a new recycling program.", "学校は新しいリサイクルプログラムに着手しました。"),
    "commence": ("The ceremony will (   ) at noon.", "式典は正午に開始されます。"),
    "stop": ("Please (   ) talking during the movie.", "映画の間は話すのを止めてください。"),
    "cease": ("The rain finally (   ) at midnight.", "雨は真夜中にようやくやみました。"),
    "halt": ("Construction was (   ) due to bad weather.", "悪天候のため建設が停止されました。"),
    "quit": ("He decided to (   ) his job and travel.", "彼は仕事をやめて旅行することに決めました。"),
    "suspend": ("Train services were (   ) because of the typhoon.", "台風のため電車の運行が一時停止されました。"),
    "get": ("Where did you (   ) that cool jacket?", "そのかっこいいジャケットはどこで手に入れましたか？"),
    "obtain": ("You need a passport to (   ) a visa.", "ビザを取得するにはパスポートが必要です。"),
    "acquire": ("It takes time to (   ) a new skill.", "新しいスキルを習得するには時間がかかります。"),
    "gain": ("Experience helps you (   ) confidence.", "経験は自信を得るのに役立ちます。"),
    "earn": ("She works part-time to (   ) extra money.", "彼女は余分なお金を稼ぐためにアルバイトをしています。"),
    "give": ("Please (   ) me a glass of water.", "私にコップ一杯の水をください（与えてください）。"),
    "provide": ("The hotel (   ) free breakfast for guests.", "そのホテルは宿泊客に無料の朝食を提供しています。"),
    "supply": ("Trees (   ) us with oxygen.", "木々は私たちに酸素を供給してくれます。"),
    "offer": ("He (   ) to help me carry the heavy box.", "彼は自分が重い箱を運ぶのを手伝うと申し出てくれました。"),
    "grant": ("The university (   ) him a scholarship.", "大学は彼に奨学金を授与しました。"),
    "use": ("May I (   ) your pen for a moment?", "ちょっとあなたのペンを使ってもいいですか？"),
    "utilize": ("We should (   ) solar energy more.", "私たちは太陽エネルギーをもっと活用すべきです。"),
    "employ": ("The company (   ) over 500 people.", "その会社は500人以上の人々を雇っています。"),
    "apply": ("You can (   ) this rule to many situations.", "このルールは多くの状況に適用できます。"),
    "consume": ("Big cars (   ) a lot of gasoline.", "大型車はたくさんのガソリンを消費します。"),
    "choose": ("You can (   ) any book you like.", "好きな本をどれでも選ぶことができます。"),
    "select": ("Please (   ) your favorite color.", "お気に入りの色を選択してください。"),
    "pick": ("She (   ) the freshest apples from the basket.", "彼女はカゴから一番新鮮なりんごを選び出しました。"),
    "opt": ("Many students (   ) to study abroad.", "多くの学生が留学することを選びます。"),
    "elect": ("Citizens (   ) a new mayor every four years.", "市民は4年ごとに新しい市長を選出します。"),
    "allow": ("My parents don't (   ) me to stay up late.", "両親は私が夜更かしするのを許可しません。"),
    "permit": ("Smoking is not (   ) inside the building.", "建物の中での喫煙は許可されていません。"),
    "approve": ("The committee (   ) the new plan.", "委員会はその新しい計画を承認しました。"),
    "accept": ("Thank you for (   ) our invitation.", "私たちの招待を受け入れてくれてありがとうございます。"),
    "admit": ("He was brave enough to (   ) his mistake.", "彼は自分の間違いを認めるだけの勇気がありました。"),
    "refuse": ("She (   ) to answer the rude question.", "彼女はその失礼な質問に答えるのを断りました。"),
    "reject": ("The bank (   ) his loan application.", "銀行は彼の融資申請を拒絶しました。"),
    "deny": ("He (   ) stealing the money.", "彼はお金を盗んだことを否定しました。"),
    "turn down": ("She had to (   ) the job offer.", "彼女はその仕事の申し出を却下（お断り）しなければなりませんでした。"),
    "need": ("You (   ) a warm coat in winter.", "冬には暖かいコートが必要です。"),
    "lack": ("Many people (   ) enough sleep.", "多くの人が十分な睡眠を欠いています。"),
    "necessitate": ("The storm (   ) closing the schools.", "嵐のため学校を閉鎖することが必要となりました。"),
    "propose": ("He (   ) a new way to solve the issue.", "彼はその問題を解決する新しい方法を提案しました。"),
    "recommend": ("Can you (   ) a good restaurant near here?", "この近くの良いレストランを勧めてもらえますか？"),
    "advise": ("The doctor (   ) him to get more exercise.", "医者は彼にもっと運動するよう忠告しました。"),
    "affect": ("Lack of sleep can (   ) your memory.", "睡眠不足は記憶力に影響することがあります。"),
    "impact": ("Technology has strongly (   ) our daily lives.", "テクノロジーは私たちの日常生活に強い影響を与えています。"),
    "inspire": ("Her speech (   ) many young people.", "彼女のスピーチは多くの若者を鼓舞しました。"),
    "understand": ("Do you (   ) what I am saying?", "私が言っていることを理解できますか？"),
    "comprehend": ("The book was too difficult for me to (   ).", "その本は難しすぎて私には理解できませんでした。"),
    "grasp": ("It took me a while to (   ) the main idea.", "要点を把握するのにしばらく時間がかかりました。"),
    "realize": ("I didn't (   ) how late it was.", "こんなに遅い時間だとは悟りませんでした（気づきませんでした）。"),
    "recognize": ("I didn't (   ) him with his new haircut.", "新しい髪型の彼を誰だか認識できませんでした。"),
    "remember": ("Please (   ) to lock the door when you leave.", "出かけるときはドアに鍵をかけるのを覚えていてください。"),
    "recall": ("I cannot (   ) his exact words.", "彼の正確な言葉を思い出すことができません。"),
    "memorize": ("Actors have to (   ) many lines.", "俳優はたくさんのセリフを暗記しなければなりません。"),
    "remind": ("Please (   ) me to call my mom tonight.", "今夜母に電話するのを私に思い出させてください。"),
    "prevent": ("Washing hands helps (   ) colds.", "手洗いは風邪を防ぐのに役立ちます。"),
    "avoid": ("We left early to (   ) heavy traffic.", "激しい渋滞を避けるために早めに出発しました。"),
    "protect": ("Sunglasses (   ) your eyes from the sun.", "サングラスは太陽から目を守ります。"),
    "prohibit": ("The law (   ) driving without a license.", "法律は無免許運転を禁止しています。"),
    "forbid": ("My parents (   ) me from playing games at night.", "両親は私が夜にゲームをすることを禁じています。"),
    "nature": ("I love walking in (   ) on weekends.", "週末に自然の中を歩くのが大好きです。"),
    "ecology": ("She studies marine (   ) at university.", "彼女は大学で海洋生態学を学んでいます。"),
    "pollution": ("Air (   ) is a big problem in large cities.", "大気汚染は大都市における大きな問題です。"),
    "climate": ("This region has a mild and pleasant (   ).", "This region has a mild and pleasant climate."),
    "international": ("English is an (   ) language.", "English is an international language."),
    "worldwide": ("The singer has millions of fans (   ).", "The singer has millions of fans worldwide."),
    "universal": ("Music is often called a (   ) language.", "Music is often called a universal language."),
    "domestic": ("The airline offers both (   ) and international flights.", "The airline offers both domestic and international flights."),
    "resolution": ("The UN passed a peaceful (   ).", "The UN passed a peaceful resolution."),
    "remedy": ("Honey and lemon is a good home (   ) for a sore throat.", "Honey and lemon is a good home remedy for a sore throat."),
    "measure": ("The government took strict (   ) to stop the virus.", "The government took strict measures to stop the virus."),
    "problem": ("Let's work together to solve this (   ).", "Let's work together to solve this problem."),
    "issue": ("Education is an important social (   ).", "Education is an important social issue."),
    "trouble": ("He had (   ) finding the train station.", "He had trouble finding the train station."),
    "crisis": ("The country faced a major financial (   ).", "The country faced a major financial crisis."),
    "obstacle": ("Lack of money was a big (   ) to their plan.", "Lack of money was a big obstacle to their plan."),
    "achievement": ("Winning the gold medal was a great (   ).", "Winning the gold medal was a great achievement."),
    "accomplishment": ("Graduating from college is a proud (   ).", "Graduating from college is a proud accomplishment."),
    "triumph": ("The team celebrated their (   ) in the final.", "The team celebrated their triumph in the final."),
    "prosperity": ("Peace brings (   ) to the nation.", "Peace brings prosperity to the nation."),
    "failure": ("Don't be afraid of (   ); learn from it.", "Don't be afraid of failure; learn from it."),
    "defeat": ("The team suffered a painful (   ).", "The team suffered a painful defeat."),
    "mistake": ("Everyone makes a (   ) sometimes.", "Everyone makes a mistake sometimes."),
    "error": ("There is a spelling (   ) in this sentence.", "There is a spelling error in this sentence."),
    "fault": ("It wasn't your (   ) that we were late.", "It wasn't your fault that we were late."),
    "finance": ("She works in the department of (   ).", "She works in the department of finance."),
    "market": ("We buy fresh vegetables at the local (   ).", "We buy fresh vegetables at the local market."),
    "trade": ("International (   ) is growing rapidly.", "International trade is growing rapidly."),
    "industry": ("The car (   ) employs many workers.", "The car industry employs many workers."),
    "result": ("What was the (   ) of your blood test?", "What was the result of your blood test?"),
    "outcome": ("We are waiting for the (   ) of the election.", "We are waiting for the outcome of the election."),
    "consequence": ("Every action has a (   ).", "Every action has a consequence."),
    "effect": ("The medicine had an immediate (   ).", "The medicine had an immediate effect."),
    "reason": ("Tell me the (   ) why you are late.", "Tell me the reason why you are late."),
    "cause": ("Smoking is a major (   ) of lung disease.", "Smoking is a major cause of lung disease."),
    "motive": ("Police are still looking for a (   ).", "Police are still looking for a motive."),
    "purpose": ("What is the (   ) of your visit to Japan?", "What is the purpose of your visit to Japan?"),
    "factor": ("Diet is an important (   ) in good health.", "Diet is an important factor in good health."),
    "advantage": ("Being able to speak English is a big (   ).", "Being able to speak English is a big advantage."),
    "benefit": ("Regular exercise has many health (   ).", "Regular exercise has many health benefits."),
    "merit": ("Each plan has its own (   ) and demerits.", "Each plan has its own merits and demerits."),
    "profit": ("The company made a huge (   ) this year.", "The company made a huge profit this year."),
    "disadvantage": ("Living far from the station is a (   ).", "Living far from the station is a disadvantage."),
    "drawback": ("The only (   ) of this phone is its high price.", "The only drawback of this phone is its high price."),
    "weakness": ("Everyone has strengths and (   ).", "Everyone has strengths and weaknesses."),
    "shortcoming": ("He is aware of his own (   ).", "He is aware of his own shortcomings."),
    "way": ("Can you show me the (   ) to the library?", "Can you show me the way to the library?"),
    "method": ("This is a very effective teaching (   ).", "This is a very effective teaching method."),
    "means": ("The subway is a fast (   ) of transport.", "The subway is a fast means of transport."),
    "approach": ("We need a new (   ) to solve this problem.", "We need a new approach to solve this problem."),
    "manner": ("She spoke in a polite and gentle (   ).", "She spoke in a polite and gentle manner."),
    "area": ("There are many parks in this (   ).", "There are many parks in this area."),
    "region": ("This (   ) is famous for growing apples.", "This region is famous for growing apples."),
    "district": ("Shinjuku is a busy business (   ) in Tokyo.", "Shinjuku is a busy business district in Tokyo."),
    "zone": ("You cannot park in a no-parking (   ).", "You cannot park in a no-parking zone."),
    "territory": ("Wild animals often mark their (   ).", "Wild animals often mark their territory."),
    "fruit": ("Apples and oranges are my favorite (   ).", "Apples and oranges are my favorite fruit."),
    "orange": ("I drank a glass of fresh (   ) juice.", "I drank a glass of fresh orange juice."),
    "grape": ("These purple (   ) are very sweet.", "These purple grapes are very sweet."),
    "peach": ("A ripe (   ) smells wonderful.", "A ripe peach smells wonderful."),
    "puppy": ("Our new (   ) loves to play with a ball.", "Our new puppy loves to play with a ball."),
    "pet": ("Do you have any (   ) at home?", "Do you have any pets at home?"),
    "companion": ("A dog is a loyal (   ) for humans.", "A dog is a loyal companion for humans."),
    "kitten": ("The tiny (   ) was drinking milk.", "The tiny kitten was drinking milk."),
    "animal": ("Lions are wild (   ) that live in Africa.", "Lions are wild animals that live in Africa."),
    "give up": ("Never (   ) on your dreams!", "Never give up on your dreams!"),
    "abandon": ("They had to (   ) the sinking ship.", "They had to abandon the sinking ship."),
    "surrender": ("The soldiers refused to (   ).", "The soldiers refused to surrender."),
    "look for": ("I am trying to (   ) my lost keys.", "I am trying to look for my lost keys."),
    "search for": ("Police are (   ) the missing child.", "Police are searching for the missing child."),
    "seek": ("Many people (   ) happiness in life.", "Many people seek happiness in life."),
    "hunt for": ("Owls (   ) mice at night.", "Owls hunt for mice at night."),
    "take care of": ("Please (   ) yourself while I am away.", "Please take care of yourself while I am away."),
    "look after": ("She has to (   ) her younger brother today.", "She has to look after her younger brother today."),
    "attend to": ("A nurse will (   ) your injury soon.", "A nurse will attend to your injury soon."),
    "put off": ("Don't (   ) your homework until tomorrow.", "Don't put off your homework until tomorrow."),
    "postpone": ("We decided to (   ) the picnic because of rain.", "We decided to postpone the picnic because of rain."),
    "delay": ("Heavy traffic (   ) our arrival by an hour.", "Heavy traffic delayed our arrival by an hour."),
    "defer": ("Let's (   ) the decision until next week.", "Let's defer the decision until next week."),
    "call off": ("They had to (   ) the baseball game due to snow.", "They had to call off the baseball game due to snow."),
    "cancel": ("I need to (   ) my dentist appointment.", "I need to cancel my dentist appointment."),
    "turn up": ("He didn't (   ) at the party last night.", "He didn't turn up at the party last night."),
    "appear": ("A rainbow (   ) in the sky after the rain.", "A rainbow appeared in the sky after the rain."),
    "arrive": ("What time does the train (   ) in Tokyo?", "What time does the train arrive in Tokyo?"),
    "show up": ("She always (   ) late for meetings.", "She always shows up late for meetings."),
    "get over": ("It took him weeks to (   ) the flu.", "It took him weeks to get over the flu."),
    "overcome": ("She worked hard to (   ) her shyness.", "She worked hard to overcome her shyness."),
    "recover from": ("He is slowly (   ) his surgery.", "He is slowly recovering from his surgery."),
    "depend on": ("Our plans (   ) the weather tomorrow.", "Our plans depend on the weather tomorrow."),
    "rely on": ("You can always (   ) me for help.", "You can always rely on me for help."),
    "count on": ("I know I can (   ) you to keep a secret.", "I know I can count on you to keep a secret."),
    "trust": ("It is important to (   ) your friends.", "It is important to trust your friends."),
    "run out of": ("We have (   ) milk, so I will buy some.", "We have run out of milk, so I will buy some."),
    "exhaust": ("The long climb completely (   ) us.", "The long climb completely exhausted us."),
    "keep up with": ("He walked so fast that I couldn't (   ) him.", "He walked so fast that I couldn't keep up with him."),
    "catch up with": ("I need to study hard to (   ) the rest of the class.", "I need to study hard to catch up with the rest of the class."),
    "keep pace with": ("Technology changes so fast that it's hard to (   ) it.", "Technology changes so fast that it's hard to keep pace with it.")
}

# 関連語・派生語グループ（全網羅版）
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
    [("difficult", "難しい"), ("hard", "難しい"), ("tough", "困難な"), ("challenging", "やりがいのある・難しい"), ("complicated", "複雑な")],
    [("easy", "簡単な"), ("simple", "単純な"), ("effortless", "楽な"), ("plain", "明白な・平易な")],
    [("famous", "有名な"), ("well-known", "よく知られた"), ("prominent", "著名な"), ("renowned", "名高い")],
    [("strange", "奇妙な"), ("weird", "変な"), ("odd", "奇妙な"), ("peculiar", "独特の・奇妙な"), ("unusual", "珍しい")],
    [("correct", "正しい"), ("accurate", "正確な"), ("exact", "精密な"), ("precise", "正確な"), ("proper", "適切な")],
    [("fast", "速い"), ("quick", "素早い"), ("rapid", "急速な"), ("swift", "迅速な"), ("prompt", "即座の")],
    [("slow", "遅い"), ("gradual", "徐々の"), ("sluggish", "のろまな"), ("delayed", "遅れた")],
    [("modern", "現代の"), ("contemporary", "現代の"), ("current", "現在の"), ("recent", "最近の"), ("latest", "最新の")],
    [("ancient", "古代の"), ("antique", "骨董の・古い"), ("historic", "歴史的な"), ("traditional", "伝統的な")],
    [("think", "考える"), ("consider", "よく考える"), ("regard", "みなす"), ("suppose", "推測する"), ("reflect", "熟考する")],
    [("say", "言う"), ("state", "述べる"), ("mention", "言及する"), ("remark", "発言する"), ("declare", "宣言する")],
    [("ask", "尋ねる・頼む"), ("inquire", "問い合わせる"), ("request", "要請する"), ("demand", "要求する"), ("beg", "懇願する")],
    [("answer", "答える"), ("reply", "返事をする"), ("respond", "応答する"), ("react", "反応する")],
    [("show", "見せる・示す"), ("display", "展示する"), ("exhibit", "展示する"), ("demonstrate", "実証する"), ("reveal", "明らかにする")],
    [("hide", "隠す"), ("conceal", "隠す"), ("cover", "覆う"), ("mask", "隠す")],
    [("help", "助ける"), ("assist", "支援する"), ("support", "支える"), ("aid", "援助する"), ("rescue", "救助する")],
    [("make", "作る"), ("create", "創造する"), ("produce", "生産する"), ("manufacture", "製造する"), ("construct", "建設する")],
    [("destroy", "破壊する"), ("ruin", "台無しにする"), ("damage", "損害を与える"), ("demolish", "取り壊す"), ("collapse", "崩壊する")],
    [("change", "変える"), ("alter", "変える"), ("modify", "修正する"), ("transform", "変形させる"), ("shift", "移す")],
    [("improve", "改善する"), ("enhance", "高める"), ("develop", "発展させる"), ("progress", "進歩する"), ("advance", "前進する")],
    [("increase", "増える"), ("rise", "上がる"), ("grow", "成長する"), ("expand", "拡大する"), ("boost", "押し上げる")],
    [("decrease", "減る"), ("reduce", "減らす"), ("decline", "減少する・衰退する"), ("drop", "落ちる"), ("shrink", "縮む")],
    [("start", "始める"), ("begin", "始める"), ("launch", "開始する"), ("initiate", "着手する"), ("commence", "開始する")],
    [("stop", "止める"), ("cease", "やめる"), ("halt", "停止する"), ("quit", "やめる"), ("suspend", "一時停止する")],
    [("get", "得る"), ("obtain", "手に入れる"), ("acquire", "習得する・獲得する"), ("gain", "得る"), ("earn", "稼ぐ・得る")],
    [("give", "与える"), ("provide", "提供する"), ("supply", "供給する"), ("offer", "申し出る"), ("grant", "授与する")],
    [("use", "使う"), ("utilize", "活用する"), ("employ", "用いる・雇う"), ("apply", "適用する"), ("consume", "消費する")],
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
    [("solution", "解決策"), ("resolution", "解決・決意"), ("remedy", "治療法・対策"), ("measure", "対策・手段")],
    [("problem", "問題"), ("issue", "論点・問題"), ("trouble", "悩み・困難"), ("crisis", "危機"), ("obstacle", "障害")],
    [("success", "成功"), ("achievement", "達成・業績"), ("accomplishment", "成し遂げたこと"), ("triumph", "勝利"), ("prosperity", "繁栄")],
    [("failure", "失敗"), ("defeat", "敗北"), ("mistake", "間違い"), ("error", "誤り"), ("fault", "欠点・過失")],
    [("economy", "経済"), ("finance", "財政・金融"), ("market", "市場"), ("trade", "貿易"), ("industry", "産業")],
    [("result", "結果"), ("outcome", "結果・成果"), ("consequence", "重大な結果"), ("effect", "効果・結果")],
    [("reason", "理由"), ("cause", "原因"), ("motive", "動機"), ("purpose", "目的"), ("factor", "要因")],
    [("advantage", "利点"), ("benefit", "利益・恩恵"), ("merit", "長所"), ("profit", "収益")],
    [("disadvantage", "不利な点"), ("drawback", "欠点"), ("weakness", "弱点"), ("shortcoming", "短所")],
    [("way", "方法"), ("method", "方法"), ("means", "手段"), ("approach", "取り組み方"), ("manner", "作法・方法")],
    [("area", "地域"), ("region", "地方・地域"), ("district", "地区"), ("zone", "地帯"), ("territory", "領土・領域")],
    [("apple", "りんご"), ("fruit", "果物"), ("orange", "オレンジ"), ("grape", "ぶどう"), ("peach", "もも")],
    [("dog", "いぬ"), ("puppy", "子犬"), ("pet", "ペット"), ("companion", "仲間")],
    [("cat", "ねこ"), ("kitten", "子猫"), ("animal", "動物"), ("creature", "生き物")],
    [("give up", "諦める"), ("abandon", "見捨てる・放棄する"), ("quit", "やめる"), ("surrender", "降伏する")],
    [("look for", "〜を探す"), ("search for", "〜を探す"), ("seek", "探し求める"), ("hunt for", "〜を捜索する")],
    [("take care of", "〜の世話をする"), ("look after", "〜の世話をする"), ("cared for", "大切にされる"), ("attend to", "〜に対処する")],
    [("put off", "延期する"), ("postpone", "延期する"), ("delay", "遅らせる"), ("defer", "見合わせる")],
    [("call off", "中止する"), ("cancel", "取り消す"), ("abandon", "中止する")],
    [("turn up", "現れる"), ("appear", "現れる"), ("arrive", "到着する"), ("show up", "姿を現す")],
    [("get over", "乗り越える・回復する"), ("overcome", "克服する"), ("recover from", "〜から回復する")],
    [("depend on", "〜次第である・頼る"), ("rely on", "頼る"), ("count on", "当てにする"), ("trust", "信頼する")],
    [("run out of", "〜を切らす・使い果たす"), ("exhaust", "使い果たす"), ("consume", "消費する")],
    [("keep up with", "〜に遅れずついていく"), ("catch up with", "〜に追いつく"), ("keep pace with", "歩調を合わせる")]
]


def build_related_db(groups):
    db = {}
    for group in groups:
        for eng, _ in group:
            key = eng.lower()
            others = [(e, j) for e, j in group if e.lower() != key]
            if key in db:
                existing_keys = {e.lower() for e, _ in db[key]}
                for e, j in others:
                    if e.lower() not in existing_keys:
                        db[key].append((e, j))
                        existing_keys.add(e.lower())
            else:
                db[key] = list(others)
    return db


related_vocabulary_db = build_related_db(RELATED_WORD_GROUPS)
TEXT_BLUE = "#1E90FF"
ACCENT_RED = "#FF4D4D"


class VocabApp:
    def __init__(self, root):
        self.root = root
        self.root.title("英単語アプリ")
        self.root.geometry("420x960")
        self.root.resizable(False, False)
        self.root.configure(bg="#121212")

        self.wrong_words_normal = []
        self.wrong_words_meaning = []
        self.wrong_words_spelling = []
        self.wrong_words_fill_blank = []

        self.quiz_mode = "normal"
        self.slang_index = 0

        self.sound_enabled = True
        self.sound_volume = 50
        self.speech_volume = 50
        self.current_text_color = TEXT_BLUE

        self.stats_total_answered = 0
        self.stats_total_correct = 0
        self.stamped_dates = []

        self.load_data()

        today = date.today()
        self.cal_year = today.year
        self.cal_month = today.month

        self.create_main_menu()

    def speak_word(self, word):
        if not self.sound_enabled or self.speech_volume == 0:
            return
        vol = self.speech_volume / 100.0
        def _speak():
            tmp_path = None
            try:
                fd, tmp_path = tempfile.mkstemp(suffix=".aiff")
                os.close(fd)
                subprocess.run(["say", "-v", "Samantha", "-o", tmp_path, word], check=True)
                subprocess.run(["afplay", "-v", str(vol), tmp_path], check=True)
            except Exception:
                try:
                    subprocess.Popen(["say", "-v", "Samantha", word])
                except Exception:
                    pass
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    try:
                        os.remove(tmp_path)
                    except Exception:
                        pass
        threading.Thread(target=_speak, daemon=True).start()

    def save_data(self):
        data = {
            "vocabulary": vocabulary,
            "wrong_words_normal": self.wrong_words_normal,
            "wrong_words_meaning": self.wrong_words_meaning,
            "wrong_words_spelling": self.wrong_words_spelling,
            "wrong_words_fill_blank": self.wrong_words_fill_blank,
            "sound_enabled": self.sound_enabled,
            "sound_volume": self.sound_volume,
            "speech_volume": self.speech_volume,
            "current_text_color": self.current_text_color,
            "stats_total_answered": self.stats_total_answered,
            "stats_total_correct": self.stats_total_correct,
            "stamped_dates": self.stamped_dates
        }
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            return
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if "vocabulary" in data and isinstance(data["vocabulary"], dict):
                vocabulary.clear()
                vocabulary.update(data["vocabulary"])
            self.wrong_words_normal = data.get("wrong_words_normal", [])
            self.wrong_words_meaning = data.get("wrong_words_meaning", [])
            self.wrong_words_spelling = data.get("wrong_words_spelling", [])
            self.wrong_words_fill_blank = data.get("wrong_words_fill_blank", [])
            self.sound_enabled = data.get("sound_enabled", True)
            self.sound_volume = data.get("sound_volume", 50)
            self.speech_volume = data.get("speech_volume", 50)
            self.current_text_color = data.get("current_text_color", TEXT_BLUE)
            self.stats_total_answered = data.get("stats_total_answered", 0)
            self.stats_total_correct = data.get("stats_total_correct", 0)
            self.stamped_dates = data.get("stamped_dates", [])
        except Exception:
            pass

    def stamp_today(self):
        today_str = date.today().isoformat()
        is_new_stamp = False
        if today_str not in self.stamped_dates:
            self.stamped_dates.append(today_str)
            self.stamped_dates.sort()
            is_new_stamp = True
        self.save_data()
        return is_new_stamp

    def get_current_streak(self):
        if not self.stamped_dates:
            return 0
        stamped_set = set(self.stamped_dates)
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

    def get_current_rank_info(self):
        total_days = len(self.stamped_dates)
        streak = self.get_current_streak()

        current_tier = RANK_TIERS[0]
        next_tier = None

        for tier in RANK_TIERS:
            if total_days >= tier["min_total"] or streak >= tier["min_streak"]:
                current_tier = tier
            else:
                if next_tier is None:
                    next_tier = tier

        return current_tier, next_tier, total_days, streak

    def play_sound(self, is_correct):
        if not self.sound_enabled or self.sound_volume == 0:
            return
        try:
            volume_val = self.sound_volume / 100.0
            if is_correct:
                subprocess.Popen(["afplay", "-v", str(volume_val), "/System/Library/Sounds/Glass.aiff"])
            else:
                subprocess.Popen(["afplay", "-v", str(volume_val), "/System/Library/Sounds/Basso.aiff"])
        except Exception:
            pass

    def play_click_sound(self):
        if not self.sound_enabled or self.sound_volume == 0:
            return
        try:
            volume_val = self.sound_volume / 100.0
            subprocess.Popen(["afplay", "-v", str(volume_val), "/System/Library/Sounds/Tink.aiff"])
        except Exception:
            pass

    def clear_window(self):
        self.root.unbind("<Return>")
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_main_menu(self):
        self.clear_window()
        c = self.current_text_color

        title_label = tk.Label(self.root, text="英単語アプリ", font=("Arial", 19, "bold"), bg="#121212", fg=c)
        title_label.pack(pady=(4, 2))

        cur_tier, next_tier, total_days, streak = self.get_current_rank_info()
        rank_card = tk.Frame(self.root, bg="#1C1C24", bd=1, relief="solid", padx=10, pady=4)
        rank_card.pack(fill="x", padx=18, pady=(0, 3))

        tk.Label(
            rank_card,
            text=f"Rank {cur_tier['level']}：{cur_tier['icon']} {cur_tier['title']}",
            font=("Arial", 11, "bold"),
            bg="#1C1C24",
            fg=cur_tier["color"]
        ).pack()

        today_str = date.today().isoformat()
        if today_str in self.stamped_dates:
            stamp_line = f"★ 本日スタンプ済 ｜ 連続 {streak}日 / 累計 {total_days}日"
            stamp_fg = "#00D76F"
        else:
            stamp_line = f"☆ 今日のクイズでスタンプ獲得 ｜ 連続 {streak}日 / 累計 {total_days}日"
            stamp_fg = "#E5C100"

        tk.Label(rank_card, text=stamp_line, font=("Arial", 9, "bold"), bg="#1C1C24", fg=stamp_fg).pack(pady=(1, 0))

        if next_tier:
            rem_total = max(0, next_tier["min_total"] - total_days)
            rem_streak = max(0, next_tier["min_streak"] - streak)
            next_msg = f"次ランク「{next_tier['title']}」まで 累計あと{rem_total}日 ／ 連続あと{rem_streak}日"
        else:
            next_msg = "最高ランク到達！素晴らしい継続力です！"

        tk.Label(rank_card, text=next_msg, font=("Arial", 8), bg="#1C1C24", fg="#A8A8B8", justify="center").pack(pady=(1, 0))

        quiz_btn = tk.Button(self.root, text="英語から意味を選ぶ", font=("Arial", 10, "bold"), width=28, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                             command=lambda: (self.play_click_sound(), self.start_quiz(mode="normal")))
        quiz_btn.pack(pady=2)

        if self.wrong_words_normal:
            retry_normal_btn = tk.Button(self.root, text=f" └ 英語→意味の間違い ({len(self.wrong_words_normal)}問) 復習", font=("Arial", 9, "bold"), width=28, bg="#1E1E1E", fg=c, activebackground="#333333", activeforeground=c, bd=1, relief="solid",
                                         command=lambda: (self.play_click_sound(), self.start_quiz(mode="retry_normal")))
            retry_normal_btn.pack(pady=1)

        meaning_btn = tk.Button(self.root, text="意味から英語を選ぶ", font=("Arial", 10, "bold"), width=28, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                                command=lambda: (self.play_click_sound(), self.start_quiz(mode="meaning_to_eng")))
        meaning_btn.pack(pady=2)

        if self.wrong_words_meaning:
            retry_meaning_btn = tk.Button(self.root, text=f" └ 意味→英語の間違い ({len(self.wrong_words_meaning)}問) 復習", font=("Arial", 9, "bold"), width=28, bg="#1E1E1E", fg=c, activebackground="#333333", activeforeground=c, bd=1, relief="solid",
                                          command=lambda: (self.play_click_sound(), self.start_quiz(mode="retry_meaning")))
            retry_meaning_btn.pack(pady=1)

        spelling_btn = tk.Button(self.root, text="スペル入力モード（タイピング）", font=("Arial", 10, "bold"), width=28, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                                 command=lambda: (self.play_click_sound(), self.start_quiz(mode="spelling")))
        spelling_btn.pack(pady=2)

        if self.wrong_words_spelling:
            retry_spelling_btn = tk.Button(self.root, text=f" └ スペル間違い ({len(self.wrong_words_spelling)}問) 復習", font=("Arial", 9, "bold"), width=28, bg="#1E1E1E", fg=c, activebackground="#333333", activeforeground=c, bd=1, relief="solid",
                                           command=lambda: (self.play_click_sound(), self.start_quiz(mode="retry_spelling")))
            retry_spelling_btn.pack(pady=1)

        fill_blank_btn = tk.Button(self.root, text="例文の穴埋め問題（4択）", font=("Arial", 10, "bold"), width=28, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                                   command=lambda: (self.play_click_sound(), self.start_quiz(mode="fill_blank")))
        fill_blank_btn.pack(pady=2)

        if self.wrong_words_fill_blank:
            retry_fb_btn = tk.Button(self.root, text=f" └ 穴埋め間違い ({len(self.wrong_words_fill_blank)}問) 復習", font=("Arial", 9, "bold"), width=28, bg="#1E1E1E", fg=c, activebackground="#333333", activeforeground=c, bd=1, relief="solid",
                                     command=lambda: (self.play_click_sound(), self.start_quiz(mode="retry_fill_blank")))
            retry_fb_btn.pack(pady=1)

        cal_btn = tk.Button(self.root, text="学習スタンプカレンダー・称号", font=("Arial", 10, "bold"), width=28, bg="#2A2A2A", fg=ACCENT_RED, activebackground="#404040", activeforeground=ACCENT_RED, bd=1, relief="solid",
                            command=lambda: (self.play_click_sound(), self.open_calendar()))
        cal_btn.pack(pady=2)

        add_btn = tk.Button(self.root, text="単語を追加する", font=("Arial", 10, "bold"), width=28, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                            command=lambda: (self.play_click_sound(), self.open_add_word()))
        add_btn.pack(pady=2)

        list_btn = tk.Button(self.root, text=f"登録単語の一覧・削除 ({len(vocabulary)}語)", font=("Arial", 10, "bold"), width=28, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                             command=lambda: (self.play_click_sound(), self.open_word_list()))
        list_btn.pack(pady=2)

        stats_btn = tk.Button(self.root, text="成績・スタッツを見る", font=("Arial", 10, "bold"), width=28, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                              command=lambda: (self.play_click_sound(), self.open_stats()))
        stats_btn.pack(pady=2)

        setting_btn = tk.Button(self.root, text="設定", font=("Arial", 10, "bold"), width=28, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                                command=lambda: (self.play_click_sound(), self.open_settings()))
        setting_btn.pack(pady=2)

        # ── ランクに応じて解放されるおもしろ英語・スラング豆知識カード ──
        unlocked_topics = [t for t in SLANG_TRIVIA_DB if cur_tier["level"] >= t["required_level"]]
        locked_count = len(SLANG_TRIVIA_DB) - len(unlocked_topics)

        if self.slang_index >= len(unlocked_topics):
            self.slang_index = 0

        slang_card = tk.Frame(self.root, bg="#1C1C24", bd=1, relief="solid", padx=10, pady=5)
        slang_card.pack(fill="x", padx=18, pady=(3, 3))

        header_row = tk.Frame(slang_card, bg="#1C1C24")
        header_row.pack(fill="x")

        if unlocked_topics:
            current_topic = unlocked_topics[self.slang_index]
            title_text = f"💡 豆知識・スラング ({self.slang_index + 1}/{len(unlocked_topics)}解放)"
        else:
            current_topic = None
            title_text = "💡 豆知識・スラング"

        tk.Label(
            header_row,
            text=title_text,
            font=("Arial", 9, "bold"),
            bg="#1C1C24",
            fg="#FFD700"
        ).pack(side="left")

        nav_box = tk.Frame(header_row, bg="#1C1C24")
        nav_box.pack(side="right")

        if current_topic:
            tk.Button(
                nav_box,
                text="🔊",
                font=("Arial", 8, "bold"),
                bg="#2A2A2A",
                fg=ACCENT_RED,
                activebackground="#404040",
                activeforeground=ACCENT_RED,
                bd=1,
                relief="solid",
                command=lambda w=current_topic["title"]: (self.play_click_sound(), self.speak_word(w))
            ).pack(side="left", padx=2)

            tk.Button(
                nav_box,
                text="◀",
                font=("Arial", 8, "bold"),
                bg="#2A2A2A",
                fg=c,
                activebackground="#404040",
                activeforeground=c,
                bd=1,
                relief="solid",
                command=lambda: self.change_slang(-1, len(unlocked_topics))
            ).pack(side="left", padx=1)

            tk.Button(
                nav_box,
                text="▶",
                font=("Arial", 8, "bold"),
                bg="#2A2A2A",
                fg=c,
                activebackground="#404040",
                activeforeground=c,
                bd=1,
                relief="solid",
                command=lambda: self.change_slang(1, len(unlocked_topics))
            ).pack(side="left", padx=1)

        if current_topic:
            tk.Label(
                slang_card,
                text=current_topic["title"],
                font=("Arial", 11, "bold"),
                bg="#1C1C24",
                fg=c
            ).pack(anchor="w", pady=(1, 0))

            tk.Label(
                slang_card,
                text=current_topic["meaning"],
                font=("Arial", 9, "bold"),
                bg="#1C1C24",
                fg="#00D76F"
            ).pack(anchor="w", pady=(1, 1))

            tk.Label(
                slang_card,
                text=current_topic["desc"],
                font=("Arial", 8),
                bg="#1C1C24",
                fg="#CCCCCC",
                wraplength=355,
                justify="left"
            ).pack(anchor="w", pady=(0, 1))

            tk.Label(
                slang_card,
                text=f"例: {current_topic['example']}",
                font=("Arial", 8, "italic"),
                bg="#1C1C24",
                fg="#E5C100",
                wraplength=355,
                justify="left"
            ).pack(anchor="w", pady=(0, 2))

            # --- トピックから単語帳に追加するボタン ---
            t_key = current_topic["title"].lower()
            is_already_added = t_key in vocabulary

            if is_already_added:
                tk.Label(
                    slang_card,
                    text="✓ 登録済みです",
                    font=("Arial", 8, "bold"),
                    bg="#1C1C24",
                    fg="#00D76F"
                ).pack(anchor="w", pady=(1, 0))
            else:
                add_from_topic_btn = tk.Button(
                    slang_card,
                    text="＋ このトピックを単語帳に追加する",
                    font=("Arial", 9, "bold"),
                    bg="#2A2A2A",
                    fg="#D4AF37",  # 暗めの黄色（ゴールド）に変更
                    activebackground="#404040",
                    activeforeground="#D4AF37",
                    bd=1,
                    relief="solid",
                    command=lambda t=current_topic["title"], m=current_topic["meaning"]: self.add_slang_to_vocab(t, m)
                )
                add_from_topic_btn.pack(anchor="w", pady=(1, 0))

        if locked_count > 0:
            tk.Label(
                slang_card,
                text=f"🔒 あと {locked_count} 個のトピックがランクアップで解放されます！",
                font=("Arial", 8),
                bg="#1C1C24",
                fg="#888888"
            ).pack(anchor="w", pady=(2, 0))

    def add_slang_to_vocab(self, title, meaning):
        eng_key = title.lower()
        clean_meaning = meaning.replace("「", "").replace("」", "").split("／")[0]

        if eng_key not in vocabulary:
            vocabulary[eng_key] = clean_meaning
            self.save_data()
            self.play_click_sound()
            self.create_main_menu()

    def change_slang(self, direction, max_len):
        if max_len <= 0:
            return
        self.play_click_sound()
        self.slang_index = (self.slang_index + direction) % max_len
        self.create_main_menu()

    def open_rank_list(self):
        self.clear_window()
        c = self.current_text_color
        cur_tier, _, total_days, streak = self.get_current_rank_info()

        tk.Label(self.root, text="称号・ランク一覧", font=("Arial", 19, "bold"), bg="#121212", fg=c).pack(pady=(15, 5))
        tk.Label(self.root, text=f"現在：累計 {total_days}日 ／ 連続 {streak}日", font=("Arial", 11, "bold"), bg="#121212", fg="#00D76F").pack(pady=(0, 10))

        for tier in RANK_TIERS:
            unlocked = (total_days >= tier["min_total"] or streak >= tier["min_streak"])
            is_current = (tier["level"] == cur_tier["level"])

            bg_col = "#242432" if is_current else ("#1A1A1A" if unlocked else "#141414")
            border_w = 2 if is_current else 1

            card = tk.Frame(self.root, bg=bg_col, bd=border_w, relief="solid", padx=12, pady=8)
            card.pack(fill="x", padx=25, pady=4)

            status_mark = "【現在の称号】" if is_current else ("✓ 解放済み" if unlocked else "🔒 未解放")
            title_fg = tier["color"] if unlocked else "#666666"

            top_row = tk.Frame(card, bg=bg_col)
            top_row.pack(fill="x")

            tk.Label(
                top_row,
                text=f"Rank {tier['level']}  {tier['icon']} {tier['title']}",
                font=("Arial", 12, "bold"),
                bg=bg_col,
                fg=title_fg
            ).pack(side="left")

            tk.Label(
                top_row,
                text=status_mark,
                font=("Arial", 9, "bold"),
                bg=bg_col,
                fg="#FFD700" if is_current else ("#00D76F" if unlocked else "#666666")
            ).pack(side="right")

            if tier["level"] == 1:
                cond_text = "条件：アプリ開始時から獲得 ｜ 💡スラングLv1解放"
            else:
                cond_text = f"条件：累計スタンプ {tier['min_total']}日 または 連続学習 {tier['min_streak']}日 ｜ 💡スラングLv{tier['level']}解放"

            tk.Label(card, text=cond_text, font=("Arial", 9), bg=bg_col, fg="#AAAAAA" if unlocked else "#555555").pack(anchor="w", pady=(3, 0))

        tk.Button(self.root, text="カレンダーに戻る", font=("Arial", 12, "bold"), width=18, bg="#2A2A2A", fg=ACCENT_RED, activebackground="#404040", activeforeground=ACCENT_RED, bd=1, relief="solid",
                  command=lambda: (self.play_click_sound(), self.open_calendar())).pack(pady=15)

    def open_calendar(self):
        self.clear_window()
        c = self.current_text_color
        today = date.today()

        tk.Label(self.root, text="学習スタンプカレンダー", font=("Arial", 19, "bold"), bg="#121212", fg=ACCENT_RED).pack(pady=(10, 4))

        cur_tier, next_tier, total_days, streak = self.get_current_rank_info()
        month_prefix = f"{self.cal_year:04d}-{self.cal_month:02d}-"
        month_count = sum(1 for d in self.stamped_dates if d.startswith(month_prefix))

        summary_frame = tk.Frame(self.root, bg="#1A1A1A", bd=1, relief="solid", padx=10, pady=6)
        summary_frame.pack(fill="x", padx=18, pady=3)

        tk.Label(
            summary_frame,
            text=f"Rank {cur_tier['level']}：{cur_tier['icon']} {cur_tier['title']}",
            font=("Arial", 12, "bold"),
            bg="#1A1A1A",
            fg=cur_tier["color"]
        ).pack(pady=(0, 2))

        tk.Label(summary_frame, text=f"連続学習: {streak} 日 ｜ 今月: {month_count} 日 ｜ 累計: {total_days} 日", font=("Arial", 9, "bold"), bg="#1A1A1A", fg="#00D76F").pack(pady=1)

        if next_tier:
            rem_total = max(0, next_tier["min_total"] - total_days)
            rem_streak = max(0, next_tier["min_streak"] - streak)
            next_info = f"次の称号「{next_tier['icon']} {next_tier['title']}」まで\n累計あと{rem_total}日 ／ 連続あと{rem_streak}日"
        else:
            next_info = "すべての称号をコンプリートしました！"

        tk.Label(summary_frame, text=next_info, font=("Arial", 9), bg="#1A1A1A", fg="#E5C100", justify="center").pack(pady=(2, 3))

        tk.Button(
            summary_frame,
            text="称号・ランク一覧を見る",
            font=("Arial", 9, "bold"),
            bg="#2A2A2A",
            fg=cur_tier["color"],
            activebackground="#404040",
            activeforeground=cur_tier["color"],
            bd=1,
            relief="solid",
            command=lambda: (self.play_click_sound(), self.open_rank_list())
        ).pack(pady=(1, 0))

        nav_frame = tk.Frame(self.root, bg="#121212")
        nav_frame.pack(pady=6)

        prev_btn = tk.Button(nav_frame, text="◀ 前月", font=("Arial", 10, "bold"), bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                             command=self.prev_month)
        prev_btn.pack(side="left", padx=15)

        tk.Label(nav_frame, text=f"{self.cal_year}年 {self.cal_month}月", font=("Arial", 15, "bold"), bg="#121212", fg=c, width=12).pack(side="left")

        next_btn = tk.Button(nav_frame, text="翌月 ▶", font=("Arial", 10, "bold"), bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                             command=self.next_month)
        next_btn.pack(side="left", padx=15)

        cal_frame = tk.Frame(self.root, bg="#1A1A1A", bd=1, relief="solid", padx=6, pady=4)
        cal_frame.pack(padx=15, pady=2)

        weekdays = ["日", "月", "火", "水", "木", "金", "土"]
        for col, day_name in enumerate(weekdays):
            if col == 0:
                fg_col = "#FF6B6B"
            elif col == 6:
                fg_col = "#4DA6FF"
            else:
                fg_col = "#CCCCCC"
            tk.Label(cal_frame, text=day_name, font=("Arial", 10, "bold"), width=5, bg="#1A1A1A", fg=fg_col).grid(row=0, column=col, pady=2)

        cal_obj = calendar.Calendar(firstweekday=6)
        month_days = cal_obj.monthdayscalendar(self.cal_year, self.cal_month)
        stamped_set = set(self.stamped_dates)

        for row_idx, week in enumerate(month_days, start=1):
            for col_idx, day_num in enumerate(week):
                if day_num == 0:
                    cell = tk.Frame(cal_frame, width=48, height=44, bg="#141414")
                    cell.grid(row=row_idx, column=col_idx, padx=2, pady=1)
                    cell.pack_propagate(False)
                else:
                    d_str = f"{self.cal_year:04d}-{self.cal_month:02d}-{day_num:02d}"
                    is_stamped = d_str in stamped_set
                    is_today = (self.cal_year == today.year and self.cal_month == today.month and day_num == today.day)

                    cell_bg = "#263228" if is_stamped else "#222222"
                    border_width = 2 if is_today else 1

                    cell = tk.Frame(cal_frame, width=48, height=44, bg=cell_bg, bd=border_width, relief="solid")
                    cell.grid(row=row_idx, column=col_idx, padx=2, pady=1)
                    cell.pack_propagate(False)

                    day_fg = "#FFFFFF" if is_today else "#AAAAAA"
                    tk.Label(cell, text=str(day_num), font=("Arial", 9, "bold"), bg=cell_bg, fg=day_fg).pack(anchor="nw", padx=3, pady=(1, 0))

                    if is_stamped:
                        tk.Label(cell, text="★済", font=("Arial", 9, "bold"), bg=cell_bg, fg="#FFD700").pack(expand=True)
                    else:
                        tk.Label(cell, text="・", font=("Arial", 9), bg=cell_bg, fg="#444444").pack(expand=True)

        tk.Button(self.root, text="メニューに戻る", font=("Arial", 11, "bold"), width=18, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                  command=lambda: (self.play_click_sound(), self.create_main_menu())).pack(pady=8)

    def prev_month(self):
        self.play_click_sound()
        if self.cal_month == 1:
            self.cal_month = 12
            self.cal_year -= 1
        else:
            self.cal_month -= 1
        self.open_calendar()

    def next_month(self):
        self.play_click_sound()
        if self.cal_month == 12:
            self.cal_month = 1
            self.cal_year += 1
        else:
            self.cal_month += 1
        self.open_calendar()

    def open_stats(self):
        self.clear_window()
        c = self.current_text_color

        tk.Label(self.root, text="学習成績・スタッツ", font=("Arial", 20, "bold"), bg="#121212", fg=c).pack(pady=20)

        cur_tier, _, total_days, streak = self.get_current_rank_info()

        rank_frame = tk.Frame(self.root, bg="#1C1C24", bd=1, relief="solid", padx=15, pady=10)
        rank_frame.pack(fill="x", padx=40, pady=5)
        tk.Label(rank_frame, text="現在の称号", font=("Arial", 10), bg="#1C1C24", fg="#AAAAAA").pack()
        tk.Label(rank_frame, text=f"Rank {cur_tier['level']}：{cur_tier['icon']} {cur_tier['title']}", font=("Arial", 14, "bold"), bg="#1C1C24", fg=cur_tier["color"]).pack(pady=4)
        tk.Label(rank_frame, text=f"連続学習 {streak}日 ／ 累計スタンプ {total_days}日", font=("Arial", 10), bg="#1C1C24", fg="#E5C100").pack()

        if self.stats_total_answered > 0:
            accuracy = (self.stats_total_correct / self.stats_total_answered) * 100
        else:
            accuracy = 0.0

        stats_frame = tk.Frame(self.root, bg="#1A1A1A", bd=1, relief="solid")
        stats_frame.pack(fill="x", padx=40, pady=12)

        tk.Label(stats_frame, text=f"総解答回数: {self.stats_total_answered} 回", font=("Arial", 13, "bold"), bg="#1A1A1A", fg=c).pack(pady=10)
        tk.Label(stats_frame, text=f"累計正解数: {self.stats_total_correct} 回", font=("Arial", 13, "bold"), bg="#1A1A1A", fg=c).pack(pady=10)
        tk.Label(stats_frame, text=f"正答率: {accuracy:.1f} %", font=("Arial", 16, "bold"), bg="#1A1A1A", fg="#00D76F").pack(pady=10)

        total_wrong = (
            len(self.wrong_words_normal)
            + len(self.wrong_words_meaning)
            + len(self.wrong_words_spelling)
            + len(self.wrong_words_fill_blank)
        )
        tk.Label(self.root, text=f"現在復習待ちの間違い単語: {total_wrong} 語", font=("Arial", 11), bg="#121212", fg="#FF8C00").pack(pady=12)

        tk.Button(self.root, text="メニューに戻る", font=("Arial", 12, "bold"), width=18, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                  command=lambda: (self.play_click_sound(), self.create_main_menu())).pack(pady=20)

    def open_word_list(self):
        self.clear_window()
        c = self.current_text_color

        tk.Label(self.root, text=f"登録単語一覧 ({len(vocabulary)}語)", font=("Arial", 18, "bold"), bg="#121212", fg=c).pack(pady=10)

        container = tk.Frame(self.root, bg="#121212")
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)

        canvas = tk.Canvas(container, bg="#121212", highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#121212")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        if not vocabulary:
            tk.Label(scrollable_frame, text="登録されている単語はありません。", font=("Arial", 11), bg="#121212", fg=c).pack(pady=20)
        else:
            for eng, jp in sorted(vocabulary.items()):
                row_frame = tk.Frame(scrollable_frame, bg="#1A1A1A", bd=1, relief="solid")
                row_frame.pack(fill="x", pady=3, padx=5)

                word_label = tk.Label(row_frame, text=f"{eng} : {jp}", font=("Arial", 11, "bold"), bg="#1A1A1A", fg=c, width=17, anchor="w")
                word_label.pack(side="left", padx=8, pady=5)

                speak_btn = tk.Button(row_frame, text="🔊", font=("Arial", 10, "bold"), bg="#2A2A2A", fg=ACCENT_RED, activebackground="#404040", activeforeground=ACCENT_RED, bd=1, relief="solid",
                                      command=lambda e=eng: (self.play_click_sound(), self.speak_word(e)))
                speak_btn.pack(side="left", padx=2, pady=5)

                del_btn = tk.Button(row_frame, text="削除", font=("Arial", 10, "bold"), bg="#3A1A1A", fg="#FF6B6B", activebackground="#5A1A1A", activeforeground="#FF6B6B", bd=1, relief="solid",
                                    command=lambda e=eng: self.delete_word(e))
                del_btn.pack(side="right", padx=8, pady=5)

        tk.Button(self.root, text="メニューに戻る", font=("Arial", 12, "bold"), width=18, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                  command=lambda: (self.play_click_sound(), self.create_main_menu())).pack(pady=15)

    def delete_word(self, eng):
        if eng in vocabulary:
            del vocabulary[eng]
        if eng in self.wrong_words_normal:
            self.wrong_words_normal.remove(eng)
        if eng in self.wrong_words_meaning:
            self.wrong_words_meaning.remove(eng)
        if eng in self.wrong_words_spelling:
            self.wrong_words_spelling.remove(eng)
        if eng in self.wrong_words_fill_blank:
            self.wrong_words_fill_blank.remove(eng)

        self.save_data()
        self.play_click_sound()
        self.open_word_list()

    def open_settings(self):
        self.clear_window()
        c = self.current_text_color

        tk.Label(self.root, text="設定", font=("Arial", 20, "bold"), bg="#121212", fg=c).pack(pady=12)

        self.sound_var = tk.BooleanVar(value=self.sound_enabled)
        sound_check = tk.Checkbutton(
            self.root,
            text=" 効果音・音声を鳴らす",
            variable=self.sound_var,
            font=("Arial", 11),
            bg="#121212",
            fg=c,
            selectcolor="#2A2A2A",
            activebackground="#121212",
            activeforeground=c,
            command=self.toggle_sound
        )
        sound_check.pack(pady=3)

        tk.Label(self.root, text="効果音の音量", font=("Arial", 10, "bold"), bg="#121212", fg=c).pack(pady=(8, 1))

        self.volume_scale = tk.Scale(
            self.root,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            bg="#2A2A2A",
            fg=c,
            highlightbackground="#121212",
            troughcolor="#1E1E1E",
            font=("Arial", 9),
            command=self.update_volume
        )
        self.volume_scale.set(self.sound_volume)
        self.volume_scale.pack(pady=1)

        tk.Label(self.root, text="読み上げ音声の音量", font=("Arial", 10, "bold"), bg="#121212", fg=c).pack(pady=(8, 1))

        self.speech_scale = tk.Scale(
            self.root,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            bg="#2A2A2A",
            fg=c,
            highlightbackground="#121212",
            troughcolor="#1E1E1E",
            font=("Arial", 9),
            command=self.update_speech_volume
        )
        self.speech_scale.set(self.speech_volume)
        self.speech_scale.pack(pady=1)

        tk.Label(self.root, text="文字色テーマ変更", font=("Arial", 10, "bold"), bg="#121212", fg=c).pack(pady=(10, 3))

        color_frame = tk.Frame(self.root, bg="#121212")
        color_frame.pack(pady=2)

        colors = [
            ("#1E90FF", "ドジャーブルー"),
            ("#00D76F", "ミントグリーン"),
            ("#E5C100", "レモンイエロー"),
            ("#FF69B4", "ピンク"),
            ("#FF8C00", "オレンジ")
        ]

        for hex_code, color_name in colors:
            btn = tk.Button(
                color_frame,
                text=color_name,
                font=("Arial", 9, "bold"),
                width=22,
                bg="#2A2A2A",
                fg=hex_code,
                activebackground="#404040",
                activeforeground=hex_code,
                bd=1,
                relief="solid",
                command=lambda col=hex_code: self.change_text_color(col)
            )
            btn.pack(pady=2)

        tk.Button(self.root, text="メニューに戻る", font=("Arial", 11, "bold"), width=18, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                  command=lambda: (self.play_click_sound(), self.create_main_menu())).pack(pady=10)

    def toggle_sound(self):
        self.sound_enabled = self.sound_var.get()
        self.save_data()

    def update_volume(self, val):
        self.sound_volume = int(val)
        self.save_data()

    def update_speech_volume(self, val):
        self.speech_volume = int(val)
        self.save_data()

    def change_text_color(self, hex_code):
        self.current_text_color = hex_code
        self.save_data()
        self.play_click_sound()
        self.open_settings()

    def open_add_word(self):
        self.clear_window()
        c = self.current_text_color

        tk.Label(self.root, text="新しい単語の追加", font=("Arial", 16, "bold"), bg="#121212", fg=c).pack(pady=15)

        tk.Label(self.root, text="英語 / 熟語 / 派生語 (例: selfish):", font=("Arial", 11), bg="#121212", fg=c).pack()
        self.eng_entry = tk.Entry(self.root, font=("Arial", 12), width=25, bg="#2D2D2D", fg=c, insertbackground=c, bd=1)
        self.eng_entry.pack(pady=5)

        tk.Label(self.root, text="意味 (例: 利己的な):", font=("Arial", 11), bg="#121212", fg=c).pack()
        self.jp_entry = tk.Entry(self.root, font=("Arial", 12), width=25, bg="#2D2D2D", fg=c, insertbackground=c, bd=1)
        self.jp_entry.pack(pady=5)

        self.status_label = tk.Label(self.root, text="", font=("Arial", 11), bg="#121212", fg=c)
        self.status_label.pack(pady=5)

        tk.Button(self.root, text="追加する", font=("Arial", 12, "bold"), width=15, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                  command=lambda: (self.play_click_sound(), self.save_word())).pack(pady=10)
        tk.Button(self.root, text="メニューに戻る", font=("Arial", 12, "bold"), width=15, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                  command=lambda: (self.play_click_sound(), self.create_main_menu())).pack(pady=5)

    def save_word(self):
        eng = self.eng_entry.get().strip().lower()
        jp = self.jp_entry.get().strip()

        if not eng or not jp:
            self.status_label.config(text="エラー: 英語と意味を入力してください。")
            return

        if eng in vocabulary:
            self.status_label.config(text=f"エラー: 「{eng}」はすでに登録済みです。")
            return

        vocabulary[eng] = jp
        self.save_data()

        if eng in related_vocabulary_db:
            unregistered_related = [
                (r_eng, r_jp) for r_eng, r_jp in related_vocabulary_db[eng]
                if r_eng.lower() not in vocabulary
            ]
            if unregistered_related:
                self.open_related_suggestion(eng, unregistered_related)
                return

        self.status_label.config(text=f"「{eng} : {jp}」を追加しました！")
        self.eng_entry.delete(0, tk.END)
        self.jp_entry.delete(0, tk.END)

    def open_related_suggestion(self, main_eng, related_list):
        self.clear_window()
        c = self.current_text_color

        tk.Label(self.root, text="関連語・派生語の提案", font=("Arial", 16, "bold"), bg="#121212", fg=c).pack(pady=15)
        tk.Label(self.root, text=f"「{main_eng}」に関連する以下の単語・派生語も\n一緒に登録しますか？", font=("Arial", 11), bg="#121212", fg=c, justify="center").pack(pady=5)

        self.related_vars = {}

        frame = tk.Frame(self.root, bg="#121212")
        frame.pack(pady=10)

        for r_eng, r_jp in related_list:
            key = r_eng.lower()
            if key in vocabulary:
                continue

            var = tk.BooleanVar(value=True)
            self.related_vars[key] = (var, r_jp)

            chk = tk.Checkbutton(
                frame,
                text=f"{r_eng} : {r_jp}",
                variable=var,
                font=("Arial", 11),
                bg="#121212",
                fg=c,
                selectcolor="#2A2A2A",
                activebackground="#121212",
                activeforeground=c
            )
            chk.pack(anchor="w", pady=3)

        tk.Button(self.root, text="選択した項目を追加して完了", font=("Arial", 12, "bold"), width=24, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                  command=lambda: (self.play_click_sound(), self.save_selected_related())).pack(pady=15)

        tk.Button(self.root, text="スキップしてメニューへ", font=("Arial", 12, "bold"), width=24, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                  command=lambda: (self.play_click_sound(), self.create_main_menu())).pack(pady=5)

    def save_selected_related(self):
        for r_eng, (var, r_jp) in self.related_vars.items():
            if var.get() and r_eng not in vocabulary:
                vocabulary[r_eng] = r_jp
        self.save_data()
        self.create_main_menu()

    def start_quiz(self, mode="normal"):
        self.quiz_mode = mode

        if mode == "retry_normal":
            self.words = list(self.wrong_words_normal)
        elif mode == "retry_meaning":
            self.words = list(self.wrong_words_meaning)
        elif mode == "retry_spelling":
            self.words = list(self.wrong_words_spelling)
        elif mode == "retry_fill_blank":
            self.words = list(self.wrong_words_fill_blank)
        elif mode == "fill_blank":
            self.words = [w for w in vocabulary.keys() if w.lower() in EXAMPLE_SENTENCES]
            if not self.words:
                return
        else:
            if not vocabulary:
                return
            self.words = list(vocabulary.keys())

        random.shuffle(self.words)
        self.current_index = 0
        self.score = 0

        self.show_quiz_question()

    def show_quiz_question(self):
        self.root.unbind("<Return>")
        self.clear_window()
        c = self.current_text_color

        if self.current_index >= len(self.words):
            old_tier, _, _, _ = self.get_current_rank_info()
            is_new_stamp = self.stamp_today()
            new_tier, next_tier, total_days, streak = self.get_current_rank_info()
            ranked_up = new_tier["level"] > old_tier["level"]

            if "retry" in self.quiz_mode:
                mode_text = "（復習モード）"
            elif self.quiz_mode == "meaning_to_eng":
                mode_text = "（意味→英語モード）"
            elif self.quiz_mode == "spelling":
                mode_text = "（スペル入力モード）"
            elif self.quiz_mode == "fill_blank":
                mode_text = "（例文穴埋めモード）"
            else:
                mode_text = ""

            tk.Label(self.root, text=f"クイズ終了！{mode_text}", font=("Arial", 18, "bold"), bg="#121212", fg=c).pack(pady=15)
            tk.Label(self.root, text=f"正解数: {self.score} / {len(self.words)}", font=("Arial", 16), bg="#121212", fg=c).pack(pady=6)

            if ranked_up:
                rankup_box = tk.Frame(self.root, bg="#2E1D3B", bd=2, relief="solid", padx=15, pady=10)
                rankup_box.pack(pady=8)
                tk.Label(rankup_box, text="🎊 RANK UP! 称号＆新スラングが解放されました！ 🎊", font=("Arial", 11, "bold"), bg="#2E1D3B", fg="#FFD700").pack()
                tk.Label(
                    rankup_box,
                    text=f"Rank {new_tier['level']}：{new_tier['icon']} {new_tier['title']}",
                    font=("Arial", 14, "bold"),
                    bg="#2E1D3B",
                    fg=new_tier["color"]
                ).pack(pady=4)

            stamp_box = tk.Frame(self.root, bg="#1E2B22", bd=1, relief="solid", padx=15, pady=12)
            stamp_box.pack(pady=10)

            if is_new_stamp:
                stamp_msg = "★ 今日の学習スタンプを獲得しました！ ★"
            else:
                stamp_msg = "★ 今日の学習スタンプは獲得済みです！"

            tk.Label(stamp_box, text=stamp_msg, font=("Arial", 12, "bold"), bg="#1E2B22", fg="#FFD700").pack(pady=2)
            tk.Label(stamp_box, text=f"連続学習: {streak} 日 ｜ 累計スタンプ: {total_days} 日", font=("Arial", 11, "bold"), bg="#1E2B22", fg="#00D76F").pack(pady=2)
            tk.Label(
                stamp_box,
                text=f"現在ランク：Rank {new_tier['level']} {new_tier['icon']} {new_tier['title']}",
                font=("Arial", 10, "bold"),
                bg="#1E2B22",
                fg=new_tier["color"]
            ).pack(pady=(4, 0))

            tk.Button(self.root, text="カレンダー・称号を見る", font=("Arial", 11, "bold"), width=20, bg="#2A2A2A", fg=ACCENT_RED, activebackground="#404040", activeforeground=ACCENT_RED, bd=1, relief="solid",
                      command=lambda: (self.play_click_sound(), self.open_calendar())).pack(pady=6)

            tk.Button(self.root, text="メニューに戻る", font=("Arial", 12, "bold"), width=20, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                      command=lambda: (self.play_click_sound(), self.create_main_menu())).pack(pady=6)
            return

        self.current_word = self.words[self.current_index]
        correct_meaning = vocabulary[self.current_word]

        actual_mode = self.quiz_mode
        if actual_mode == "retry_normal":
            actual_mode = "normal"
        elif actual_mode == "retry_meaning":
            actual_mode = "meaning_to_eng"
        elif actual_mode == "retry_spelling":
            actual_mode = "spelling"
        elif actual_mode == "retry_fill_blank":
            actual_mode = "fill_blank"

        self.current_actual_mode = actual_mode

        if actual_mode == "spelling":
            prompt_title = f"【スペル入力】 第 {self.current_index + 1} 問 / 全 {len(self.words)} 問"
            prompt_main = correct_meaning
            prompt_instruction = "英単語・派生語を半角で入力してください："

            tk.Label(self.root, text=prompt_title, font=("Arial", 11), bg="#121212", fg=c).pack(pady=10)
            tk.Label(self.root, text=prompt_main, font=("Arial", 24, "bold"), bg="#121212", fg=c).pack(pady=15)
            tk.Label(self.root, text=prompt_instruction, font=("Arial", 11), bg="#121212", fg=c).pack(pady=5)

            self.spelling_entry = tk.Entry(self.root, font=("Arial", 14), width=22, bg="#2D2D2D", fg=c, insertbackground=c, justify="center", bd=1)
            self.spelling_entry.pack(pady=10)
            self.spelling_entry.focus_set()

            self.spelling_entry.bind("<Return>", lambda event: self.check_spelling_answer())

            ans_btn = tk.Button(self.root, text="解答する (Enter)", font=("Arial", 12, "bold"), width=18, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                                command=self.check_spelling_answer)
            ans_btn.pack(pady=15)

        elif actual_mode == "fill_blank":
            eng_sentence, jp_translation = EXAMPLE_SENTENCES[self.current_word.lower()]

            prompt_title = f"【例文の穴埋め】 第 {self.current_index + 1} 問 / 全 {len(self.words)} 問"
            prompt_instruction = "(   ) に入る最も適切な語を選んでください："

            correct_choice = self.current_word.lower()
            other_words = [k.lower() for k in vocabulary.keys() if k.lower() != correct_choice]
            sample_count = min(3, len(other_words))
            choices = random.sample(other_words, sample_count)
            choices.append(correct_choice)
            random.shuffle(choices)

            self.current_correct_answer = correct_choice

            tk.Label(self.root, text=prompt_title, font=("Arial", 11), bg="#121212", fg=c).pack(pady=10)
            tk.Label(self.root, text=eng_sentence, font=("Arial", 16, "bold"), bg="#121212", fg=c, wraplength=360, justify="center").pack(pady=12)
            tk.Label(self.root, text=f"訳: {jp_translation}", font=("Arial", 11), bg="#121212", fg="#A0A0A0", wraplength=360, justify="center").pack(pady=5)
            tk.Label(self.root, text=prompt_instruction, font=("Arial", 11), bg="#121212", fg=c).pack(pady=8)

            for choice in choices:
                btn = tk.Button(self.root, text=choice, font=("Arial", 12), width=24,
                                bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                                command=lambda c_val=choice: self.check_answer(c_val))
                btn.pack(pady=5)

        else:
            if actual_mode == "meaning_to_eng":
                prompt_title = f"【意味から英語】 第 {self.current_index + 1} 問 / 全 {len(self.words)} 問"
                prompt_main = correct_meaning
                prompt_instruction = "正しい英単語を選んでください："

                correct_choice = self.current_word.upper()
                other_words = [k.upper() for k in vocabulary.keys() if k != self.current_word]
                sample_count = min(3, len(other_words))
                choices = random.sample(other_words, sample_count)
                choices.append(correct_choice)
                random.shuffle(choices)

                self.current_correct_answer = correct_choice
            else:
                mode_label = "【復習】" if "retry" in self.quiz_mode else ""
                prompt_title = f"{mode_label} 第 {self.current_index + 1} 問 / 全 {len(self.words)} 問"
                prompt_main = self.current_word.upper()
                prompt_instruction = "意味として正しいものを選んでください："

                correct_choice = correct_meaning
                other_meanings = [v for k, v in vocabulary.items() if v != correct_choice]
                sample_count = min(3, len(other_meanings))
                choices = random.sample(other_meanings, sample_count)
                choices.append(correct_choice)
                random.shuffle(choices)

                self.current_correct_answer = correct_choice

            tk.Label(self.root, text=prompt_title, font=("Arial", 11), bg="#121212", fg=c).pack(pady=10)
            tk.Label(self.root, text=prompt_main, font=("Arial", 24, "bold"), bg="#121212", fg=c).pack(pady=15)
            tk.Label(self.root, text=prompt_instruction, font=("Arial", 11), bg="#121212", fg=c).pack(pady=5)

            for choice in choices:
                btn = tk.Button(self.root, text=choice, font=("Arial", 12), width=24,
                                bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                                command=lambda c_val=choice: self.check_answer(c_val))
                btn.pack(pady=6)

    def check_spelling_answer(self):
        user_input = self.spelling_entry.get().strip().lower()
        correct = self.current_word.lower()

        self.stats_total_answered += 1
        self.clear_window()
        c = self.current_text_color

        self.speak_word(self.current_word)

        prompt_display = f"意味: {vocabulary[self.current_word]}"

        if user_input == correct:
            result_top = "正解です！ 🎉"
            result_color = "#00D76F"
            detail_text = f"あなたの入力: {user_input}"
            detail_color = c
            self.score += 1
            self.stats_total_correct += 1
            self.play_sound(is_correct=True)
            if self.quiz_mode == "retry_spelling" and self.current_word in self.wrong_words_spelling:
                self.wrong_words_spelling.remove(self.current_word)
        else:
            result_top = "残念...不正解です。"
            result_color = "#FF4500"
            detail_text = f"あなたの入力: {user_input}\n正解: {self.current_word.upper()}"
            detail_color = "#FF4500"
            self.play_sound(is_correct=False)
            if self.current_word not in self.wrong_words_spelling:
                self.wrong_words_spelling.append(self.current_word)

        self.save_data()

        tk.Label(self.root, text=prompt_display, font=("Arial", 18, "bold"), bg="#121212", fg=c).pack(pady=10)
        
        speak_btn = tk.Button(self.root, text="🔊 発音を聞く", font=("Arial", 11, "bold"), bg="#2A2A2A", fg=ACCENT_RED, activebackground="#404040", activeforeground=ACCENT_RED, bd=1, relief="solid",
                              command=lambda: (self.play_click_sound(), self.speak_word(self.current_word)))
        speak_btn.pack(pady=4)

        tk.Label(self.root, text=result_top, font=("Arial", 16, "bold"), bg="#121212", fg=result_color).pack(pady=4)
        tk.Label(self.root, text=detail_text, font=("Arial", 13, "bold"), bg="#121212", fg=detail_color, justify="center").pack(pady=10)

        self.current_index += 1
        self.root.bind("<Return>", lambda event: self.show_quiz_question())

        next_btn = tk.Button(self.root, text="次の問題へ (Enter)", font=("Arial", 12, "bold"), width=18, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                             command=self.show_quiz_question)
        next_btn.pack(pady=15)
        next_btn.focus_set()

    def check_answer(self, selected):
        self.stats_total_answered += 1
        self.clear_window()
        c = self.current_text_color

        if self.current_actual_mode == "meaning_to_eng" or self.current_actual_mode == "fill_blank":
            target_word = self.current_correct_answer
        else:
            target_word = self.current_word

        self.speak_word(target_word)

        correct = self.current_correct_answer

        if self.current_actual_mode == "meaning_to_eng":
            prompt_display = f"意味: {vocabulary[self.current_word]}"
            correct_display = f"「{self.current_word.upper()}」"
        elif self.current_actual_mode == "fill_blank":
            eng_sentence, _ = EXAMPLE_SENTENCES[self.current_word.lower()]
            completed_sentence = eng_sentence.replace("(   )", f"[{correct}]")
            prompt_display = completed_sentence
            correct_display = f"「{correct}」"
        else:
            prompt_display = f"英単語: {self.current_word.upper()}"
            correct_display = f"「{correct}」"

        if selected == correct:
            result_top = "正解です！ 🎉"
            result_color = "#00D76F"
            detail_text = ""
            self.score += 1
            self.stats_total_correct += 1
            self.play_sound(is_correct=True)
            if self.quiz_mode == "retry_normal" and self.current_word in self.wrong_words_normal:
                self.wrong_words_normal.remove(self.current_word)
            elif self.quiz_mode == "retry_meaning" and self.current_word in self.wrong_words_meaning:
                self.wrong_words_meaning.remove(self.current_word)
            elif self.quiz_mode == "retry_fill_blank" and self.current_word in self.wrong_words_fill_blank:
                self.wrong_words_fill_blank.remove(self.current_word)
        else:
            result_top = "残念...不正解です。"
            result_color = "#FF4500"
            detail_text = f"正解は {correct_display} でした。"
            self.play_sound(is_correct=False)
            if self.current_actual_mode == "normal":
                if self.current_word not in self.wrong_words_normal:
                    self.wrong_words_normal.append(self.current_word)
            elif self.current_actual_mode == "meaning_to_eng":
                if self.current_word not in self.wrong_words_meaning:
                    self.wrong_words_meaning.append(self.current_word)
            elif self.current_actual_mode == "fill_blank":
                if self.current_word not in self.wrong_words_fill_blank:
                    self.wrong_words_fill_blank.append(self.current_word)

        self.save_data()

        tk.Label(self.root, text=prompt_display, font=("Arial", 16, "bold"), bg="#121212", fg=c, wraplength=360, justify="center").pack(pady=10)

        speak_btn = tk.Button(self.root, text="🔊 発音を聞く", font=("Arial", 11, "bold"), bg="#2A2A2A", fg=ACCENT_RED, activebackground="#404040", activeforeground=ACCENT_RED, bd=1, relief="solid",
                              command=lambda: (self.play_click_sound(), self.speak_word(target_word)))
        speak_btn.pack(pady=4)

        tk.Label(self.root, text=result_top, font=("Arial", 16, "bold"), bg="#121212", fg=result_color).pack(pady=4)

        if detail_text:
            tk.Label(self.root, text=detail_text, font=("Arial", 14, "bold"), bg="#121212", fg="#FF4500", justify="center").pack(pady=10)
        else:
            tk.Label(self.root, text="", bg="#121212").pack(pady=6)

        self.current_index += 1
        self.root.bind("<Return>", lambda event: self.show_quiz_question())

        next_btn = tk.Button(self.root, text="次の問題へ (Enter)", font=("Arial", 12, "bold"), width=18, bg="#2A2A2A", fg=c, activebackground="#404040", activeforeground=c, bd=1, relief="solid",
                             command=self.show_quiz_question)
        next_btn.pack(pady=15)
        next_btn.focus_set()


if __name__ == "__main__":
    root = tk.Tk()
    app = VocabApp(root)
    root.mainloop()