# 一次性產生器：把內容排成靜態 index.html。之後維護直接改 index.html，不靠這支。
# 版面：左側欄（公司與作品，新到舊）＋中間一次一頁＋右側蓋板（圖片放大、名詞說明）。
import sys, os, html
from PIL import Image

SP, REPO = sys.argv[1], sys.argv[2]
IMG = os.path.join(REPO, 'img')
esc = html.escape
L = True  # 白底圖（表格、流程圖、設計稿）


def dims(name):
    with Image.open(os.path.join(IMG, name + '.webp')) as im:
        return im.size


def img(name, alt='', lazy=True):
    w, h = dims(name)
    return f'<img src="img/{name}.webp" alt="{esc(alt)}" width="{w}" height="{h}"' + (' loading="lazy"' if lazy else '') + '>'


# ── 名詞說明（開在右側蓋板）──
GLOSS = [
    ('rtp', 'RTP', 'RTP（返還率）', ['Return to Player。玩家投入的分數，長期平均有多少比例會以獎勵回到玩家手上。例如 RTP 96%，代表長期平均每投入 100 分會回 96 分。',
                                 '它同時決定營收和玩家的手感，是博弈類遊戲最核心的數字，也是驗算算法時主要在核對的對象。']),
    ('jp', 'JP', 'JP（彩金）', ['Jackpot。從每一次押注提撥一小部分累積起來的大獎，達成條件時一次發出。', '規劃時要定提撥比例、起始金額與觸發條件，並確認它對整體 RTP 的影響。']),
    ('gli', 'GLI', 'GLI', ['Gaming Laboratories International，國際博弈設備檢測實驗室。', '實體機台要賣到許多國家或地區之前，必須先通過它的檢測，確認遊戲邏輯、機率與帳務符合標準（例如 GLI-11）。']),
    ('pagcor', 'PAGCOR', 'PAGCOR', ['Philippine Amusement and Gaming Corporation，菲律賓娛樂博彩公司，是菲律賓的博弈主管機關。', '遊戲要在當地合法營運，必須符合它的規範。']),
    ('aio', 'All in One', 'All in One', ['把原本各自獨立上架的多款 App 整合成一個 App：共用大廳、帳號與活動，玩家在同一個地方切換不同遊戲。']),
    ('sim', '整機模擬器', '整機模擬器', ['在電腦瀏覽器裡重現整台機台：實體機構、螢幕裡的遊戲、後台與帳務都能操作。', '規格寫得對不對，直接玩一遍就看得出來；也能自動大量模擬，驗算機率與帳目。']),
    ('lane', '泳道流程圖', '泳道流程圖', ['把流程依「誰負責」分成幾條並排的橫列（像游泳池的泳道），一眼看出每一步由哪個角色或哪個系統處理、在哪裡交接。']),
    ('sdk', 'SDK', 'SDK', ['Software Development Kit。這裡指集團內所有遊戲共用的一套功能（登入、儲值、問題回報），每款遊戲接上去就能用，不必各自重做。']),
]


class Terms:
    """同一頁裡，每個名詞只在第一次出現時做成可點的。"""

    def __init__(self):
        self.seen = set()

    def __call__(self, text):
        s = esc(text)
        for key, token, _, _ in GLOSS:
            if key not in self.seen and token in s:
                s = s.replace(token, f'<button type="button" class="term" data-term="{key}">{token}</button>', 1)
                self.seen.add(key)
        return s


def fig(name, cap, lite=False, main=False):
    cls = 'zoom lite' if lite else 'zoom'
    return (f'<figure class="shot{" main" if main else ""}"><button type="button" class="{cls}" data-src="img/{name}.webp" data-cap="{esc(cap)}">'
            f'{img(name, cap, lazy=not main)}</button><figcaption>{esc(cap)}</figcaption></figure>')


def card(href, thumb, name, line, meta):
    m = ''.join(f'<span>{esc(x)}</span>' for x in meta)
    return (f'<a class="card" href="#{href}"><span class="thumb">{img(thumb)}</span><span class="c-txt"><span class="c-meta">{m}</span>'
            f'<span class="c-name">{esc(name)}</span><span class="c-line">{esc(line)}</span></span></a>')


def cab(href, image, alt, claim, spec):
    s = ''.join(f'<dt>{k}</dt><dd>{esc(v)}</dd>' for k, v in spec)
    return (f'<a class="cab" href="#{href}"><span class="cab-screen">{img(image, alt, lazy=False)}</span><span class="cab-plate"><b>{esc(claim)}</b>'
            f'<dl class="spec">{s}</dl><span class="cab-more">看問題、做法與成效</span></span></a>')


# ── 作品 ──
# id: (名稱, 卡片圖, 一句話, 年份, STAR, 圖片清單；第一張是主畫面)
W = {}
W['pusher'] = ('捕魚 × 實體推幣複合機台', 'pusher-cover', '實體推幣機結合螢幕捕魚玩法的複合街機。規格書、整機模擬器、算法驗算工具一起交付', '', [
    ('問題', '新玩法同時牽涉實體機構（推盤、球盤、摩天輪）和螢幕裡的捕魚遊戲，算法複雜，RTP 和帳目都需要實際跑過才能確認。'),
    ('做法', '用 Claude Code、Codex 把規格直接做成整機模擬器：3D 機台、開機自檢、後台查帳，還能一鍵快速跑十萬發驗算 RTP。規格書改成網頁版，附泳道流程圖、硬體角色圖和參數表。'),
    ('成效', '規格書、整機模擬器、算法驗算工具一起交付。主管和程式開工前就能實際操作，提早發現問題。'),
    ('角色', '算法設計、規格撰寫、AI 協作實作與驗收。')],
    [('pusher-01', '整機模擬器：3D 機台正面，螢幕裡正在打怪'), ('pusher-02', '換個角度看：推盤、摩天輪、左右門板都是立體的'), ('pusher-03', '遊戲畫面：特殊武器發動'),
     ('pusher-04', '打倒 BOSS：大獎斗倒出、報獎'), ('pusher-05', '開機自檢：推盤、球盤、摩天輪逐項回報'), ('pusher-06', '機台後台：查帳頁'),
     ('pusher-07', '算法驗算：快速跑十萬發，看各玩法觸發次數與 RTP 占比'), ('pusher-08', 'BOSS 大獎計算機：三種押注的模擬結果與分布圖'), ('pusher-09', '網頁版規格書：摘要與章節目錄'),
     ('pusher-10', '規格書：機台總流程泳道圖'), ('pusher-11', '規格書：硬體定義與系統角色圖'), ('pusher-12', '規格書：參數表')])
