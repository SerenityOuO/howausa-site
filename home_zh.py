"""繁體中文首頁（第 3 版）。build.py 只在產生 zh-Hant/index.html 時用這支，其他頁面和其他語言不受影響。

- 圖和影片：img/v3/；auto-4x5 的影片放進來就會自動接上，沒有影片時只顯示同名海報。
- 日夜：<html class="dark"> 是夜晚。.d 只在白天出現、.n 只在夜晚出現。
"""
import html
import re
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMG = ROOT / "img/v3"
# Android 正式上架：Android 鈕和 Android 手機上的浮動鈕都連 Google Play
PLAY = "https://play.google.com/store/apps/details?id=com.yuzuki.howausa"

HANT = {
    "h1": ["刷完卡，", "帳就填好了"],
    "lead": ["刷卡通知一來，", "金額、店名先填好，", "你看過再記。"],
    "autoAlt": "羊毛氈棉棉兔坐在窗邊，木桌上依序出現刷卡畫面、刷卡通知、已經填好金額、分類、帳戶和時間的待確認卡，最後按下記進帳本",
    "demo": "示意",
    "boards": [
        ("auto", "自動記帳", [
            ("swipe", "滑卡記帳", "待確認卡片往右滑記進帳本，往左滑丟掉"),
            ("merge", "自動合併", "刷一次卡跳出兩則 NT$180 的通知，疊成同一張卡片"),
            ("guard", "安全守護你的資料", "要送給 AI 的通知內容，名字和帳號先換成紫色標籤"),
        ]),
        ("detail", "畫面裡的小細節", [
            ("bloom", "花和水跟著預算變", "白天的窗邊，小雛菊跟著結餘開花，生態瓶的水跟著剩下的預算變少"),
            ("recap", "月末回顧", "每月回顧：分類吊牌掛在繩子上，寫著各花了多少錢"),
            ("journal", "手帳風格的預算收支", "白天的主頁像一本手帳，預算和收支貼在紙上"),
        ]),
    ],
    "merge": {"bank": "銀行", "wallet": "Apple Pay", "amount": "180", "shop": "小巷麵店", "split": "拆開", "two": "兩則通知"},
    "night": {
        "h": ["天黑了，", "房間點起燈"],
        "alt": "夜晚的 App 主頁：窗邊點著蠟燭和燈串，棉棉兔坐在木桌上",
        # 夜晚小視窗：img/v5/<名字>.mp4＋.jpg
        "board": ("nights", "晚上換一種樣子", [
            ("n1", "分頁變成一排燈泡", "在設定點夜晚主題，夜色從按的地方擴散開來，上方的分頁變成一排燈泡"),
            ("n2", "鍵盤換成暗色玻璃", "夜晚的記一筆：暗色玻璃的數字鍵盤，按出 NT$65"),
        ]),
    },
    "couple": {
        "h": ["兩個人記同一本，", "也能分帳"],
        "alt": "兩個人一起記同一本帳，一筆可以照比例分給兩個人",
        "book": "我們家",
        "rows": [("cap", "超市", "我", "-386"), ("bare", "看電影", "另一半", "-640")],
    },
    "tag": "10 月",
    "bye": ["帳存在你自己的", "手機和雲端。"],
    "description": "刷卡通知一來，金額、店名先填好，你看過再記。棉棉兔陪你記帳，兩個人可以記同一本。",
    "ui": {"skip": "跳到內容", "prev": "上一張", "next": "下一張", "swipe": "，左右滑動看更多", "foot": "頁尾"},
}

EN = {
    "h1": ["Pay by card,", "the entry's already filled in"],
    "autoAlt": "A felt bunny sits by the window; a card payment, its alert, and a filled-in entry with amount, category, account and time appear on the desk, then it's saved",
    "boards": [
        ("auto", "It logs itself", [
            ("swipe", "Swipe to save", "Swipe a pending card right to save it, left to toss it"),
            ("merge", "Two alerts, one entry", "One card payment sends two alerts; they stack into a single card"),
            ("guard", "Private details masked first", "Before anything goes to AI, names and account numbers turn into purple tags"),
        ]),
        ("detail", "Little touches", [
            ("bloom", "Flowers bloom as you save", "By the window, daisies open with your savings and the terrarium's water drops as the budget runs down"),
            ("recap", "Your monthly recap", "Monthly recap: category tags hang on a string, each showing what you spent"),
            ("journal", "A budget like a paper journal", "The home screen looks like a journal page, with the budget and totals taped on"),
        ]),
    ],
    "night": {
        "h": ["Night falls,", "the room lights up"],
        "alt": "The app at night: candles and string lights by the window, the felt bunny on the desk",
        "board": ("nights", "Different after dark", [
            ("n1", "Tabs turn into little bulbs", "Choosing the night theme in Settings, darkness spreads from your tap and the tabs become a row of bulbs"),
            ("n2", "A dark glass keypad", "Adding an entry at night: a dark glass keypad typing in 65"),
        ]),
    },
    "couple": {"h": ["One ledger for two,", "with easy splits"], "alt": "Two people share one ledger, and an expense can be split by ratio",
               "book": "Our home", "rows": [("cap", "Groceries", "Me", "-386"), ("bare", "Movie night", "Partner", "-640")]},
    "merge": {"bank": "Bank", "wallet": "Apple Pay", "amount": "180", "shop": "Noodle shop", "split": "Split", "two": "2 alerts"},
    "tag": "Oct",
    "bye": ["Your ledger stays", "on your phone", "and in your own cloud."],
    "description": "Pay by card and the entry is already filled in. Just check it and save. A felt bunny keeps you company, and two people can share one ledger.",
    "ui": {"skip": "Skip to content", "prev": "Previous", "next": "Next", "swipe": " — swipe for more", "foot": "Footer"},
}
HANS = {
    "h1": ["刷完卡，", "账就填好了"],
    "autoAlt": "羊毛毡棉棉兔坐在窗边，木桌上依次出现刷卡、刷卡通知、已经填好金额、分类、账户和时间的待确认卡，最后点下记入账本",
    "boards": [
        ("auto", "自动记账", [
            ("swipe", "滑一下就记好", "待确认卡片往右滑记入账本，往左滑丢掉"),
            ("merge", "自动合并", "刷一次卡弹出两条通知，叠成同一张卡片"),
            ("guard", "隐私信息先打码", "要发给 AI 的通知内容，名字和账号先换成紫色标签"),
        ]),
        ("detail", "藏在界面里的小细节", [
            ("bloom", "花和水跟着预算变", "白天的窗边，小雏菊跟着结余开花，生态瓶的水跟着剩下的预算变少"),
            ("recap", "月末回顾", "每月回顾：分类吊牌挂在绳子上，写着各花了多少"),
            ("journal", "手账风的预算收支", "白天的首页像一本手账，预算和收支贴在纸上"),
        ]),
    ],
    "night": {
        "h": ["天黑了，", "房间亮起灯"],
        "alt": "夜晚的 App 首页：窗边点着蜡烛和灯串，棉棉兔坐在木桌上",
        "board": ("nights", "晚上换个样子", [
            ("n1", "标签变成一串小灯泡", "在设置里点夜晚主题，夜色从点的地方扩散开，上方的标签变成一串灯泡"),
            ("n2", "键盘换成深色玻璃", "夜晚记一笔：深色玻璃的数字键盘，输入 65"),
        ]),
    },
    "couple": {"h": ["两个人记一本账，", "还能按比例分账"], "alt": "两个人一起记同一本账，一笔可以按比例分给两个人",
               "book": "我们家", "rows": [("cap", "超市", "我", "-386"), ("bare", "看电影", "另一半", "-640")]},
    "merge": {"bank": "银行", "wallet": "Apple Pay", "amount": "180", "shop": "巷口面馆", "split": "拆开", "two": "两条通知"},
    "tag": "10 月",
    "bye": ["账存在你自己的", "手机和云端。"],
    "description": "刷完卡，金额和商家先帮你填好，看一眼再记。棉棉兔陪你记账，两个人也能记同一本。",
    "ui": {"skip": "跳到正文", "prev": "上一张", "next": "下一张", "swipe": "，左右滑动查看更多", "foot": "页脚"},
}
JA = {
    "h1": ["カードで払ったら、", "もう家計簿に入ってる"],
    "autoAlt": "窓辺に羊毛フェルトのうさぎ。机の上にカード払い、その通知、金額・カテゴリ・口座・時間が入った確認カードが順に出てきて、最後に記録する",
    "boards": [
        ("auto", "自動でつける家計簿", [
            ("swipe", "スワイプで記録", "確認待ちのカードを右にスワイプで記録、左で破棄"),
            ("merge", "ふたつの通知をひとつに", "1回のカード払いで届く2件の通知が、1枚のカードにまとまる"),
            ("guard", "個人情報は先に隠す", "AIに送る前に、名前や口座番号が紫のタグに置き換わる"),
        ]),
        ("detail", "ちいさなこだわり", [
            ("bloom", "貯まると花が咲く", "窓辺のデイジーは残ったお金で咲き、ボトルの水は予算が減るほど少なくなる"),
            ("recap", "月末のふりかえり", "月末のふりかえり：カテゴリのタグがひもに吊るされ、それぞれの金額が書いてある"),
            ("journal", "手帳みたいな予算と収支", "昼のホームは手帳のページのよう。予算と収支が紙に貼ってある"),
        ]),
    ],
    "night": {
        "h": ["日が暮れると、", "お部屋に灯りがともる"],
        "alt": "夜のホーム画面：窓辺にキャンドルと電球、木の机に羊毛フェルトのうさぎ",
        "board": ("nights", "夜はちょっと違う顔", [
            ("n1", "タブが電球になる", "設定で夜のテーマを選ぶと、押したところから夜が広がり、上のタブが電球の列になる"),
            ("n2", "キーボードも夜色に", "夜の記録画面：ガラスのような暗いキーボードで 65 と入力"),
        ]),
    },
    "couple": {"h": ["ふたりで同じ家計簿、", "割り勘もできる"], "alt": "ふたりで同じ家計簿をつけ、ひとつの支出を割合で分けられる",
               "book": "わが家", "rows": [("cap", "スーパー", "わたし", "-386"), ("bare", "映画", "パートナー", "-640")]},
    "merge": {"bank": "銀行", "wallet": "Apple Pay", "amount": "180", "shop": "そば屋", "split": "分ける", "two": "通知 2 件"},
    "tag": "10月",
    "bye": ["家計簿は、", "あなたのスマホと", "クラウドに。"],
    "description": "カードで払うと、金額とお店が先に入る家計簿。羊毛フェルトのうさぎと一緒に、ゆるっとつけられます。ふたりで同じ家計簿も。",
    "ui": {"skip": "本文へ", "prev": "前へ", "next": "次へ", "swipe": "（左右にスワイプ）", "foot": "フッター"},
}

COPY = {"zh-Hant": HANT, "en": EN, "ja": JA, "zh-Hans": HANS}
CUR = {"zh-Hant": "NT$", "en": "$", "ja": "¥", "zh-Hans": "¥"}


CSS = """
:root{--bg:#EDE3D4;--paper:#FBF7F0;--ink:#4A3C34;--mute:#6A574C;--rose:#C9767A;--cta:#AE565C;--cta-ink:#FFFDFA;--line:rgba(74,60,52,.16);--mark:rgba(244,205,120,.62);
--tape:repeating-linear-gradient(90deg,#F3D48C 0 9px,#F8E3B3 9px 18px);--shadow:0 1px 1px rgba(74,60,52,.06),0 14px 30px -14px rgba(74,60,52,.38);
--hand:"LXGW WenKai TC","Huninn","Kaiti TC","PingFang TC",serif;--ui:"Huninn","PingFang TC","Noto Sans TC",system-ui,sans-serif;
--f1:34px;--f2:26px;--f3:18px;--f4:15px;--ease:cubic-bezier(.22,.7,.25,1);color-scheme:light}
html.dark,.nf{--bg:#0D0A08;--paper:#211A15;--ink:#FFF3E3;--mute:#CDBDAC;--rose:#F6B1A8;--cta:#FFC27A;--cta-ink:#2B1A12;--line:rgba(255,236,214,.14);--mark:rgba(255,194,122,.26);
--tape:linear-gradient(90deg,rgba(255,194,122,.34),rgba(255,214,164,.22));--shadow:0 1px 0 rgba(255,243,227,.16) inset,0 24px 44px -22px #000;color-scheme:dark}
/* 首屏固定白天：夜晚模式也是，離開首屏才入夜 */
html.dark .dayz{--bg:#EDE3D4;--paper:#FBF7F0;--ink:#4A3C34;--mute:#6A574C;--rose:#C9767A;--cta:#AE565C;--cta-ink:#FFFDFA;--line:rgba(74,60,52,.16);--mark:rgba(244,205,120,.62);
--tape:repeating-linear-gradient(90deg,#F3D48C 0 9px,#F8E3B3 9px 18px);--shadow:0 1px 1px rgba(74,60,52,.06),0 14px 30px -14px rgba(74,60,52,.38);color-scheme:light;color:var(--ink);background:var(--bg) url(../img/v3/paper.webp);min-height:min(100svh,760px);padding-bottom:40px}
.dayz{position:relative;isolation:isolate}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-padding-top:16px}
body{margin:0;background:var(--bg);color:var(--ink);font:400 var(--f4)/1.7 var(--ui);overflow-x:hidden}
.sky{position:absolute;inset:0 0 auto;height:760px;z-index:-1;pointer-events:none;background:linear-gradient(112deg,rgba(255,236,190,.95) 0,rgba(255,236,190,0) 26%,rgba(255,240,206,.7) 34%,rgba(255,240,206,0) 52%,rgba(255,240,206,.45) 60%,rgba(255,240,206,0) 76%),radial-gradient(120% 90% at 0 0,#FFF3D6,rgba(255,243,214,0) 70%);-webkit-mask-image:linear-gradient(#000,transparent);mask-image:linear-gradient(#000,transparent)}
body::before{content:"";position:fixed;inset:0;z-index:-2;background:var(--bg) url(../img/v3/paper.webp);}
html.dark body::before{background:radial-gradient(70% 46% at 12% 22%,rgba(255,194,122,.09),transparent 70%),radial-gradient(70% 46% at 92% 74%,rgba(246,177,168,.07),transparent 70%),#0D0A08}
img,video{display:block;max-width:100%}
h1,h2,p,figure{margin:0}
h1,h2{font-family:var(--hand);font-weight:700;text-wrap:balance}
h1{font-size:var(--f1);line-height:1.24;letter-spacing:.01em}
h2{font-size:var(--f2);line-height:1.32}
.lead{font-size:var(--f3);line-height:1.65;color:var(--mute)}
.cap{color:var(--mute);line-height:1.65}
h1 span:last-child{background:linear-gradient(transparent 62%,var(--mark) 62% 92%,transparent 92%)}
h1 span,h2 span,.lead span,.bye span{display:inline-block}
html.dark .d,html:not(.dark) .n{display:none!important}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.wrap{max-width:1120px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-right)) 0 max(16px,env(safe-area-inset-left))}
section{margin-top:48px}
:focus-visible{outline:3px solid var(--cta);outline-offset:3px;border-radius:8px}
.skip{position:absolute;left:16px;top:-60px;z-index:9;background:var(--paper);padding:8px 16px;border-radius:999px}.skip:focus{top:8px}
/* 頁首 */
.top{display:flex;align-items:center;justify-content:space-between;gap:8px;padding-top:max(8px,env(safe-area-inset-top));height:64px}
.brand{display:flex;align-items:center;gap:8px;min-height:44px;text-decoration:none;color:inherit;font:700 var(--f3)/1 var(--hand);white-space:nowrap}
.brand img{width:40px;height:40px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 2px var(--paper)}
.tools{display:flex;gap:8px}
.lang{position:relative;display:flex}
.lang select{height:44px;border-radius:999px;border:1px solid var(--line);background:var(--paper);color:var(--ink);font:400 var(--f4)/1 var(--ui);cursor:pointer}
.lang select{appearance:none;-webkit-appearance:none;padding:0 32px 0 16px}
.lang::after{content:"";position:absolute;right:16px;top:50%;width:7px;height:7px;margin-top:-6px;border:solid var(--ink);border-width:0 1.8px 1.8px 0;transform:rotate(45deg);pointer-events:none}
/* 按鈕 */
.cta{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.cta.one,.cta.single{grid-template-columns:1fr}
html:lang(en) h1{font-size:calc(var(--f1) * .82)}
@media (max-width:699px){.cta{grid-template-columns:1fr}}  /* 手機寬兩顆上下排（加了 Google Play 後中文也放不下） */
.btn{display:flex;align-items:center;justify-content:center;min-height:56px;padding:8px;border-radius:999px;text-decoration:none;white-space:nowrap;font:700 var(--f3)/1.2 var(--hand);transition:transform .2s var(--ease),box-shadow .2s var(--ease)}
.btn.p{background:var(--cta);color:var(--cta-ink);box-shadow:0 10px 20px -10px var(--cta)}
.btn.s{background:var(--paper);color:var(--ink);border:1px solid var(--line)}
.btn:active{transform:scale(.97)}
/* 相片：紙框＋紙膠帶；夜晚是暗色玻璃＋燈色 */
.photo{position:relative;background:var(--paper);padding:8px;border-radius:20px;box-shadow:var(--shadow)}
:is(html.dark,.nf) .photo,:is(html.dark,.nf) .sheet{background:linear-gradient(180deg,rgba(74,58,45,.62),rgba(33,26,21,.82));border:1px solid rgba(255,236,214,.12)}
.photo.t::before{content:"";position:absolute;z-index:3;left:50%;top:-12px;width:96px;height:24px;margin-left:-48px;transform:rotate(-2.5deg);background:var(--tape);opacity:.94;clip-path:polygon(0 0,100% 0,97.5% 25%,100% 50%,97.5% 75%,100% 100%,0 100%,2.5% 75%,0 50%,2.5% 25%)}
.vid{position:relative;overflow:hidden;border-radius:13px;background:var(--bg);aspect-ratio:var(--ar)}
.vid img,.vid video,.vid picture{position:absolute;inset:0;width:100%;height:100%}
.vid img,.vid video{object-fit:cover}
.vid video{opacity:0;transition:opacity .4s}
.vid video.on{opacity:1}
.pic{border-radius:13px;width:100%;height:auto}
html.dark .dayz .photo{background:var(--paper);border:0}
.night .photo{box-shadow:0 1px 0 rgba(255,243,227,.18) inset,0 0 80px 4px rgba(255,180,94,.16),0 30px 60px -24px #000}
/* 天黑：照 App 換主題，夜色從一點擴散成圓；跟著捲動走，往回捲就退回白天 */
.nf{position:relative;color:var(--ink);background:#0D0A08}
html.dark .nf{background:radial-gradient(70% 40% at 50% 0,rgba(255,170,90,.07),transparent 70%),#0D0A08}
.fall{position:relative;height:140svh}
.stage{position:sticky;top:0;height:100svh;overflow:hidden}
.day-l,.night-l{position:absolute;inset:0;display:grid;justify-items:center;align-content:start;padding:26svh 24px 0;text-align:center}
.night-l{--ink:#FFF3E3;--mark:rgba(255,194,122,.26);color:var(--ink);background:radial-gradient(42% 30% at 50% 40%,rgba(255,180,94,.2),transparent 72%),#0D0A08;clip-path:circle(0 at 50% 40%);will-change:clip-path}
.fh{font:700 var(--f1)/1.3 var(--hand);text-wrap:balance}
.fh span{display:inline-block}.night-l .fh{text-shadow:0 0 28px rgba(255,180,94,.35)}
.fh span:last-child{background:linear-gradient(transparent 62%,var(--mark) 62% 92%,transparent 92%)}
/* 板塊：一排卡片，可以往右滑 */
.board,.solo{margin-top:56px}
.bh{display:flex;align-items:end;justify-content:space-between;gap:16px;margin-bottom:8px}
.nxs{display:none;gap:12px}
.nx{width:52px;height:52px;padding:0;border-radius:50%;border:1px solid var(--line);background:var(--paper);color:var(--ink);display:grid;place-items:center;cursor:pointer;box-shadow:var(--shadow);transition:opacity .25s,transform .2s var(--ease),box-shadow .25s}
.nx svg{width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.nx:disabled{opacity:.3;cursor:default;box-shadow:none}
.row-s{display:grid;grid-auto-flow:column;grid-auto-columns:min(80%,320px);gap:16px;overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x mandatory;margin:0 -16px;padding:16px 16px 24px;scroll-padding:0 16px;scrollbar-width:none;outline-offset:-3px}
.row-s::-webkit-scrollbar{display:none}
.card{display:grid;grid-template-rows:auto auto;align-content:start;gap:12px;scroll-snap-align:start;min-width:0}
.card h3{margin:0;font:700 var(--f3)/1.45 var(--hand);text-wrap:balance}.card h3 span{display:inline-block}
.fit{position:relative;display:grid;align-content:center;aspect-ratio:4/3;border-radius:13px;overflow:hidden;background:var(--bg) url(../img/v3/paper.webp)}
:is(html.dark,.nf) .fit{background:#17110D}
.fit>img{width:100%;height:auto}
.fit .mtag{top:16px}
html.past .fab{--cta:#FFC27A;--cta-ink:#2B1A12}
/* 捲到天黑那段時下載鈕先淡出，不蓋到標題 */
html.infall .fab.on{opacity:0;visibility:hidden;transform:translate(-50%,24px);transition:opacity .25s,transform .3s var(--ease),visibility 0s .3s}
.fit .mg{border-radius:0;background:none}html.dark .fit .mg{background:none}
.fit .sheet{background:none!important;border:0!important;box-shadow:none;padding:16px}
.fit.live{display:block}.fit.live .vid{position:absolute;inset:0;aspect-ratio:auto;border-radius:0}
.js .row-s.hint .card{animation:nudge 1s var(--ease) .2s both}
@keyframes nudge{0%,100%{translate:0}40%{translate:-36px}}
.night .photo{box-shadow:0 1px 0 rgba(255,243,227,.18) inset,0 0 80px 4px rgba(255,180,94,.16),0 30px 60px -24px #000}
.night{margin-top:0}
/* 版面 */
.hero{margin-top:8px;display:grid;gap:16px}
.wrap>.board:first-child{margin-top:40px}
.hero .txt{display:grid;gap:4px}
.cta-d{display:none}
.cta-m{margin-top:0}
.head{display:grid;gap:8px;margin-bottom:16px}
.dots{display:flex;justify-content:center;gap:8px}
.dots i{width:8px;height:8px;border-radius:50%;background:var(--ink);opacity:.22;transition:opacity .3s}
.dots i.on{opacity:.8}
.sheet{position:relative;background:var(--paper);border-radius:20px;box-shadow:var(--shadow);padding:24px 16px 32px}
.bye.sheet.t::before{left:50%;margin-left:-48px}
.sheet.t::before{content:"";position:absolute;left:24px;top:-12px;width:96px;height:24px;transform:rotate(-4deg);background:var(--tape);clip-path:polygon(0 0,100% 0,97.5% 25%,100% 50%,97.5% 75%,100% 100%,0 100%,2.5% 75%,0 50%,2.5% 25%)}
.book{font:700 var(--f3)/1.4 var(--hand);margin-bottom:8px}
.book span{background:linear-gradient(transparent 56%,var(--mark) 56% 94%,transparent 94%);padding:0 4px;margin-left:-4px}
.row{display:flex;align-items:center;gap:16px;min-height:72px;padding:8px 0}
.row+.row{border-top:1px dashed var(--line)}
.row img{width:clamp(56px,4.4vw,80px);height:auto;aspect-ratio:1;border-radius:50%;object-fit:cover;background:#E9D8C6}
.row div{flex:1;min-width:0;line-height:1.5}
.row b{display:block;font:400 var(--f3)/1.4 var(--ui)}
.row em{font:700 var(--f2)/1 Georgia,"Times New Roman",serif;color:var(--rose);font-style:normal}
/* 示意：貼在框邊的小紙條；不是 App 真畫面的都貼 */
.lab{position:absolute;z-index:4;right:16px;bottom:-14px;padding:0 10px;border-radius:6px;background:var(--paper);border:1px solid var(--line);color:var(--mute);font-size:var(--f4);line-height:26px;transform:rotate(-2deg)}
.hero .lab{bottom:-8px}
:is(html.dark,.nf) .lab{background:#33271F}html.dark .dayz .lab{background:var(--paper)}
.mtag{position:absolute;z-index:3;left:50%;top:-14px;width:96px;height:28px;margin-left:-48px;transform:rotate(-2.5deg);display:grid;place-items:center;background:var(--tape);color:var(--ink);font:700 var(--f3)/1 var(--hand);clip-path:polygon(0 0,100% 0,97.5% 25%,100% 50%,97.5% 75%,100% 100%,0 100%,2.5% 75%,0 50%,2.5% 25%)}
html.dark .mtag{background:#6B5236;color:#FFE9CB}
/* 兩則通知疊成一張：進畫面播一次，停下來的樣子就是完整的一張圖 */
.mg{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1.25fr);gap:8px;align-items:center;aspect-ratio:900/395;padding:0 12px;border-radius:13px;background:var(--bg) url(../img/v3/paper.webp);overflow:hidden}
html.dark .mg{background:radial-gradient(90% 120% at 70% 40%,rgba(255,194,122,.12),transparent 70%),#17110D}
.slips{display:grid;gap:10px}
.slip,.one{background:#FFFDF9;border-radius:12px;box-shadow:0 1px 1px rgba(74,60,52,.08),0 8px 16px -10px rgba(74,60,52,.55)}
html.dark :is(.slip,.one){background:#33281F;box-shadow:0 1px 0 rgba(255,243,227,.14) inset,0 10px 18px -10px #000}
.slip{display:flex;align-items:center;gap:8px;padding:8px;line-height:1.3;white-space:nowrap}
.slip:first-child{transform:rotate(-1.6deg)}.slip:last-child{transform:translateX(4px) rotate(1.2deg)}
.slip b{display:block;font-weight:400;color:var(--mute)}
.ic{flex:none;width:30px;height:30px;border-radius:8px;display:grid;place-items:center;background:#8B7B69;color:#fff;font:400 12px/1 var(--ui)}
.ic.p{background:#B4636A}
.arw{width:24px;height:24px;fill:none;stroke:var(--mute);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.pile{position:relative}
.pile u{position:absolute;inset:0;border-radius:12px;background:#F6EEDF;border:1px solid var(--line)}
html.dark .pile u{background:#2A2019}
.pile .g1{transform:rotate(-4deg)}.pile .g2{transform:rotate(3deg)}
.one{position:relative;padding:10px 12px;display:grid;gap:2px}
.one div{display:flex;align-items:center;justify-content:space-between;gap:4px;white-space:nowrap}
.one b{font:700 var(--f3)/1.4 var(--hand)}
.one .sp{color:var(--mute);text-decoration:underline dotted;text-underline-offset:4px}
.one em{font:700 var(--f2)/1.15 Georgia,"Times New Roman",serif;font-style:normal;color:var(--rose)}
.one em small{font:400 var(--f4)/1 var(--ui);margin-right:4px}
.one .src{justify-content:flex-start;color:var(--mute)}
.one .ic{width:20px;height:20px;border-radius:6px;font-size:9px}
.js .mg .slip,.js .mg .pile u,.js .mg .one,.js .mg .arw{opacity:0}
.js .go .slip{animation:drop .5s var(--ease) .25s both}
.js .go .slip:last-child{animation-delay:.6s}
.js .go .arw{animation:fade .3s linear 1.15s both}
.js .go .pile .g1{--x:-118%;--y:-26%;--r:-4deg;animation:fly .6s var(--ease) 1.2s both}
.js .go .pile .g2{--x:-118%;--y:26%;--r:3deg;animation:fly .6s var(--ease) 1.4s both}
.js .go .one{animation:fade .35s linear 1.9s both}
@keyframes drop{from{opacity:0;translate:0 -18px}to{opacity:1;translate:0 0}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes fly{from{opacity:0;transform:translate(var(--x),var(--y)) scale(.8)}25%{opacity:1}to{opacity:1;transform:rotate(var(--r))}}
/* 手機：離開首屏後，底部一顆下載鈕 */
.fab{position:fixed;z-index:8;left:50%;bottom:calc(16px + env(safe-area-inset-bottom));transform:translate(-50%,24px);opacity:0;visibility:hidden;min-height:52px;padding:8px 32px;box-shadow:0 12px 26px -10px rgba(40,20,14,.7);transition:opacity .25s,transform .3s var(--ease),visibility 0s .3s}
.fab.on{opacity:1;visibility:visible;transform:translate(-50%,0);transition:opacity .25s,transform .3s var(--ease)}
.desk{position:relative;isolation:isolate;margin-top:48px;padding:112px 0 0}
.desk::before{content:"";position:absolute;z-index:-1;inset:0;background:radial-gradient(80% 70% at 50% 30%,rgba(255,180,94,.16),transparent 70%),linear-gradient(rgba(16,9,5,.58),rgba(13,10,8,.84)),url(../img/v3/desk.webp) center top/cover;-webkit-mask-image:linear-gradient(transparent,#000 120px);mask-image:linear-gradient(transparent,#000 120px);pointer-events:none}
.desk section{margin:0}
.desk footer{position:relative;color:#E6D3BF;margin-top:16px}
.bye{text-align:center;display:grid;gap:24px;max-width:max(760px,52vw);margin:0 auto!important;padding:32px 16px 24px!important}
.bye p{font:700 var(--f2)/1.5 var(--hand)}
footer{margin-top:48px;padding:0 0 max(32px,env(safe-area-inset-bottom));text-align:center;color:var(--mute)}
footer nav{display:flex;flex-wrap:wrap;justify-content:center;gap:0 24px}
footer a{display:inline-flex;align-items:center;min-height:44px;color:inherit;text-underline-offset:4px}
/* 進場：同一個節奏；沒有 JS 或減少動態時直接出現 */
.js .rv{opacity:0;transform:translateY(16px)}
.js .rv.in{opacity:1;transform:none;transition:opacity .5s var(--ease),transform .5s var(--ease)}
@media (prefers-reduced-motion:reduce){.js .rv,.js .mg .slip,.js .mg .pile u,.js .mg .one,.js .mg .arw{opacity:1}.js .rv{transform:none}.fab,.fab.on{transform:translate(-50%,0)}*{transition:none!important;animation:none!important}}
@media (hover:hover){.btn:not(.fab):hover{transform:translateY(-2px)}}
@media (max-width:999px){
.hero .photo{width:max(272px,min(100%,(100svh - 240px)*.8 + 16px));margin:8px auto 0}
.hero{min-height:calc(100svh - 72px);align-content:center}html.dark .dayz{padding-bottom:24px}
}
@media (min-width:1000px){.fab,.dots{display:none}}
@media (min-width:1000px){html.dark .dayz{min-height:100svh}}
@media (max-width:379px){.mg{padding:0 6px;gap:3px;font-size:13px}.slip{padding:6px;gap:5px}.slip .ic{width:22px;height:22px;font-size:9px;border-radius:6px}.slip:last-child{transform:rotate(1.2deg)}.arw{width:14px;height:14px}.one{padding:8px}.one b{font-size:15px}.one .ic{width:18px;height:18px;font-size:8px}}
@media (min-width:700px) and (max-width:999px){.mg{padding:0 40px;gap:24px;font-size:var(--f3)}}
@media (max-width:359px){:root{--f1:30px;--f2:23px;--f3:17px}.lang select{padding:0 26px 0 12px}.lang::after{right:12px}.brand{font-size:16px}.btn{padding:8px 4px;font-size:16px}}
@media (min-width:700px) and (max-width:999px){.wrap{max-width:600px}}
@media (min-width:700px){.cta{grid-template-columns:repeat(2,minmax(0,200px))}.bye .cta{justify-content:center}}
@media (min-width:1000px){
:root{--f1:clamp(64px,6.2vw,120px);--f2:clamp(32px,2.5vw,48px);--f3:clamp(20px,1.55vw,28px);--f4:clamp(16px,1.25vw,20px)}
.wrap{max-width:clamp(1120px,80vw,1520px)}
section{margin-top:128px}
.top{height:88px}
.hero{margin-top:8px;grid-template-columns:minmax(0,1fr) auto;gap:48px;align-items:center}
.hero .txt{gap:32px}
.cta-d{display:block;margin-top:0}.cta-d .cta,.bye .cta{grid-template-columns:repeat(2,max-content);gap:16px}.btn{padding:8px 32px;min-height:clamp(56px,4.4vw,72px)}.cta-m{display:none}
.photo{padding:12px;border-radius:24px}.vid,.pic{border-radius:14px}
.head{gap:8px;margin-bottom:24px}
.hero .vid{height:clamp(460px,min(100svh - 176px,49vw),800px)}
.mg{padding:0 20px;gap:16px;font-size:var(--f3)}.mg .one .src{font-size:var(--f4)}.slips{gap:16px}.slip{padding:clamp(8px,.9vw,16px);gap:12px}.ic{width:40px;height:40px;border-radius:10px;font-size:15px}.one{padding:clamp(10px,1.1vw,20px) clamp(16px,1.5vw,28px)}.one .ic{width:26px;height:26px;font-size:11px}.arw{width:32px;height:32px}
.sheet{padding:32px 32px 40px}
.board,.solo{margin-top:144px}.board:first-child{margin-top:96px}
.bh{margin-bottom:8px}.bh h2{font-size:clamp(40px,3.4vw,60px)}.nxs{display:flex}.nx:not(:disabled):hover{transform:translateY(-2px)}
.row-s{grid-auto-columns:calc((100% - 64px) / 2.4);gap:32px;margin:0 -24px;padding:24px 24px 40px;scroll-padding:0 24px;-webkit-mask-image:linear-gradient(90deg,transparent,#000 24px,#000 calc(100% - 120px),transparent);mask-image:linear-gradient(90deg,transparent,#000 24px,#000 calc(100% - 120px),transparent);transition:-webkit-mask-image .3s}
.row-s.end{-webkit-mask-image:linear-gradient(90deg,transparent,#000 24px);mask-image:linear-gradient(90deg,transparent,#000 24px)}
/* 只有兩張：電腦上平分整排，不用滑也不放左右鈕 */
.board.two .row-s{grid-auto-columns:calc((100% - 32px) / 2);-webkit-mask-image:none;mask-image:none}.board.two .nxs{display:none}
.card{gap:16px}
.solo{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,min(42%,500px));gap:64px;align-items:center}.solo .bh{margin:0}
.night{padding-top:0}.night .photo{max-width:1100px;margin:0 auto}

.bye{gap:32px;padding:56px 40px 48px!important}
.desk{margin-top:96px;padding-top:144px}.desk::before{background-image:radial-gradient(60% 70% at 50% 30%,rgba(255,180,94,.16),transparent 70%),linear-gradient(rgba(16,9,5,.58),rgba(13,10,8,.84)),url(../img/v3/desk-lg.webp)}.desk footer{margin-top:64px}
}
@media (min-width:1000px) and (max-width:1199px){.mg{font-size:var(--f4)}.slip .ic{width:30px;height:30px;font-size:12px}.wrap{max-width:1120px}.hero{gap:32px}.cta-d .cta{grid-template-columns:minmax(0,260px)}:root{--f1:60px}}
/* 橫的首屏（日文兔兔房間）：手機不硬撐滿一屏，電腦文字和畫面五五開 */
@media (max-width:999px){.hero.land{min-height:0;align-content:start}.hero.land .photo{width:100%}}
@media (min-width:1000px){html:lang(ja) .hero:not(.land) h1{font-size:min(var(--f1) * .8,4vw)}html:lang(ja) .hero h1>span{white-space:nowrap}}
@media (min-width:1000px){.hero.land{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.hero.land .vid{height:auto}.hero.land h1{font-size:min(var(--f1) * .8,3.6vw)}.hero.land .photo{width:100%}}
"""