W['platform'] = ('街機遠端遊玩平台', 'platform-01', '玩家用手機遠端玩店裡的實體機台。四種角色同畫面連動的規格模擬器', '', [
    ('問題', '平台牽涉玩家、店面機台、店員、多層級營運帳號和公司後台，角色多、流程長，各方需要對同一套流程有一致的理解。'),
    ('做法', '用 AI 協作做出可以同時操作多種角色的模擬器：玩家手機、店面機台、店員手機、公司後台在同一個畫面連動，含時間快轉、帳務與分潤報表。規格書改成網頁版，用 GitHub 管理版本。'),
    ('成效', '主管和程式直接操作模擬器討論規格，分階段定案，規格書與模擬器同步更新。'),
    ('角色', '系統架構、權限與帳務規劃、AI 協作實作。')],
    [('platform-01', '四種角色同一個畫面：玩家手機、店面機台、店員手機'), ('platform-02', '玩家掃碼註冊後，手機進入遊戲大廳'),
     ('platform-03', '店面機台開分後進入遊戲'), ('platform-04', '彩金觸發：機台上的小遊戲'), ('platform-05', '公司後台：遊戲報表'),
     ('platform-06', '公司後台：代理帳號設定'), ('platform-07', '公司後台：代理權限'), ('platform-08', '公司後台：機台清單'),
     ('platform-09', '網頁版規格書：功能總表（功能編號、期別、狀態）'), ('platform-10', '規格書：帳號架構與權限'),
     ('platform-11', '規格書：註冊與登入泳道流程'), ('platform-12', '規格書：視訊串流概念與帳務流程')])
W['combo'] = ('COMBO 平台', 'combo-cover', '從零規劃面向東南亞的遊戲平台與後台', '2024–2025', [
    ('問題', '面向東南亞市場的新遊戲平台，前台與後台都要從零開始規劃。'),
    ('做法', '規劃平台架構、UI／UX 與互動邏輯，用 Axure 做原型；規劃營運與客服後台；盤點風險，把後台即時監測模組化；確認符合菲律賓 PAGCOR 法規。'),
    ('成效', '照專案時程交出設計稿文件，程式與美術順利接手。'),
    ('角色', '資深遊戲企劃，帶領企劃小組。')],
    [('combo-01', '平台前台架構圖', L), ('combo-02', '後台功能架構圖', L)])
W['acy'] = ('ACY Verse', 'acy-02', '把遊戲機制帶進外匯交易 App', '2023–2024', [
    ('問題', '投資交易 App 的門檻高，需要遊戲化的鼓勵與引導，讓使用者願意持續使用。'),
    ('做法', '為外匯交易 App 設計遊戲循環：快速競猜、獎池競猜、任務與成就、角色卡培育，讓交易行為與遊戲獎勵連動；規劃社群、新手導引與推薦機制，以及多級代理系統。規格與報告提供中英文版本，與海外團隊協作。'),
    ('成效', '專案時程照計畫進行，程式與美術都清楚各自的工項。'),
    ('角色', '產品／專案經理。')],
    [('acy-02', 'App 畫面：商城、新手導引、行情、每日挑戰'), ('acy-01', '角色卡設計'), ('acy-04', '快速競猜流程圖（英文版）', L), ('acy-03', '商城介面設計稿', L)])
W['fishing'] = ('開心捕魚', 'fishing-01', '三個月內，把捕魚遊戲做成手機 App 上線', '2023', [
    ('問題', '要在三個月內，以既有的部分美術圖素為基礎，把捕魚遊戲做成能上線的手機 App。'),
    ('做法', '以 HTML5 捕魚遊戲為基底，完整規劃生命週期、金流、活動編排、看廣告領禮包與商城；開立美術需求並追蹤進度；規劃營運、行銷、客服後台。'),
    ('成效', '三個月內上線。'),
    ('角色', '專案主管兼主企劃。')],
    [('fishing-01', '登入畫面'), ('fishing-02', '選房：依場次分級'), ('fishing-03', '商城'), ('fishing-04', '背包'), ('fishing-05', '介面規劃稿', L), ('fishing-06', '功能進度追蹤表', L)])
W['alice'] = ('魔幻愛麗絲', 'alice-cover', '類弓箭傳說的自研手遊，與香港童話改編 IP 聯名。從專案拆解到上架全程主導', '2022–2023', [
    ('問題', '開發途中程式人力調往其他專案，3D 美術與音效人力也有限，上架時程不變。'),
    ('做法', '砍掉次要規格、集中做核心玩法；美術與音樂音效改買現成素材並親自挑選；自己規劃關卡編輯器，讓關卡與數值調整不占程式工時。'),
    ('成效', '照原時程上架。關卡編輯器還做得出彈幕關卡。'),
    ('角色', '主企劃兼專案負責人：遊戲風格、功能與數值、關卡與怪物、掉落機率、美術需求，以及營運、行銷、客服後台。')],
    [('alice-cover', '上市版本：標題、戰鬥、商城、每日簽到'), ('alice-07', '關卡編輯器：關卡、怪物、彈幕都在這裡調', L), ('alice-08', '用關卡編輯器做出來的彈幕關卡'), ('alice-05', '每日任務'), ('alice-06', '首儲禮包')])
W['fire'] = ('火焰連擊（閃電老虎機）', 'fire-01', '麻將遊戲裡的獨創 SLOT，上線後玩家反應熱烈', '2020', [
    ('問題', '團隊第一次做 SLOT，規格書要寫得夠細，也要讓第一次接觸的人看得懂。'),
    ('做法', '獨立企劃並撰寫完整規格：遊戲規則與流程圖、依玩家狀態切換的多組 RTP 機率表（含新手保護）、JP 獎池、後端風控設定，以及美術風格、示意圖與動畫演出需求。'),
    ('成效', '上線後玩家反應熱烈，也有效回收遊戲內貨幣。'),
    ('角色', '主企劃兼專案負責人。')],
    [('fire-01', '上線宣傳圖'), ('fire-02', '規格總表：系統、數值曲線、機率、後台各項怎麼定', L), ('fire-03', '遊戲規則：滾輪、圖騰與賠率', L), ('fire-04', '遊戲流程圖', L)])
W['tonight'] = ('今晚打牌、台灣 16 張麻將', 'tonight-01', '把單一港式麻將改成多遊戲大廳，並寫出台灣 16 張麻將的完整規格', '2019–2023', [
    ('問題', '原本只有港式麻將一款遊戲。要進台灣市場，但台灣 16 張麻將的地方規則多，找不到統一版本。'),
    ('做法', '把單一遊戲改成多遊戲大廳（All in One）；把上家打牌下家不能明槓、搬風抓位、花牌算台這類細則，歸納成程式能照著做的完整規格；另外設計麻將機器人 AI。'),
    ('成效', '準時上線並穩定營運。'),
    ('角色', '主企劃與專案管理。')],
    [('tonight-01', '今晚打牌主視覺'), ('tonight-02', '台式 16 張麻將上線宣傳圖'), ('tonight-03', '多遊戲大廳規劃稿'), ('tonight-04', '台灣 16 張麻將規格（節錄）：名詞與流程定義', L), ('tonight-05', '台灣 16 張麻將規格（節錄）：搬風抓位', L)])
W['wasabi'] = ('哇沙米娛樂城', 'wasabi-cover', '日韓系美術加萌寵代打的休閒博奕手遊，照時程上線', '2019', [
    ('問題', '休閒博奕手遊的競品很多，要跟市場做出區隔，並在時程內上線。'),
    ('做法', '主打日韓系美術風格，加入萌寵代打與培育機制。控管時程與人力、撰寫與審核各機制的企劃文件、調整數值、開立美術需求並把關品質，上線後提案營運與行銷活動。'),
    ('成效', '在專案時程內上線，遊戲機制穩定。'),
    ('角色', '專案主管。')],
    [('wasabi-cover', '上線時的商店圖：萌寵代打、技能、免費遊戲、經典機台'), ('wasabi-01', '專案時程表：功能、美術與各款機台的製作排程', L)])
W['dragon'] = ('龍神 SLOT', 'dragon-cover', '主攻歐美市場的中國風實體 SLOT 機台，完成後送 GLI 審核', '2018', [
    ('問題', '實體 SLOT 機台要出口歐美，完成後得送 GLI 審核，遊戲邏輯必須完整、正確。'),
    ('做法', '撰寫規格書與完整流程圖（主遊戲、FEVER GAME、RESPIN、JP 收集），規劃角色與輪帶的表現方式、進出幣與後台操作功能，並確認美術和程式對規格的理解一致。'),
    ('成效', '在專案時程內完成，送交 GLI 審核。'),
    ('角色', 'SLOT 機台開發企劃。')],
    [('dragon-01', '主遊戲報獎畫面'), ('dragon-02', 'FEVER GAME：收集圖騰與 JP'), ('dragon-03', '主遊戲流程圖', L), ('dragon-04', 'FEVER GAME 流程圖', L)])
W['aio'] = ('明星 3 缺 1 All in One', 'aio-01', '把 20 多款麻將、撲克、SLOT App 整合成單一 App，2017 年 2 月上線', '2016–2018', [
    ('問題', '20 多款 App 各自上架，維護不易，活動難以連動，新遊戲也很難推薦給既有玩家。'),
    ('做法', '擔任整合版的主力企劃：規劃大廳與各館入口、整理各款遊戲的邏輯，確保程式與美術正確理解需求。上線後持續提案新功能，包括 VIP 制度、天團（公會）、競技場與鑽石商城。'),
    ('成效', '2017 年 2 月準時上線並穩定營運。之後的新遊戲（女王、海神、血流成河）直接在這個平台上推出。'),
    ('角色', 'All in One 版本主力企劃。')],
    [('aio-01', '整合後的大廳：麻將、撲克、SLOT 都在同一個 App 裡'), ('aio-04', '大廳整合規劃稿：各款遊戲怎麼分館'), ('aio-05', '大廳規劃稿：馬上玩與分館入口'), ('aio-02', 'VIP 商城'), ('aio-03', '寶箱開啟演出'), ('aio-06', '競技場流程圖', L), ('aio-07', '競技場介面規劃')])