JS = """<script>(function(){
var falls=[].slice.call(document.querySelectorAll('.fall')),sq=0,past=false;
var R=document.documentElement,rm=matchMedia('(prefers-reduced-motion: reduce)'),c=navigator.connection||{};
// 一律照捲動走：首屏到共享是白天，捲到天黑段才入夜（不跟手機的深色模式）
var top=true;function bar(){document.querySelector('meta[name=theme-color]').content=past?'#0D0A08':'#EDE3D4'}
function quiet(){return rm.matches||c.saveData||/2g/.test(c.effectiveType||'')}
function want(v){return v.dataset.day}
function load(v,s){v.classList.remove('on');v.setAttribute('src',s);v.load();if(v.dataset.t)v.addEventListener('loadedmetadata',function(){v.currentTime=+v.dataset.t},{once:true})}
function sync(v){
  var s=want(v);if(!s)return;
  if(quiet()||!v.seen||(v.dataset.t&&!document.querySelector('.hero img').complete)){v.pause();if(quiet())v.classList.remove('on');return}
  if(v.getAttribute('src')!==s)load(v,s)
  var p=v.play();if(p&&p.catch)p.catch(function(){})
}
function show(v){if(v.dataset.t&&v.seeking){v.addEventListener('seeked',function(){show(v)},{once:true});return}if(v.requestVideoFrameCallback)v.requestVideoFrameCallback(function(){v.classList.add('on')});else v.classList.add('on')}
var vs=[].slice.call(document.querySelectorAll('video[data-day]'));
vs.forEach(function(v){v.muted=true;v.addEventListener('playing',function(){show(v)});v.addEventListener('error',function(){v.classList.remove('on')})});
// 天黑：捲到這段，夜色從畫面中間擴散成圓，捲完剛好蓋滿；往回捲就縮回去

function ease(p){return p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2}
function scrub(){sq=0;var h=innerHeight,w=innerWidth,infall=false;past=false;falls.forEach(function(f){var n=f.querySelector('.night-l');if(!f.offsetHeight)return;var r=f.getBoundingClientRect(),p=(h*.6-r.top)/(r.height-h*.4);p=p<0?0:p>1?1:p;
  if(r.bottom<h*.5)past=true;if(r.top<h*.85&&r.bottom>h*.15)infall=true;n.style.clipPath='circle('+(ease(p)*Math.hypot(w*.5,h*.6)*1.02).toFixed(1)+'px at 50% 40%)'});R.classList.toggle('past',past);R.classList.toggle('infall',infall);bar()}
addEventListener('scroll',function(){if(!sq)sq=requestAnimationFrame(scrub)},{passive:true});addEventListener('resize',scrub);
// 板塊：一排卡片往右滑；電腦用左右鈕，到底就把右邊的淡出拿掉
[].forEach.call(document.querySelectorAll('.board'),function(b){var s=b.querySelector('.row-s'),cs=s.children,ds=b.querySelectorAll('.dots i'),l=b.querySelector('.nx.l'),r=b.querySelector('.nx.r'),q=0;
  function stepW(){return cs[1]?cs[1].offsetLeft-cs[0].offsetLeft:s.clientWidth}
  function upd(){q=0;var x=s.scrollLeft,max=s.scrollWidth-s.clientWidth,end=x>max-4,i=end?cs.length-1:Math.round(x/stepW());l.disabled=x<4;r.disabled=end;s.classList.toggle('end',end);for(var k=0;k<ds.length;k++)ds[k].classList.toggle('on',k===i)}
  s.addEventListener('scroll',function(){if(!q)q=requestAnimationFrame(upd)},{passive:true});addEventListener('resize',upd);upd();
  l.onclick=function(){s.scrollBy({left:-stepW(),behavior:rm.matches?'auto':'smooth'})};r.onclick=function(){s.scrollBy({left:stepW(),behavior:rm.matches?'auto':'smooth'})};
  s.addEventListener('animationend',function(){s.classList.remove('hint')});
  s.addEventListener('pointerdown',function(){s.classList.remove('hint')},{once:true})});
rm.addEventListener&&rm.addEventListener('change',function(){vs.forEach(sync)});
document.getElementById('lang-select').onchange=function(e){var v=e.target.value;try{localStorage.setItem('mm-lang',v)}catch(x){}location.href='../'+v+'/index.html'};
scrub();
if('IntersectionObserver' in window){
  var ro=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('in');ro.unobserve(x.target)}})},{rootMargin:'0px 0px -8% 0px'});
  [].forEach.call(document.querySelectorAll('.rv'),function(x){ro.observe(x)});
  var mo=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('go');mo.unobserve(x.target)}})},{threshold:.7});[].forEach.call(document.querySelectorAll('.mg'),function(x){mo.observe(x)});
  // 手機第一次看到一排卡片時，輕輕往左帶一下，看得出右邊還有
  var ho=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){ho.unobserve(x.target);if(!rm.matches&&x.target.scrollLeft<4&&x.target.scrollWidth>x.target.clientWidth+4&&matchMedia('(max-width:999px)').matches)x.target.classList.add('hint')}})},{threshold:.8});
  [].forEach.call(document.querySelectorAll('.row-s'),function(x){ho.observe(x)});
  var fab=document.querySelector('.fab'),end=false,hero=document.querySelector('.hero');
  if(/Android/i.test(navigator.userAgent)&&fab.dataset.a){fab.href='https://play.google.com/store/apps/details?id=com.yuzuki.howausa';fab.textContent=fab.dataset.a}
  var fo=new IntersectionObserver(function(es){es.forEach(function(x){if(x.target===hero)top=x.isIntersecting;else end=x.isIntersecting});fab.classList.toggle('on',!top&&!end);bar()});
  fo.observe(hero);fo.observe(document.querySelector('.desk'));
  var hv=document.querySelector('.hero video');if(hv){var hi=document.querySelector('.hero img'),first=function(){if(!quiet()&&!hv.getAttribute('src'))load(hv,want(hv));sync(hv)};if(hi.complete)first();else hi.addEventListener('load',first,{once:true})}
  var go=function(){var io=new IntersectionObserver(function(es){es.forEach(function(x){x.target.seen=x.isIntersecting;sync(x.target)})},{threshold:.45});vs.forEach(function(v){io.observe(v)})};
  if(document.readyState==='complete')go();else addEventListener('load',go);
}else{R.classList.remove('js');vs.forEach(function(v){v.seen=true;sync(v)})}
})()</script>"""