W['forge'] = ('鍛造大師', 'forge-01', '街機提案：接委託、磨劍、敲等級、交貨。企劃、美術、音樂到程式都用 AI 協作，做成完整可玩的遊戲', '提案作品', [
    ('問題', '新機台的手感、節奏和獎勵，要實際玩過才知道，所以提案直接做成能玩的版本。'),
    ('做法', '從手感原型開始迭代。角色立繪、材質和音樂音效用 AI 生成；加入客人圖鑑、小故事、神兵榜，並用程式自動代打驗證數值。'),
    ('成效', '從 v0.1 迭代到 v0.30，完成可以從頭玩到尾的提案版本與導覽影片。'),
    ('角色', '玩法與數值設計、角色與台詞、美術方向、AI 協作實作。')],
    [('forge-01', '接單：精靈女王要一把「細細的、像月光一樣」的刺劍'), ('forge-02', '選委託：普通、高級、頂級三種價位'), ('forge-03', '磨劍：照客人指定的造型，用砂輪把鐵坯磨出劍形'),
     ('forge-04', '鐵砧強化：每敲一錘決定成敗，等級越高價值越高'), ('forge-05', '交貨：客人依成品評價，給出星等與成交價'), ('forge-06', '客人圖鑑：每位客人都有自己的委託台詞與反應'),
     ('forge-07', '客人大圖與小故事：九尾狐'), ('forge-08', '材質圖鑑：每種材質有自己的來歷與花紋'), ('forge-09', '神兵榜：記錄打出來的最高等級武器')])
W['shmup'] = ('絕境孤航', 'shmup-tile', '縱向捲軸射擊遊戲：多關卡、每關一隻 BOSS，有彈幕、劇情與副官對話，一個人用 AI 協作完成', '個人原型', [
    ('問題', '想驗證：不寫程式的企劃，能不能靠 AI 把一個射擊遊戲做到有完整關卡、BOSS 和劇情的程度。'),
    ('做法', '先用 AI 概念圖定出 BOSS 的造型與世界觀，再拆成遊戲用的零件圖。彈幕、關卡節奏邊玩邊調；劇情用自己做的劇情編輯器改完直接匯入遊戲。'),
    ('成效', '已迭代 80 多版，每一關都能從頭玩到尾，並持續增加關卡與 BOSS。'),
    ('角色', '關卡與 BOSS 設計、世界觀與台詞、美術方向、AI 協作實作。')],
    [('shmup-01', 'BOSS 概念圖：先用 AI 定出 BOSS 的造型'), ('shmup-02', '做進遊戲後的 BOSS 與稱號'), ('shmup-03', '標題畫面與難度選擇'), ('shmup-04', '道中：編隊敵機與彈幕'), ('shmup-05', '劇情對話：副官立繪')])

# ── 公司（新到舊）──
# (id, 名稱, 期間, 職稱, 一句話, 工作內容［履歷寫法］, 作品)
CO = [
    ('co-now', '現職街機公司', '2025/9－現在', '街機企劃課長', '帶領 7 人以上的企劃課，負責公司全系列街機企劃。', [
        ('機台遊戲規劃', '親子機、捕魚機、推幣機、輪盤機與複合機台的玩法、數值與機率（RTP）規劃，含實體機構與螢幕遊戲的整合設計。'),
        ('AI 導入', '以 AI 工具製作規格驗證模擬器與提案原型；大型專案規格書網頁化；整理公司知識庫與工作流程。'),
        ('遊戲平台規劃', '手機遠端遊玩實體機台的平台，含營運帳號、代理、帳務與分潤報表、後台設計。'),
        ('專案與成員管理', '日／週／月／季目標拆解與進度追蹤；企劃招募流程與考題建置；每月一對一面談；課內考績評核。'),
        ('技術轉換', '2D 遊戲轉 3D 引擎的作法分析與架構拆解重構。'),
        ('多部門協作溝通', '業務、客戶、程式、美術、硬體採購之間的溝通窗口。')], ['pusher', 'platform']),
    ('co-lianhe', '聯和科創', '2024/11－2025/3', '資深遊戲企劃', '帶領企劃小組，從 0 開始規劃新遊戲平台。', [
        ('APP 遊戲企劃', '從 0 開始規劃新遊戲平台的架構、UI／UX、互動與邏輯。'),
        ('網頁工具企劃', '規劃遊戲上線後營運與客服人員所需的後台功能與網頁工具。'),
        ('後台風控企劃', '盤點遊戲中所有可能的風險，規劃後台即時監測與管理，並將其模組化。'),
        ('國際法規審核', '確認遊戲符合菲律賓 PAGCOR 法規，確保上線時合法合規。'),
        ('專案時程控管', '專案時程規劃與進度追蹤。')], ['combo']),
    ('co-zero', 'Zerologix 零輯', '2023/11－2024/11', '產品／專案經理', '負責把遊戲機制帶進投資交易平台。', [
        ('遊戲化規劃', '為投資交易 APP「ACY Verse」設計遊戲原型與遊戲循環，含快速競猜（大逃殺式漲跌預測）、預測未來（獎池競猜）、任務與成就、城市建設與角色收集。'),
        ('獎勵與經濟設計', '規劃 APP 內通貨與獎勵機制，讓交易行為與遊戲獎勵連動。'),
        ('社群系統', '規劃討論區、群組、個人分享板等社群功能。'),
        ('用戶成長', '新手導引、好友推薦、開戶獎勵、推薦抽獎與競賽活動，以及上線前的事前登錄網頁。'),
        ('多級代理系統', '完成 ACY 投資交易平台的 Multi-Level Affiliate（MLA，多級代理）與單級代理功能的完整設計與規劃。'),
        ('跨國協作', '規格與報告提供中英文版本，以 Confluence、Jira、Figma 與海外團隊同步需求。')], ['acy']),
    ('co-future', '未來軟體', '2023/6－2023/10', '專案主管', '負責捕魚 APP 與麻將 AI 兩條產品線。', [
        ('捕魚 APP 規劃', '以 HTML5 捕魚遊戲為基底製作新手機 APP，完整規劃生命週期、金流數據、活動編排，以及看廣告領禮包、商城等系統。'),
        ('美術與改版管理', '開立美術需求並追蹤進度；主導既有娛樂城 APP 由 Q 版換成寫實風格的換皮改版。'),
        ('麻將 AI 設計', '廣東二人麻將與變體玩法「四季長春」的機器人 AI，含權值計算、手牌篩選與棄牌、碰槓聽胡判斷與強弱配置。'),
        ('RTP 控制', '以發牌牌型與殺放機制，讓麻將 AI 配合遊戲的 RTP 目標。'),
        ('測試流程', '以 Jira 排定麻將 AI 的 QA 流程，追加玩家托管 AI 與大量數據模擬測試。'),
        ('競品分析', '分析多款市面遊戲的優缺點，提出專案層面的優化建議。')], ['fishing']),
    ('co-gameone', 'Gameone 智傲', '2019/11－2023/5', '專案管理主管', '專案管理主管／遊戲製作人／主企劃／主營運，同時負責自研遊戲開發與代理遊戲營運。', [
        ('自研手遊【魔幻愛麗絲】', '類弓箭傳說遊戲，從專案拆解到上架全程主導，涵蓋規格、關卡、怪物策略、數值與掉落機率；自製關卡編輯器，分擔程式工作量。'),
        ('SLOT 遊戲【火焰連擊】', '規劃玩法、表現、數值、機率與 JP 獎池；依玩家狀態建立多組 RTP 機率表，並可切換。'),
        ('麻將遊戲【今晚打牌】', '主企劃與專案管理，完成台灣 16 張麻將的完整規則與麻將機器人 AI 設計。'),
        ('資源調度', '程式人力調往其他專案時，縮減次要規格、集中做核心玩法；3D 美術與音效人力有限時，改用現成素材並自行挑選，維持上架時程。'),
        ('集團 SDK 與後台', '規劃集團共用 SDK（登入、儲值、客服回報），以及營運、行銷、客服三方後台的完整架構。'),
        ('MMO 代理營運', '多款 MMO（較知名為【火鳳燎原】【古惑仔M】）的主營運，負責活動規劃與社群經營；上市前預估留存與付費率，上線後追蹤數據並持續優化。'),
        ('上線與行銷流程', '建立新遊戲上線前後的工作流程（封測、事前登錄、粉絲團、新聞稿、KOL 合作、廣告素材、虛寶卡），並替營運與客服人員撰寫說明書、舉辦說明會。'),
        ('新遊戲提案', '提出多款新遊戲企劃草案，含休閒、放置型，以及傳統遊戲結合 NFT 概念的提案。')], ['alice', 'fire', 'tonight']),
    ('co-chili', '紅心辣椒', '2019/1－2019/11', '專案主管', '負責休閒博奕手遊「哇沙米娛樂城」的上線與營運。', [
        ('專案管理', '控管專案時程、調派人力，追蹤各部門進度並每週向主管會報。'),
        ('遊戲規劃', '撰寫與審核各遊戲機制的企劃文件，編輯與調整遊戲數值。'),
        ('後台對接', '比對原廠與自家後台的架構與資料格式，規劃串接方式，並管理 iOS／Android 雙平台後台。'),
        ('美術管理', '主打日韓系美術與萌寵系統，提出美術需求並把關成品品質與進度。'),
        ('營運與行銷', '提案營運與行銷活動並追蹤成效。')], ['wasabi']),
    ('co-up', '向上國際', '2018/7－2018/12', '遊戲企劃', 'SLOT 機台開發企劃，負責外銷歐美、港澳、東南亞的實體拉霸機台。', [
        ('機台遊戲規劃', '撰寫 SLOT 機台「龍神」的研發規格書，並繪製完整遊戲流程圖。'),
        ('表現設計', '構思角色與輪帶的表現模式。'),
        ('彩金規劃', '撰寫機台彩金（Jackpot）規格書。'),
        ('機台功能', '規劃進出幣流程與後台操作功能。'),
        ('國際規範研究', '研讀 GLI-11 博弈設備標準與 SAS 機台通訊協定，作為機台設計依據。')], ['dragon']),
    ('co-igs', '鈊象電子', '2015/12－2018/6', '遊戲企劃', '先在 SDK 組擔任企劃，之後轉到麻將明星 3 缺 1 組，擔任 All in One 版本主企劃。', [
        ('All in One 整合', '把明星 3 缺 1 等 20 餘款麻將、撲克、SLOT App 整合成單一 App 的主力企劃；2017 年 2 月上線並穩定營運，之後成為女王、海神、血流成河等新遊戲的共用平台。'),
        ('AIO 後續功能', 'VIP（星級）制度、天團（公會）的金庫、寶庫與匯款交易、麻將競技模式（含獎勵與收支試算）、鑽石商城。'),
        ('SDK 與監控平台', '替集團所有遊戲串接共用功能（登入、儲值、問題回報），並規劃 Vigor 警示系統與開發者監控平台。'),
        ('滿貫大亨', '兼任平台企劃，主導行動版轉電腦版的規格與時程，並規劃數據分析與監測工具。'),
        ('上線流程', '規格說明會、送品檢、控管上線時程，並替客服撰寫規格說明書。'),
        ('新遊戲提案', '二人麻將、小瑪莉等企劃書，以及多款休閒遊戲提案。')], ['aio']),
    ('co-saint', '聖工坊', '2015/3－2015/9', '遊戲企劃師', '在小型團隊裡負責遊戲劇本、新案提案與自製桌遊。', [
        ('劇本主筆', '撰寫遊戲「時空臨界點」的劇情與劇情文檔。'),
        ('新案提案', '提出十餘份遊戲與 App 提案（物理遊戲、模擬遊戲、教育遊戲、企業內訓平台等），每份都附商業模式。'),
        ('平台研究', '研究 Duolingo 等遊戲化學習案例與實況直播平台，提出延伸玩法與雛型。'),
        ('桌遊製作', '自製教育型桌遊「資產大富翁」。')], []),
    ('co-huaxing', '華興補習班', '2013/9－2014/10', '訓育組組長', '負責補習班日常營運與教學。', [
        ('人事與場地', '排班、人力調度與教室場地控管。'),
        ('學生與家長', '處理學生事務，與家長溝通學習狀況。'),
        ('數學授課', '上台教國中數學，並使用命題系統出題。'),
        ('教育資訊', '整理第一手升學與教育資訊，提供給學生與家長。')], []),
    ('co-mobili', '魔比力行動遊戲工作室', '2012/6－2013/9', '概念企劃師', '參與三款手機遊戲的企劃。', [
        ('射擊遊戲「A.i」', '負責遊戲性構思、故事主線、機體設定與收費機制研究，並企劃 1.5 版改版。獲 CCMG Award 2013 手機遊戲 APP 大賽二獎，並登上 App Store 的 New and Noteworthy 與 What\'s Hot。'),
        ('陀螺儀遊戲「Bubba the Blowfish」', '關卡設計與關卡設定檔、新手教學、成就與商城道具規劃。獲 CCMG Award 2013 手機遊戲 APP 大賽二獎。'),
        ('寶石方塊遊戲', '玩法與關卡企劃。'),
        ('競品研究', '整理射擊遊戲、東方系列等競品心得，作為設計依據。')], []),
]
CO_OF = {w: c for c in CO for w in c[6]}
# 側欄每家公司底下的一行亮點（只放最有代表性的）
HI = {'co-now': '把規格直接做成整機模擬器', 'co-gameone': '自研手遊《魔幻愛麗絲》照時程上架', 'co-future': '捕魚 App 三個月上線',
      'co-igs': '20 多款 App 整合成一款', 'co-mobili': 'CCMG Award 2013 二獎兩座'}