EARLY = """<script>document.documentElement.classList.add('js')</script>"""


# 繁中 Android 頁：內容和結構不動，只換成首頁同一套底色、字和按鈕
ANDROID_CSS = """
:root{--bg:#EDE3D4;--card:#FBF7F0;--ink:#4A3C34;--mute:#6A574C;--line:rgba(74,60,52,.16);--honey:#FBF7F0;--peach:#FBF7F0;--cta:#AE565C;--cta-ink:#FFFDFA;--chip:#F3E6CF;--link:#9A4A50;--shadow:0 1px 1px rgba(74,60,52,.06),0 14px 30px -14px rgba(74,60,52,.38);--bw:1px;--r:20px;--hand:"LXGW WenKai TC","Huninn","Kaiti TC","PingFang TC",serif}
html.dark{--bg:#0D0A08;--card:#211A15;--ink:#FFF3E3;--mute:#CDBDAC;--line:rgba(255,236,214,.14);--honey:#211A15;--peach:#211A15;--cta:#FFC27A;--cta-ink:#2B1A12;--shadow:0 1px 0 rgba(255,243,227,.16) inset,0 24px 44px -22px #000}
body,html.dark body{background:var(--bg)}
html:not(.dark) .deco{background:linear-gradient(112deg,rgba(255,236,190,.95) 0,rgba(255,236,190,0) 26%,rgba(255,240,206,.7) 34%,rgba(255,240,206,0) 52%) top/100% 760px no-repeat,url(../img/v3/paper.webp)}
html.dark .deco::before{inset:0;filter:none;background:radial-gradient(70% 46% at 12% 22%,rgba(255,194,122,.09),transparent 70%),radial-gradient(70% 46% at 92% 74%,rgba(246,177,168,.07),transparent 70%)}html.dark .deco::after{display:none}
.wrap{max-width:560px;gap:24px}
.brand img{border:0;box-shadow:0 0 0 2px var(--card)}
.theme,.lang select{height:44px;font:400 15px var(--ui);box-shadow:none}.theme{padding:0 16px 0 12px}.lang select{padding:0 30px 0 16px}
.nav a{padding:10px 16px;font-size:15px;box-shadow:none}.nav a.on{background:var(--chip)}
.card{padding:24px 16px}html.dark .card{background:linear-gradient(180deg,rgba(74,58,45,.62),rgba(33,26,21,.82));backdrop-filter:none}
.card.honey::before{content:"";position:absolute;left:50%;top:-12px;width:96px;height:24px;margin-left:-48px;transform:rotate(-2.5deg);background:repeating-linear-gradient(90deg,#F3D48C 0 9px,#F8E3B3 9px 18px);clip-path:polygon(0 0,100% 0,97.5% 25%,100% 50%,97.5% 75%,100% 100%,0 100%,2.5% 75%,0 50%,2.5% 25%)}
html.dark .card.honey::before{background:linear-gradient(90deg,rgba(255,194,122,.34),rgba(255,214,164,.22))}
.card h2{font-size:26px;line-height:1.32}.sub,.note,.step p,.tips,.step .wait,.guide summary,footer{font-size:15px}
.step h3{font-size:18px;line-height:1.5}.num{background:var(--chip);border:0}
html.dark .num{background:rgba(255,194,122,.16)}
.btn,.step .btn{min-height:48px;padding:8px 24px;font:700 17px/1.2 var(--hand);border:0;box-shadow:0 10px 20px -10px var(--cta)}
.btn:active{transform:scale(.97)}
.guide summary{min-height:44px;display:flex;align-items:center}
footer a{display:inline-flex;align-items:center;min-height:44px}
@media (min-width:700px){.card{padding:32px}}
"""