NAVNAME = {'co-mobili': '魔比力工作室'}  # 側欄用的短名稱
# 公司頁的附圖（得獎、推薦）
EXTRA = {'co-mobili': ('得獎與推薦', [('mobili-01', 'CCMG Award 2013 手機遊戲 APP 大賽二獎：Bubba the Blowfish 與 Absolute Instant（A.i）'),
                                    ('mobili-02', 'Absolute Instant（A.i）登上 App Store 的 New and Noteworthy 與 What\'s Hot')])}
LAB = ['shmup', 'forge']
# 作品頁標題下方的「玩成品」連結（公開、正式環境的網址）
PLAY = {'shmup': ('玩絕境孤航', 'https://claude.ai/artifact/Hkj1ygx4MZ4sLcieT2Xm1e', '公開的成品頁，在瀏覽器直接玩，會另開分頁')}

# 側欄順序＝上一頁／下一頁的順序
SEQ = [('home', '作品總覽')]
for c in CO:
    SEQ.append((c[0], c[1]))
    SEQ += [(w, W[w][0]) for w in c[6]]
SEQ += [('ways', '我怎麼用 AI 工作'), ('lab', '提案與個人原型')] + [(w, W[w][0]) for w in LAB]


def pager(id_):
    i = [s[0] for s in SEQ].index(id_)
    out = '<nav class="pager" aria-label="上一頁與下一頁">'
    if i > 0:
        out += f'<a class="prev" href="#{SEQ[i - 1][0]}"><small>上一頁</small>{esc(SEQ[i - 1][1])}</a>'
    if i < len(SEQ) - 1:
        out += f'<a class="next" href="#{SEQ[i + 1][0]}"><small>下一頁</small>{esc(SEQ[i + 1][1])}</a>'
    return out + '</nav>'


def work_view(wid):
    name, _, line, year, rows, figs = W[wid]
    t = Terms()
    if wid in CO_OF:
        c = CO_OF[wid]
        crumb = f'<a href="#{c[0]}">{esc(c[1])}</a>' + (f'<span>{esc(year)}</span>' if year else '')
        co = c[0]
    else:
        crumb, co = f'<a href="#lab">提案與個人原型</a><span>{esc(year)}</span>', 'lab'
    d = dict(rows)
    arr = '<span class="arr" aria-hidden="true"></span>'
    star = ('<div class="flow f3" role="list">'
            f'<div class="step s-in" role="listitem"><b>問題</b><p>{t(d["問題"])}</p></div>{arr}'
            f'<div class="step" role="listitem"><b>做法</b><p>{t(d["做法"])}</p></div>{arr}'
            f'<div class="step s-out" role="listitem"><b>成效</b><p>{t(d["成效"])}</p></div></div>'
            f'<p class="role"><b>我的角色</b>{t(d["角色"])}</p>')
    more = ''
    if len(figs) > 1:
        more = (f'<h2 class="sub">更多畫面<small>共 {len(figs) - 1} 張，點圖放大</small></h2><div class="thumbs">'
                + ''.join(fig(*f) for f in figs[1:]) + '</div>')
    # 畫面少（6 張以內）的作品：列印時主畫面與其他畫面左右並排，整件作品不拆頁
    n = len(figs) - 1
    play = ''
    if wid in PLAY:
        label, url, hint = PLAY[wid]
        play = f'<p class="play"><a href="{url}" target="_blank" rel="noopener">{esc(label)}</a><span>{esc(hint)}</span></p>'
    if 1 <= n <= 6:
        media = f'<div class="wk-media few {"na" if n <= 4 else "nb"}">{fig(*figs[0], main=True)}<div class="wk-more">{more}</div></div>'
        more = ''
    else:
        media = fig(*figs[0], main=True)
    return (f'<section class="view wk" id="{wid}" data-title="{esc(name)}" data-co="{co}"><div class="wk-top"><p class="crumb">{crumb}</p>'
            f'<h1>{esc(name)}</h1><p class="pg-lead">{t(line)}。</p>{play}'
            f'{star}{media}</div>{more}{pager(wid)}</section>')


def co_view(c):
    cid, name, when, role, intro, duties, works = c
    t = Terms()
    cards = ''
    if works:
        cards = '<h2 class="sub no-print">作品</h2><div class="wall no-print">' + ''.join(
            card(w, W[w][1], W[w][0], W[w][2], [W[w][3]] if W[w][3] else []) for w in works) + '</div>'
    if cid in EXTRA:
        cards += (f'<h2 class="sub">{EXTRA[cid][0]}<small>點圖放大</small></h2><div class="thumbs big">' + ''.join(fig(*f) for f in EXTRA[cid][1]) + '</div>')
    duty = '<h2 class="sub">工作內容</h2><dl class="duty">' + ''.join(f'<div><dt>{esc(k)}</dt><dd>{t(v)}</dd></div>' for k, v in duties) + '</dl>'
    i = [x[0] for x in CO].index(cid)
    pb = ' pb' if (c[6] or i == 0 or CO[i - 1][6]) else ''
    return (f'<section class="view co{pb}" id="{cid}" data-title="{esc(name)}"><p class="crumb"><span>{esc(role)}</span><span>{esc(when)}</span></p>'
            f'<h1>{esc(name)}</h1><p class="pg-lead">{t(intro)}</p>{cards}{duty}{pager(cid)}</section>')


# ── 側欄 ──
def nav_grp(gid, link, label, works):
    """側欄的一組：一列連結＋（有作品時）展開鈕與作品清單"""
    if not works:
        return f'<div class="n-grp"><div class="n-row">{link}</div></div>'
    lis = ''.join(f'<li><a class="n-work" href="#{w}">{esc(W[w][0])}</a></li>' for w in works)
    return (f'<div class="n-grp" data-id="{gid}"><div class="n-row">{link}'
            f'<button class="n-tog" type="button" aria-expanded="false" aria-controls="nw-{gid}" aria-label="展開或收合「{esc(label)}」的作品">'
            f'<span class="n-chev" aria-hidden="true"></span></button></div><ul class="n-works" id="nw-{gid}">{lis}</ul></div>')

cos = ''
for c in CO:
    hi = f'<span class="n-hi">{esc(HI[c[0]])}</span>' if c[0] in HI else ''
    label = NAVNAME.get(c[0], c[1])
    cos += nav_grp(c[0], f'<a class="n-co" href="#{c[0]}"><b>{esc(label)}</b><span class="n-when">{c[2]}</span>'
                         f'<span class="n-role">{esc(c[3])}</span>{hi}</a>', label, c[6])
nav = ('<div class="n-block"><a class="n-l1" href="#home">作品總覽</a></div>'
       f'<div class="n-block"><h2 class="n-sec">經歷<small>新到舊</small></h2><div class="n-cos">{cos}</div></div>'
       '<div class="n-block"><a class="n-l1" href="#ways">我怎麼用 AI 工作</a>'
       + nav_grp('lab', '<a class="n-l1" href="#lab">提案與個人原型</a>', '提案與個人原型', LAB) + '</div>')

# ── 首頁 ──
HERO = ''.join([
    cab('aio', 'aio-01', '明星 3 缺 1 整合後的大廳', '20 多款 App，整合成一款',
        [('作品', '明星 3 缺 1 All in One'), ('公司', '鈊象電子，2016–2018'), ('角色', '整合版主力企劃')]),
    cab('alice', 'alice-cover', '魔幻愛麗絲上市版本畫面', '人手吃緊，仍照原時程上架',
        [('作品', '魔幻愛麗絲'), ('公司', 'Gameone 智傲，2022–2023'), ('角色', '主企劃兼專案負責人')]),
    cab('pusher', 'pusher-cover', '捕魚推幣複合機台的整機模擬器', '程式開工前，機台已經能玩',
        [('作品', '捕魚 × 實體推幣複合機台'), ('公司', '現職街機公司'), ('角色', '算法與規格，AI 協作實作')]),
])
WALL_IDS = ['platform', 'fire', 'tonight', 'fishing', 'acy', 'combo', 'wasabi', 'dragon', 'shmup', 'forge']


def wall_meta(w):
    if w in CO_OF:
        return [CO_OF[w][1]] + ([W[w][3]] if W[w][3] else [])
    return [W[w][3]]


WALL = ''.join(card(w, W[w][1], W[w][0], W[w][2], wall_meta(w)) for w in WALL_IDS)


def a(w):
    return f'<a href="#{w}">{esc(W[w][0])}</a>'


CAREER = ''.join(f'<tr><td class="when">{c[2]}</td><td class="co">{esc(c[1])}</td><td class="role">{esc(c[3])}</td><td>{"、".join(a(w) for w in c[6]) or esc(c[4])}</td></tr>' for c in CO)

home = f'''<section class="view on" id="home" data-title="作品總覽">
    <p class="print-only p-head">林煌耆｜遊戲企劃作品與經歷<span>線上版（圖片可以點開放大）：<a href="https://pleaseask.github.io/portfolio/">https://pleaseask.github.io/portfolio/</a></span></p>
    <div class="hero">
      <p class="who">遊戲企劃 × 專案負責人，現任街機企劃課長</p>
      <h1>十年，把規格變成上線的產品。</h1>
      <p class="hero-sub">做過麻將、SLOT、捕魚、街機與手遊。現在用 AI 把規格直接做成能玩的模擬器。</p>
      <nav class="flag" aria-label="代表作">{HERO}</nav>
    </div>
    <h2 class="sub no-print">其他作品<small>點任何一張，看當時的問題、我的做法與成效</small></h2>
    <div class="wall no-print">{WALL}</div>
    <h2 class="sub print-only">經歷</h2>
    <table class="career print-only">
      <thead><tr><th scope="col">期間</th><th scope="col">公司</th><th scope="col">職稱</th><th scope="col">代表作</th></tr></thead>
      <tbody>{CAREER}</tbody>
    </table>
    <p class="note">公司專案的畫面中，部分數字、參數與名稱經過模糊處理，避免被直接照抄；版面、欄位與流程都保留原樣。</p>
  </section>'''