def android_look(page: str) -> str:
    page = page.replace("</style>", ANDROID_CSS + "</style>", 1)
    return page.replace('content="#fcf4e6"', 'content="#EDE3D4"').replace('content="#0A0806"', 'content="#0D0A08"')


def both(name, alt, w, h):
    """日夜各一張（用不到的那張不會下載）。"""
    e = html.escape
    return "".join(f'<img class="pic {c}" src="../img/v3/{name}-{m}.webp" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async">'
                   for c, m in (("d", "day"), ("n", "night")))


SEP = [""]  # 英文段和段之間要空格，中日文不用


def spans(parts):
    """一段一段不拆開的字，避免一行只剩一兩個字。"""
    return SEP[0].join(f"<span>{html.escape(x)}</span>" for x in ([parts] if isinstance(parts, str) else parts))


def vid(inner, attrs="", ar="1206/940", vid_id=""):
    i = f' id="{vid_id}"' if vid_id else ""
    v = f'<video muted loop playsinline preload="none" tabindex="-1" aria-hidden="true" {attrs}></video>' if attrs else ""
    return f'<div class="vid"{i} style="--ar:{ar}">{inner}{v}</div>'


def page(*, T, site, langs, ios_link, social, lang="zh-Hant", android=True) -> str:
    e = html.escape
    C = COPY[lang]
    SEP[0] = " " if lang == "en" else ""
    U = C["ui"]
    cur = CUR[lang] if lang == "zh-Hant" else ""  # 影片裡金額是 NT$，其他語言頁面不寫幣別，免得和影片打架
    andr = f'<a class="btn s" href="{PLAY}" target="_blank" rel="noopener">{e(T["ctaPlay"])}</a>' if android else ""
    cta = (f'<div class="cta{"" if android else " single"}"><a class="btn p" href="{ios_link}" target="_blank" rel="noopener">{e(T["ctaTest"])}</a>'
           f'{andr}</div>')
    has = lambda n: (IMG / n).exists()
    # data-t：海報是影片的哪一秒，影片從那一格開始播，接得上
    V5 = ROOT / "img/v5"
    # 首屏刷卡影片：該語言版 img/v5/hero_<lang>.mp4（＋.webp、-lg.webp）有就用，沒有用繁中
    hb = f"../img/v5/hero_{lang}" if (V5 / f"hero_{lang}.mp4").exists() else "../img/v3/auto-4x5"
    attrs = f'data-day="{hb}.mp4" data-t="4.75"' if has("auto-4x5.mp4") else ""
    auto = vid(f'<picture><source media="(min-width:1000px)" srcset="{hb}-lg.webp"><img src="{hb}.webp" alt="{e(C.get("autoAlt") or C.get("heroAlt", ""))}" width="760" height="950" fetchpriority="high"></picture>', attrs, "4/5").replace('preload="none"', 'preload="metadata"')
    land = False  # 日文首屏也改回刷卡流程（主管 11-30），兔兔房間版型停用
    if land:
        # 日文首屏（沒有直式 hero_ja 時）：兔兔房間（img/v5/hero_ja.mp4＋.jpg 有就用，沒有用 img/home/ja-day）
        hv, hp, hw, hh = (("../img/v5/hero_ja.mp4", "../img/v5/hero_ja.jpg", 1080, 810) if (V5 / "hero_ja.mp4").exists()
                          else ("../img/home/ja-day.mp4", "../img/home/ja-day.jpg", 720, 562))
        auto = vid(f'<img src="{hp}" alt="{e(C["heroAlt"])}" width="{hw}" height="{hh}" fetchpriority="high">',
                   f'poster="{hp}" data-day="{hv}"', f"{hw}/{hh}").replace('preload="none"', 'preload="metadata"')
        hero_pre = f'<link rel="preload" as="image" href="{hp}" fetchpriority="high">'
    else:
        hero_pre = (f'<link rel="preload" as="image" href="{hb}.webp" media="(max-width:999px)" fetchpriority="high">\n'
                    f'<link rel="preload" as="image" href="{hb}-lg.webp" media="(min-width:1000px)" fetchpriority="high">')
    M = C["merge"]
    ic = lambda c, t: f'<i class="ic{c}" style="font-style:normal">{t}</i>'
    bank, pay = ic("", "銀"), ic(" p", "Pay")
    slip = lambda i, n: f'<div class="slip">{i}<span><b>{e(n)}</b>{cur}{e(M["amount"])}</span></div>'
    merge = lambda alt: (f'<div class="mg" role="img" aria-label="{e(alt)}"><div class="slips">{slip(bank, M["bank"])}{slip(pay, M["wallet"])}</div>'
                         '<svg class="arw" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12h17M14 6l6 6-6 6"/></svg>'
                         f'<div class="pile"><u class="g1"></u><u class="g2"></u><div class="one"><div><b>{e(M["shop"])}</b><span class="sp">{e(M["split"])}</span></div>'
                         f'<em><small>{cur}</small>{e(M["amount"])}</em><div class="src">{bank}{pay}{e(M["two"])}</div></div></div></div>')
    P = C["couple"]
    rows = "".join(f'<div class="row"><img src="../img/v3/av-{a}.webp" alt="" width="56" height="56" loading="lazy" decoding="async"><div><b>{e(t)}</b>{e(w)}</div><em>{e(m)}</em></div>' for a, t, w, m in P["rows"])
    img = lambda src, alt, w, h, c="": f'<img class="{c}" src="{src}" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async">'
    dn = lambda n, alt, w=960, h=605: img(f"../img/v3/{n}-day.webp", alt, w, h, "d") + img(f"../img/v3/{n}-night.webp", alt, w, h, "n")
    # 小視窗影片（1080×810、4:3）：img/v5/<名字>.mp4＋.jpg 有就用影片，沒有就放現有畫面
    hold = {
        "swipe": lambda alt: vid(dn("swipe", alt), 'data-day="../img/v3/swipe-day.mp4" data-night="../img/v3/swipe-night.mp4"', "960/605"),
        "merge": merge,
        "guard": lambda alt: dn("mask", alt, 900, 395),
        "bloom": lambda alt: img("../img/home/zh-Hant-room-day.jpg", alt, 900, 534),
        "recap": lambda alt: dn("recap", alt) + f'<span class="mtag">{e(C["tag"])}</span>',
        "journal": lambda alt: dn("budget", alt),
        "couple": lambda alt: f'<div class="sheet"><p class="book"><span>{e(P["book"])}</span></p>{rows}</div>',
        "n1": lambda alt: img("../img/v3/budget-night.webp", alt, 960, 605),
        "n2": lambda alt: img("../img/v3/swipe-night.webp", alt, 960, 605),
    }

    def media(n, alt):
        k = f"{n}_{lang}" if (V5 / f"{n}_{lang}.mp4").exists() else n  # 該語言的版本有就用，沒有先用繁中
        if (V5 / f"{k}.mp4").exists():
            poster = f"../img/v5/{k}.jpg"
            return '<div class="fit live">' + vid(img(poster, alt, 1080, 810), f'poster="{poster}" data-day="../img/v5/{k}.mp4"', "4/3") + "</div>"
        return f'<div class="fit">{hold[n](alt)}</div>'

    def card(n, t, alt):
        return f'<article class="card"><h3>{spans(t)}</h3><div class="photo">{media(n, alt)}</div></article>'

    arrow = lambda d, lab: (f'<button type="button" class="nx {d}" aria-label="{lab}"><svg viewBox="0 0 24 24" aria-hidden="true">'
                            f'<path d="{"M15 5l-7 7 7 7" if d == "l" else "M9 5l7 7-7 7"}"/></svg></button>')

    def board(bid, h, cards):
        dots = "".join("<i></i>" for _ in cards)
        two = " two" if len(cards) == 2 else ""
        return (f'<section class="board rv{two}" id="{bid}"><div class="bh"><h2>{spans(h)}</h2><div class="nxs">{arrow("l", e(U["prev"]))}{arrow("r", e(U["next"]))}</div></div>'
                f'<div class="row-s" tabindex="0" role="group" aria-label="{e(SEP[0].join(h) if not isinstance(h, str) else h)}{e(U["swipe"])}">{"".join(card(*c) for c in cards)}</div>'
                f'<div class="dots" aria-hidden="true">{dots}</div></section>')

    boards = "".join(board(*b) for b in C["boards"])
    N = C["night"]
    # 夜晚大圖：App 夜晚主頁錄影（img/v5/night.mp4＋.jpg，1080×640）
    nk = f"night_{lang}" if (V5 / f"night_{lang}.mp4").exists() else "night"
    if (V5 / f"{nk}.mp4").exists():
        night = vid(img(f"../img/v5/{nk}.jpg", N["alt"], 1080, 640), f'poster="../img/v5/{nk}.jpg" data-day="../img/v5/{nk}.mp4"', "1080/640")
    else:
        night = vid(f'<img src="../img/v3/room-night.webp" alt="{e(N["alt"])}" width="1080" height="640" loading="lazy" decoding="async">', 'data-day="../img/v3/room-night.mp4"', "1080/640")

    def fall(cls, inner):
        """天黑：跟 App 換主題一樣，夜色從一點擴散成圓蓋滿畫面；這裡跟著捲動走，往回捲就退回白天。"""
        return (f'<div class="fall {cls}" aria-hidden="true"><div class="stage"><div class="day-l">{inner}</div>'
                f'<div class="night-l">{inner}</div></div></div>')

    andfab = f'data-a="{e(T["ctaPlay"])}"' if android else ""
    hero_cls = " land" if land else ""  # 橫的首屏（兔兔房間）
    opts = "".join(f'<option value="{code}"{" selected" if code == lang else ""}>{short}</option>' for code, _, _, short in langs)
    alts = "".join(f'<link rel="alternate" hreflang="{hl}" href="{site}/{code}/index.html">' for code, _, hl, _ in langs)
    body = f"""<a class="skip" href="#main">{e(U["skip"])}</a>
<main><div class="dayz"><div class="sky"></div>
<div class="wrap">
<header class="top">
<a class="brand" href="index.html"><img src="../img/v3/avatar.webp" alt="" width="40" height="40"><span>{e(T["name"])}</span></a>
<div class="tools"><label class="lang"><span class="sr">{e(T["langLabel"])}</span><select id="lang-select">{opts}</select></label></div>
</header>
<section class="hero{hero_cls}" id="main"><div class="txt"><h1>{spans(C["h1"])}</h1><div class="cta-d">{cta}</div></div>
<div class="photo t">{auto}</div><div class="cta-m">{cta}</div></section>
</div></div>
<div class="wrap">
{boards}
<section class="solo rv" id="couple"><div class="bh"><h2>{spans(P["h"])}</h2></div><article class="card wide"><div class="photo t">{media("couple", P["alt"])}</div></article></section>
</div>
{fall("d", f'<p class="fh">{spans(N["h"])}</p>')}
<div class="nf"><div class="wrap">
<section class="night"><h2 class="sr">{e(SEP[0].join(N["h"]))}</h2><div class="photo t rv">{night}</div></section>
{board(*N["board"])}
</div>
<div class="desk"><div class="wrap"><section class="bye sheet t rv"><p>{spans(C["bye"])}</p>{cta}</section>
<footer><nav aria-label="{e(U["foot"])}"><a href="privacy.html">{e(T["nav"][1])}</a><a href="terms.html">{e(T["nav"][2])}</a><a href="{social[1]}" target="_blank" rel="noopener">{e(social[0])}</a></nav><div>{e(T["studio"])} · © 2026</div></footer>
</div></div></div></main>
<a class="btn p fab" href="{ios_link}" target="_blank" rel="noopener" {andfab}>{e(T["ctaTest"])}</a>"""
    og = "img/v3/og-zh-Hant.jpg" if lang == "zh-Hant" else f"img/home/{lang}-room-day.jpg"
    # 只載這一頁用到的字：字型從幾 MB 變成幾十 KB
    text = "".join(sorted(set(re.sub(r"<(script|style).*?</\1>|<[^>]+>", "", body, flags=re.S)) - {"\n"}))
    fonts = "https://fonts.googleapis.com/css2?family=Huninn&family=LXGW+WenKai+TC:wght@700&display=swap&text=" + urllib.parse.quote(text)
    return f"""<!doctype html>
<html lang="{dict((c, hl) for c, _, hl, _ in langs)[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(T["title"])}</title>
<meta name="description" content="{e(C["description"])}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(T["title"])}">
<meta property="og:description" content="{e(C["description"])}">
<meta property="og:image" content="{site}/{og}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:url" content="{site}/{lang}/index.html">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#EDE3D4">
<link rel="icon" href="../img/avatar.png">
<link rel="apple-touch-icon" href="../img/avatar.png">
{alts}
{hero_pre}
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{e(fonts)}" media="print" onload="this.media='all'"><noscript><link rel="stylesheet" href="{e(fonts)}"></noscript>
{EARLY}
<style>{CSS}</style>
</head>
<body>
{body}
{JS}
</body>
</html>
"""