ways = f'''<section class="view" id="ways" data-title="我怎麼用 AI 工作">
    <h1>我怎麼用 AI 工作</h1>
    <p class="pg-lead">AI 時代的企劃，最重要的是將需求說清楚、把規則想透徹的能力。</p>
    <div class="flow f6" role="list">
      <div class="step s-in" role="listitem"><b>需求</b><p>玩法構想，業務與客戶的需求</p></div><span class="arr" aria-hidden="true"></span>
      <div class="step" role="listitem"><b>規格書</b><p>寫成網頁版，用 GitHub 管理版本</p></div><span class="arr" aria-hidden="true"></span>
      <div class="step" role="listitem"><b>模擬器</b><p>用 Claude Code、Codex 把規格做成能操作的模擬器</p></div><span class="arr" aria-hidden="true"></span>
      <div class="step" role="listitem"><b>驗算</b><p>自動大量模擬，核對 RTP 與帳目</p></div><span class="arr" aria-hidden="true"></span>
      <div class="step" role="listitem"><b>實際操作</b><p>主管、程式、美術直接操作，對齊細節</p></div><span class="arr" aria-hidden="true"></span>
      <div class="step s-out" role="listitem"><b>交付</b><p>規格書、模擬器、驗算工具一起交給開發</p></div>
      <p class="loop">驗算或操作時發現問題，就回頭改規格；規格書與模擬器同步更新</p>
    </div>
    <div class="ways">
      <ul><li><h3>把需求說清楚</h3><p>規格書做成網頁版、用 GitHub 管理版本。程式、美術、主管看的是同一份，改了哪裡一查就知道。</p></li><li><h3>把規則想透徹</h3><p>規格寫完就做成模擬器，大量模擬驗算 RTP 和帳目，開工前先把問題找出來。</p></li><li><h3>審核 AI 的產出</h3><p>實作交給 Claude Code、Codex，概念圖、音樂音效交給生成工具；我負責看出哪裡不對、決定下一步要求什麼。</p></li></ul>
    </div>
    <h2 class="sub no-print">用這套方法做出來的</h2>
    <div class="wall no-print">{"".join(card(w, W[w][1], W[w][0], W[w][2], wall_meta(w)) for w in ["pusher", "platform", "shmup", "forge"])}</div>
    {pager("ways")}
  </section>'''

lab = f'''<section class="view" id="lab" data-title="提案與個人原型">
    <h1>提案與個人原型</h1>
    <p class="pg-lead">公司專案之外，用 AI 從頭做到能玩的兩款遊戲。</p>
    <h2 class="sub no-print">作品</h2>
    <div class="wall no-print">{"".join(card(w, W[w][1], W[w][0], W[w][2], [W[w][3]]) for w in LAB)}</div>
    {pager("lab")}
  </section>'''

views = home
for c in CO:
    views += co_view(c) + ''.join(work_view(w) for w in c[6])
views += ways + lab + ''.join(work_view(w) for w in LAB)

gloss = ''.join(f'<div data-term="{k}" data-title="{esc(title)}">' + ''.join(f'<p>{esc(p)}</p>' for p in ps) + '</div>' for k, _, title, ps in GLOSS)

css = open(os.path.join(SP, 'site.css'), encoding='utf-8').read()
js = open(os.path.join(SP, 'site.js'), encoding='utf-8').read()

page = f'''<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive, noimageindex">
<meta name="referrer" content="no-referrer">
<title>林煌耆｜遊戲企劃作品與經歷</title>
<meta name="description" content="林煌耆的遊戲企劃作品與經歷：十年，把規格變成上線的產品。">
<script>document.documentElement.className = 'js';</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700&family=Noto+Serif+TC:wght@700;900&display=swap">
<style>
{css}</style>
</head>
<body>
<div class="shell">
<!-- 左：側欄。三層：區塊入口 > 公司（新到舊）> 作品。作品預設收合，由右邊的 > 鈕開關；要加作品，在那家公司底下加一行連結，並在中間加一個 section.view -->
<header class="side">
  <div class="side-head">
    <a class="brand" href="#home">林煌耆<small>遊戲企劃 × 專案負責人</small></a>
    <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="side-body">目錄</button>
  </div>
  <div class="side-body" id="side-body">
    <nav aria-label="經歷與作品">{nav}</nav>
    <p class="side-foot">聯絡請透過 104 履歷</p>
  </div>
</header>

<!-- 中：一次只顯示一頁（section.view）。每頁不超過兩個畫面高 -->
<main>
  {views}
</main>
</div>

<!-- 右：細節蓋板 -->
<div class="shade" id="shade" hidden></div>
<aside class="pane" id="pane" role="dialog" aria-modal="true" aria-labelledby="pane-t" hidden>
  <div class="pane-bar">
    <h2 id="pane-t"></h2><span class="pane-n" id="pane-n"></span>
    <button type="button" class="pane-btn" id="pane-prev" aria-label="上一張">‹</button>
    <button type="button" class="pane-btn" id="pane-next" aria-label="下一張">›</button>
    <button type="button" class="pane-btn pane-x">關閉</button>
  </div>
  <div class="pane-body" id="pane-body"></div>
</aside>
<div id="gloss" hidden>{gloss}</div>
<script>
{js}</script>
</body>
</html>
'''
open(os.path.join(REPO, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
print('ok', len(page), 'views', page.count('class="view'))
