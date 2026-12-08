"""Japanese menus and buttons (experimental, machine-assisted; corrections welcome on GitHub).

Keys are the app's English text, values the Japanese. Keep every {placeholder} and HTML tag; plural
helpers like {s} can be left out. Game terms follow Bandai's Japanese site: ユニットカード,
戦術カード, その他カード, トークン, 収録弾, タグ, シグネチャータグ, 武装, アビリティ, 効果,
クリティカルヒット効果, シナリオ, ルール, MAP.
"""

STRINGS = {
    # ---- card types, papers, labels shown from data ----
    "Unit cards": "ユニットカード",
    "Tactics cards": "戦術カード",
    "Other cards": "その他カード",
    "Tokens": "トークン",
    "Scenarios": "シナリオ",
    "Maps": "マップ",
    "US Letter": "USレター",
    "A4": "A4",
    "HP": "HP",
    "VP": "VP",
    "TL (timeline)": "TL（タイムライン）",
    "TL": "TL",
    "signature": "シグネチャータグ",
    "traits": "タグ",
    "weapons": "武装",
    "abilities": "アビリティ",
    "effect type": "タイプ",
    "effect name": "効果名",
    "effect text": "効果テキスト",
    "critical": "クリティカルヒット効果",
    "model number": "型式番号",
    "Crisp graphics – UltraMix Balanced": "くっきり – UltraMix Balanced",
    "Official – Real-ESRGAN animevideov3 x2": "公式 – Real-ESRGAN animevideov3 x2",
    "Double-sided printer": "両面印刷（プリンター）",
    "Manual (print fronts, then backs)": "手動（表面を印刷してから裏面）",
    "Full pages": "通常のページ",
    "Booklet (fold in half)": "冊子（半分に折る）",

    "Core Rule": "コアルール",
    "Core Rulebook": "コアルールブック",
    "Organized Play Reference Guide": "オーガナイズドプレイ リファレンスガイド",
    "Organised Play Reference Guide": "オーガナイズドプレイ リファレンスガイド",
    "UltraMix Balanced by Kim2091 – CC BY-NC-SA 4.0 (non-commercial, credit required); ncnn conversion distributed by "
    "Upscayl": "UltraMix Balanced（作者: Kim2091） – CC BY-NC-SA 4.0（非営利・クレジット表記が必要）、ncnn変換版の配布: Upscayl",
    "Real-ESRGAN animevideov3 model by Xintao Wang et al. – BSD-3-Clause":
        "Real-ESRGAN animevideov3 モデル（作者: Xintao Wang ほか） – BSD-3-Clause",
    "Switch the cards and menus to {lang}? The app restarts.": "カードとメニューを{lang}に切り替えますか？ アプリが再起動します。",

    # ---- card tiles and hover ----
    "<i>No details yet – run Update cards.</i>": "<i>詳細はまだありません – 「カードを更新」を実行してください。</i>",
    "Has an AI-enhanced copy – right-click to compare": "AI高画質版があります – 右クリックで比較",
    "↻ Updated": "↻ 更新あり",
    "Copies to print": "印刷する枚数",
    "Compare original / enhanced…": "オリジナルと高画質版を比較…",
    "No AI-enhanced copy yet": "AI高画質版はまだありません",
    "not downloaded\nyet": "未ダウンロード",
    "Downloads when you print it, or click Update cards": "印刷時、または「カードを更新」でダウンロードされます",
    "Signature: ": "シグネチャータグ: ",
    "Traits: ": "タグ: ",
    "Effect type: ": "タイプ: ",
    "Critical: ": "クリティカルヒット効果: ",
    "Updated by Bandai on {date}: {fields}.\nThe card details shown are the new ones.":
        "{date}にバンダイが更新: {fields}。\n表示中のカード詳細は新しい内容です。",

    # ---- filters ----
    "Filters": "絞り込み",
    "↺  Reset filters": "↺  絞り込みをリセット",
    "Clear every filter and the search box": "すべての絞り込みと検索欄をクリア",
    "Effect type": "タイプ",
    "Ability type": "アビリティの種類",
    "Usable by": "使用できるユニット",
    "any of these units": "いずれかのユニット",
    "Who can use it": "使用条件",
    "any of": "いずれか",
    "Set": "収録弾",
    "must have all": "すべて含む",
    "Traits": "タグ",
    "Pick units (e.g. the ones in your deck) to see every tactics card at least one of them can use: cards for any "
    "unit, each unit's signature card, and cards for traits it has. The number is how many tactics that unit can use.":
        "ユニット（デッキのユニットなど）を選ぶと、そのいずれかが使える戦術カードがすべて表示されます: どのユニットでも"
        "使えるカード、各ユニットのシグネチャーカード、持っているタグのカード。数字はそのユニットが使える戦術カードの数です。",
    "Deck rules for tactics cards:\n• {any} – no restriction\n• {sig} – needs the one unit with the same signature tag"
    "\n• {trait} – needs a unit with that trait in your deck (e.g. a Londo Bell unit for Londo Bell cards)":
        "戦術カードのデッキルール:\n• {any} – 制限なし\n• {sig} – 同じシグネチャータグを持つユニットが必要\n"
        "• {trait} – そのタグを持つユニットがデッキに必要（例: ロンド・ベルのカードにはロンド・ベルのユニット）",
    "Show currently selected only": "選択中のカードのみ表示",
    "Showing {shown} of {total}": "{total}枚中{shown}枚を表示",
    "Click to remove": "クリックで削除",
    "Type to search…": "入力して検索…",
    "Show all": "すべて表示",
    "to": "～",

    # ---- card tab ----
    "Search anything: name, code, trait, weapon, ability text…": "名前・番号・タグ・武装・アビリティの文章などで検索…",
    "Select shown": "表示中を選択",
    "Unselect shown": "表示中の選択を解除",
    "Clear all": "すべて解除",
    "✦ Show enhanced": "✦ 高画質版を表示",
    "No card list yet.\nClick “Update cards” to download it.": "カードリストがまだありません。\n「カードを更新」でダウンロードしてください。",
    "No cards match these filters.": "条件に合うカードがありません。",
    "Show the AI-enhanced copies in the grid and hover preview": "一覧とプレビューにAI高画質版を表示",
    "No AI-enhanced images yet (Enhance menu)": "AI高画質版はまだありません（高画質化メニュー）",

    # ---- main window ----
    "Ready": "準備完了",
    "Cancel": "キャンセル",
    "Import list…": "リストを読み込む…",
    "Select the cards from a deck list someone shared  (Ctrl+Shift+V)": "共有されたデッキリストのカードを選択  (Ctrl+Shift+V)",
    "Export list": "リストを書き出す",
    "Copy the selected cards (all tabs) to the clipboard as a deck list to share  (Ctrl+Shift+C)":
        "選択中のカード（全タブ）をデッキリストとしてクリップボードにコピー  (Ctrl+Shift+C)",
    "Start printing…": "印刷を開始…",
    "Choose print settings with a preview, then save the PDF(s)  (Ctrl+P)": "プレビューを見ながら印刷設定を選び、PDFを保存  (Ctrl+P)",
    "<b>Selected</b><br>": "<b>選択中</b><br>",
    "Nothing selected yet": "まだ何も選択されていません",
    "{type}: {copies} ({n} different) → {sheets} sheet{s}": "{type}: {copies}枚（{n}種類）→ {sheets}シート",

    # ---- menus ----
    "&File": "ファイル(&F)",
    "Start &printing…": "印刷を開始(&P)…",
    "Open &output folder": "出力フォルダを開く(&O)",
    "&Quit": "終了(&Q)",
    "&Cards": "カード(&C)",
    "⟳  &Update cards": "⟳  カードを更新(&U)",
    "Full update: card lists, every card's details (finds cards Bandai changed) and any new images":
        "完全更新: カードリスト、全カードの詳細（バンダイが変更したカードを検出）、新しい画像",
    "&Calibration sheet…": "位置合わせシート(&C)…",
    "A 2-page front/back alignment test for the current tab's card size": "現在のタブのカードサイズで表裏の位置を確認する2ページのテスト",
    "&Import deck list…": "デッキリストを読み込む(&I)…",
    "Select the cards from a deck list someone shared": "共有されたデッキリストのカードを選択",
    "&Export deck list": "デッキリストを書き出す(&E)",
    "Copy the selected cards as text (e.g. \"1x ST01-U02\") to share": "選択中のカードをテキスト（例: \"1x ST01-U02\"）でコピーして共有",
    "Check for &new cards now": "新しいカードを今すぐ確認(&N)",
    "Check for new cards and app updates at &startup": "起動時に新しいカードとアプリの更新を確認(&S)",
    "Once a day, look at the card lists on the site for new cards": "1日1回、サイトのカードリストで新しいカードを確認",
    "Open cards &folder": "カードフォルダを開く(&F)",
    "&Help": "ヘルプ(&H)",
    "Check for app &updates": "アプリの更新を確認(&U)",
    "Open &project page": "プロジェクトページを開く(&P)",
    "Copy &debug info": "デバッグ情報をコピー(&D)",
    "Copy versions, settings and recent activity to paste into a bug report": "バグ報告用にバージョン・設定・最近の操作をコピー",
    "Suggest a &translation fix…": "翻訳の修正を提案(&T)…",
    "The menus are machine-assisted translations: tell us what reads wrong on GitHub":
        "メニューは機械翻訳を元にしています: おかしな表現があればGitHubで教えてください",
    "&About": "このアプリについて(&A)",
    "About {app}": "{app}について",
    "Lays out replacement cards for miniatures you own onto printable sheets.<br><br>Unofficial fan tool, not "
    "affiliated with the publisher. Card images are downloaded from the publisher's site to your computer for personal "
    "use; please don't share or sell them.<br><br>License: GPL-3.0-or-later<br>":
        "お持ちのミニチュア用の代替カードを印刷用シートに並べます。<br><br>非公式のファンツールで、発売元とは関係ありません。"
        "カード画像は個人利用のため発売元のサイトからお使いのコンピューターにダウンロードされます。共有や販売はしないでください。"
        "<br><br>ライセンス: GPL-3.0-or-later<br>",
    "Source and downloads: ": "ソースコードとダウンロード: ",
    "<b>Optional AI enhancement uses</b> (downloaded only if you enable it):<br>":
        "<b>オプションのAI高画質化で使用</b>（有効にした場合のみダウンロード）:<br>",

    # ---- banner and status ----
    "Opened the download page for version {version}. Download the zip and unzip it over this folder (your cards and "
    "settings are kept).":
        "バージョン{version}のダウンロードページを開きました。zipをダウンロードしてこのフォルダに上書き展開してください"
        "（カードと設定はそのまま残ります）。",
    "{n} updated card{s} you'd printed before are selected – Start printing to make new copies":
        "以前印刷した更新カード{n}枚を選択しました – 「印刷を開始」で新しく印刷できます",
    "Bandai updated {n} card{s} you've printed ({cards})  –  click to see {them}":
        "印刷済みのカード{n}枚をバンダイが更新しました（{cards}）  –  クリックで表示",
    "Version {new} of {app} is available (you have {old})  –  click to open the download page":
        "{app} バージョン{new}が公開されています（現在{old}）  –  クリックでダウンロードページを開く",
    "{n} new card{s} on the site ({sample})": "サイトに新しいカードが{n}枚（{sample}）",
    "{n} new scenario{s} ({sample})": "新しいシナリオ{n}件（{sample}）",
    "{n} new map{s} ({sample})": "新しいマップ{n}件（{sample}）",
    "{n} card{s} not downloaded yet": "未ダウンロードのカード{n}枚",
    "  –  click to update cards": "  –  クリックでカードを更新",
    "{n} new card{s} on the site": "サイトに新しいカードが{n}枚",
    "You have every card on the site": "サイトのカードはすべて揃っています",
    " · version {v} of the app is available": " · アプリのバージョン{v}が公開されています",
    "Couldn't check for new cards: {error}": "新しいカードを確認できませんでした: {error}",
    "Checking the site for new cards…": "サイトで新しいカードを確認中…",

    # ---- deck lists ----
    "Nothing selected to export": "書き出すカードが選択されていません",
    "Deck list copied ({n} card{s})": "デッキリストをコピーしました（{n}枚）",
    "Deck list copied": "デッキリストをコピーしました",
    "\n… and {n} more": "\n…ほか{n}行",
    "<b>Copied {n} card{s} to the clipboard.</b><br><br>Paste it anywhere – Discord, a message, a note – to share it. "
    "Others can load it with <b>Import list…</b>.":
        "<b>{n}枚をクリップボードにコピーしました。</b><br><br>Discord・メッセージ・メモなどに貼り付けて共有できます。"
        "受け取った人は<b>リストを読み込む…</b>で読み込めます。",
    "This list includes {types}, which you've turned off. Those cards are selected but their tab is hidden: turn them "
    "on in Cards → Update cards to see and print them.":
        "このリストにはオフにしている{types}が含まれています。カードは選択されていますがタブが非表示です。"
        "表示・印刷するには「カード → カードを更新」でオンにしてください。",
    " and ": "と",
    "Selected {n} card{s} from the deck list": "デッキリストから{n}枚を選択しました",
    "Import deck list": "デッキリストを読み込む",
    "Paste a deck list – one card per line, like <code>1x ST01-U02</code>. Card names, extra text and missing "
    "quantities are fine.":
        "デッキリストを貼り付けてください – 1行に1枚、<code>1x ST01-U02</code> のように。カード名や余分な文字、"
        "枚数の省略があっても大丈夫です。",
    "Select these cards": "これらのカードを選択",
    "Replaces the cards selected now on every tab": "全タブの現在の選択を置き換えます",
    "<br>Only the first part of a very long text was read.": "<br>長すぎるため、最初の部分だけを読み込みました。",
    "No card codes found yet.": "カード番号がまだ見つかりません。",
    "<b>{total} card{s}</b> ({n} different) will be selected.": "<b>{total}枚</b>（{n}種類）を選択します。",
    "No known cards found.": "既知のカードが見つかりません。",
    "Not in your card list: {codes}": "カードリストにありません: {codes}",
    "– try Cards → Update cards first.": "– 先に「カード → カードを更新」を試してください。",

    # ---- debug info / errors ----
    "Debug info copied to the clipboard": "デバッグ情報をクリップボードにコピーしました",
    "Debug info copied": "デバッグ情報をコピーしました",
    "<b>Copied to the clipboard.</b><br><br>To report a problem, open a new issue on GitHub, describe what happened "
    "and paste this into the <i>Debug info</i> box. It contains versions, settings and recent activity – your user "
    "name is replaced by &lt;user&gt; and nothing is sent anywhere by the app.":
        "<b>クリップボードにコピーしました。</b><br><br>問題を報告するには、GitHubで新しいissueを作成し、何が起きたかを"
        "書いて<i>Debug info</i>欄に貼り付けてください。バージョン・設定・最近の操作が含まれます – ユーザー名は"
        "&lt;user&gt;に置き換えられ、アプリから何かが送信されることはありません。",
    "Report a problem on GitHub": "GitHubで問題を報告",
    "\n\nIf this keeps happening, Help → Copy debug info and report it on GitHub.":
        "\n\n繰り返し起きる場合は「ヘルプ → デバッグ情報をコピー」でGitHubに報告してください。",

    # ---- download window ----
    "What do you want to download?": "ダウンロードする内容を選択",
    "Welcome! ": "ようこそ！ ",
    "Pick the card language, your paper size and what to download from Bandai's site. Anything you leave out gets no "
    "tab; you can change this every time you update.":
        "カードの言語、用紙サイズ、バンダイのサイトからダウンロードする内容を選んでください。選ばなかったものはタブが"
        "表示されません。更新のたびに変更できます。",
    "Card language": "カードの言語",
    "Paper": "用紙",
    "Download": "ダウンロード",
    "Card lists and details are always kept up to date (they're tiny and the filters need them); this decides which "
    "images, PDFs and tabs you get. Unticking hides a tab but keeps what's already downloaded.":
        "カードリストと詳細は常に最新に保たれます（小さく、絞り込みに必要なため）。ここでは画像・PDF・タブを選びます。"
        "チェックを外すとタブは非表示になりますが、ダウンロード済みのファイルは残ります。",
    "Bandai's {site} site only has {paper} files.": "バンダイの{site}サイトには{paper}のファイルしかありません。",
    "The Tactics \"Usable by\" and \"Who can use it\" filters are off for this language for now. Each language is "
    "downloaded and kept separately.":
        "この言語では戦術カードの「使用できるユニット」「使用条件」の絞り込みは現在使えません。言語ごとに別々に"
        "ダウンロード・保存されます。",
    "The app's menus and buttons switch to {lang} too, after a restart (experimental translation).":
        "アプリのメニューとボタンも再起動後に{lang}になります（試験的な翻訳）。",
    "{n} cards": "{n}枚",
    "{n} PDFs, a few MB each": "PDF {n}件、各数MB",
    "a few MB each": "各数MB",
    "about {mb} MB": "約{mb}MB",
    "card images: about 5 MB for all cards": "カード画像: 全カードで約5MB",
    "Restart now to show the menus and buttons in {lang}?": "今すぐ再起動して、メニューとボタンを{lang}で表示しますか？",
    "The translation is new and may have mistakes – Help → Suggest a translation fix lets you report them.":
        "翻訳は新しく、誤りがあるかもしれません – 「ヘルプ → 翻訳の修正を提案」から報告できます。",

    # ---- update / build ----
    "Updating…": "更新中…",
    "Downloading card lists and every card's details…": "カードリストと全カードの詳細をダウンロード中…",
    "Making map previews…": "マップのプレビューを作成中…",
    "Stopped. ": "中止しました。 ",
    "{downloaded} downloaded, {cached} already had, {unchanged} unchanged":
        "ダウンロード {downloaded}件、取得済み {cached}件、変更なし {unchanged}件",
    ", {n} unavailable ({codes})": "、取得できず {n}件（{codes}）",
    " · Bandai updated {n} card{s}": " · バンダイが{n}枚を更新",
    "Save cards PDF": "カードのPDFを保存",
    " (one file per card type: _": "（カードの種類ごとに1ファイル: _",
    "Laying out {type}…": "{type}を配置中…",
    "none of the selected cards have an image": "選択したカードに画像がありません",
    "Wrote ": "保存しました: ",
    "Building PDF…": "PDFを作成中…",
    "Save calibration sheet": "位置合わせシートを保存",
    "Building calibration sheet…": "位置合わせシートを作成中…",
    "Saved:\n": "保存しました:\n",
    "Saved:": "保存しました:",
    "Skipped (no image): ": "スキップ（画像なし）: ",
    "Print it the same way you'll print cards. Check the 100 mm bar with a ruler, then hold the sheet up to a light: "
    "the outlines and numbers on both sides should line up.":
        "カードと同じ方法で印刷してください。100mmのバーを定規で確認し、シートを光にかざして表裏の枠線と数字が"
        "重なるか確認します。",
    "Print the fronts file, put the stack back in flipped, then print the backs file.\nOr print each on its own sheet "
    "and glue them back to back.":
        "表面のファイルを印刷し、用紙を裏返してセットし直してから裏面のファイルを印刷します。\n"
        "または別々の用紙に印刷して背中合わせに貼り合わせます。",
    "Print at 100% / Actual size (not “fit to page”).": "100%／実際のサイズで印刷してください（「ページに合わせる」はオフ）。",
    "Open folder": "フォルダを開く",
    "Wrote {name}": "{name}を保存しました",
    "Opened {name}": "{name}を開きました",

    # ---- AI enhancement ----
    "&Enhance": "高画質化(&E)",
    "Enable AI enhancement…": "AI高画質化を有効にする…",
    "AI enhancement enabled": "AI高画質化: 有効",
    "Quality preset": "画質プリセット",
    "Card types to enhance": "高画質化するカードの種類",
    "  (already ~300 DPI)": "  （元から約300 DPI）",
    "Enhance all now": "今すぐすべて高画質化",
    "Enhance new cards after Update": "更新後に新しいカードを高画質化",
    "Space-saving mode…": "省容量モード…",
    "Space-saving mode": "省容量モード",
    "Open enhanced folder": "高画質版フォルダを開く",
    "Remove enhanced images…": "高画質版の画像を削除…",
    "Remove AI tools…": "AIツールを削除…",
    "Only affects AI-enhanced images – enable AI enhancement first": "AI高画質版にのみ影響します – 先にAI高画質化を有効にしてください",
    "AI enhancement": "AI高画質化",
    "AI enhancement off – printing uses the original images. Enhanced copies are kept for when you turn it back on.":
        "AI高画質化オフ – 印刷にはオリジナル画像を使います。高画質版は再びオンにするときのために残ります。",
    "a graphics card with Vulkan support is needed": "Vulkan対応のグラフィックカードが必要です",
    "; on Linux also the Vulkan driver packages, e.g. <code>mesa-vulkan-drivers</code>":
        "。Linuxでは Vulkan ドライバーのパッケージ（例: <code>mesa-vulkan-drivers</code>）も必要です",
    "<b>Enable AI enhancement?</b><br><br>This downloads about <b>{size} MB</b> of free, third-party tools and runs "
    "them on <b>your own computer</b> ({gpu_note}). Card images are never uploaded anywhere.<br><br><b>What it "
    "does:</b> makes sharper copies of your cards in a separate <code>cards-enhanced</code> folder. Your original "
    "images are never changed.<br><br><b>Downloads, each checked against a fixed checksum before use:</b><ul>":
        "<b>AI高画質化を有効にしますか？</b><br><br>無料のサードパーティ製ツール約<b>{size}MB</b>をダウンロードし、"
        "<b>お使いのコンピューター上</b>で実行します（{gpu_note}）。カード画像がどこかにアップロードされることはありません。"
        "<br><br><b>内容:</b> カードのよりシャープな複製を別の<code>cards-enhanced</code>フォルダに作ります。"
        "オリジナル画像は変更されません。<br><br><b>ダウンロード（使用前に固定チェックサムで検証）:</b><ul>",
    "<li>Real-ESRGAN ncnn-vulkan (official release by Xintao Wang, BSD-3) – {mb} MB</li>":
        "<li>Real-ESRGAN ncnn-vulkan（Xintao Wang による公式リリース、BSD-3） – {mb}MB</li>",
    "</ul>Credits and licenses are listed in Help → About and saved with the tools.":
        "</ul>クレジットとライセンスは「ヘルプ → このアプリについて」に記載され、ツールと一緒に保存されます。",
    "Downloading AI tools…": "AIツールをダウンロード中…",
    "AI tools are ready.\n\nEnhance your {n} cards now? This takes {time}.":
        "AIツールの準備ができました。\n\n今すぐ{n}枚のカードを高画質化しますか？ {time}かかります。",
    "about {fast} with a gaming graphics card, up to {slow} on built-in graphics (you can cancel any time; finished "
    "cards are kept)":
        "ゲーミング用グラフィックカードで約{fast}、内蔵グラフィックスでは最大{slow}（いつでも中止でき、"
        "完了したカードは残ります）",
    "{n} seconds": "{n}秒",
    "{n} minute{s}": "{n}分",
    "{n} hours": "{n}時間",
    "Preset: {preset}. Use Enhance all now to re-enhance existing cards with it.":
        "プリセット: {preset}。既存のカードに適用するには「今すぐすべて高画質化」を使ってください。",
    "Enhancing cards…": "カードを高画質化中…",
    "Enhancing new and updated cards…": "新しいカードと更新されたカードを高画質化中…",
    "Nothing to enhance": "高画質化するものはありません",
    "{n} enhanced, {skipped} already up to date": "高画質化 {n}枚、最新のもの {skipped}枚",
    ", {n} failed ({codes})": "、失敗 {n}枚（{codes}）",
    "<b>Turn on space-saving mode?</b><br><br>AI-enhanced images will be stored as high-quality JPEG (95%, full "
    "colour) at the 400 DPI print size – about 1 MB each instead of about 5 MB – and PDFs made from them will be about "
    "3× smaller.<br><br>Your {n} existing enhanced image{s} will be converted now, and new ones will be saved this way "
    "too. <b>Your original card images are not affected.</b><br><br>Turning it off later recreates the full-quality "
    "versions by running the AI again.":
        "<b>省容量モードをオンにしますか？</b><br><br>AI高画質版を400 DPIの印刷サイズの高品質JPEG（95%、フルカラー）"
        "で保存します – 1枚約5MBが約1MBになり、作成するPDFも約3分の1になります。<br><br>既存の高画質版{n}枚を今すぐ"
        "変換し、新しいものもこの形式で保存します。<b>オリジナルのカード画像には影響しません。</b><br><br>"
        "後でオフにすると、AIをもう一度実行して最高画質版を作り直します。",
    "Converting enhanced images…": "高画質版を変換中…",
    "Space-saving mode on – {n} images converted": "省容量モードをオンにしました – {n}枚を変換",
    "<b>Turn off space-saving mode?</b><br><br>Compressed images can't be turned back into full quality, so the AI "
    "will recreate your {n} enhanced image{s} from the original cards ({time}). Nothing needs to be downloaded again."
    "<br><br>The compressed copies stay in place until each full-quality one is ready, so printing keeps working, and "
    "if you cancel nothing is lost.":
        "<b>省容量モードをオフにしますか？</b><br><br>圧縮した画像は元の画質に戻せないため、AIがオリジナルのカードから"
        "高画質版{n}枚を作り直します（{time}）。再ダウンロードは不要です。<br><br>最高画質版ができるまで圧縮版は残るので"
        "印刷はそのまま使え、中止しても何も失われません。",
    "Recreating full-quality enhanced images…": "最高画質の高画質版を作り直し中…",
    "Remove enhanced images": "高画質版の画像を削除",
    "Delete all {n} AI-enhanced images? Your original cards are kept, and you can enhance again any time.":
        "AI高画質版の画像{n}枚をすべて削除しますか？ オリジナルのカードは残り、いつでも再び高画質化できます。",
    "Enhanced images removed": "高画質版の画像を削除しました",
    "Remove AI tools": "AIツールを削除",
    "Remove the downloaded AI tools? This also turns AI enhancement off, so printing goes back to the original images."
    "<br><br>Enhanced images you already have are kept and are used again if you re-enable AI later.":
        "ダウンロードしたAIツールを削除しますか？ AI高画質化もオフになり、印刷はオリジナル画像に戻ります。<br><br>"
        "作成済みの高画質版は残り、後でAIを再び有効にすると使われます。",
    "AI tools removed": "AIツールを削除しました",
    "◀ Original": "◀ オリジナル",
    "AI-enhanced ▶": "AI高画質版 ▶",
    "{zoom}×  ·  scroll to zoom, right-drag to pan, double-click to fit":
        "{zoom}×  ·  スクロールで拡大、右ドラッグで移動、ダブルクリックで全体表示",
    "Scroll to zoom in": "スクロールで拡大",
    "Compare – {card}": "比較 – {card}",
    "Original": "オリジナル",
    "Enhanced": "高画質版",
    "Enhanced with {preset}": "高画質化: {preset}",
    " · space-saving JPEG": " · 省容量JPEG",
    " · lossless": " · 可逆圧縮",
    " · drag the image or the slider to compare": " · 画像かスライダーをドラッグして比較",

    # ---- maps ----
    "Making preview…": "プレビューを作成中…",
    "No preview yet": "プレビューはまだありません",
    "Not offered in {paper} size": "{paper}サイズはありません",
    "Not downloaded in {paper} size yet – Open downloads it": "{paper}サイズは未ダウンロード – 「開く」でダウンロードします",
    "{paper} · updated {date}": "{paper} · 更新日 {date}",
    "Open": "開く",
    "Open the map PDF to print (as published by Bandai)": "印刷用のマップPDFを開く（バンダイが公開したまま）",
    "Bandai's printable maps. Each one is a set of tiles you print and put together; it opens exactly as Bandai "
    "published it, in your paper size.":
        "バンダイの印刷用マップです。印刷してつなぎ合わせるタイルのセットで、バンダイが公開したまま、"
        "選んだ用紙サイズで開きます。",
    "No maps yet – use Cards → Update cards (with Maps ticked) to download them.":
        "マップはまだありません – 「カード → カードを更新」（マップにチェック）でダウンロードしてください。",
    "<b>Maps</b>": "<b>マップ</b>",
    "Same setting as Paper in the print dialog. Maps come in both sizes; this picks which.":
        "印刷画面の「用紙」と同じ設定です。マップは両方のサイズがあり、ここでどちらかを選びます。",
    "Print every page at <b>100% / Actual size</b> (turn off \"Fit to page\"). The tiles run to the edge of the page: "
    "use borderless printing if your printer has it, otherwise trim and line them up along the printed edges.":
        "すべてのページを<b>100%／実際のサイズ</b>で印刷してください（「ページに合わせる」はオフ）。タイルは用紙の端まで"
        "あるので、プリンターにフチなし印刷があれば使い、なければ切りそろえて印刷された端に合わせて並べます。",
    "Getting the map…": "マップを取得中…",
    "Maps ({n})": "マップ ({n})",

    # ---- rules ----
    "&Rules": "ルール(&R)",
    "One page per sheet side, as large as fits (100% where the page fits). Print single- or double-sided.":
        "用紙の片面に1ページ、収まる最大サイズで（収まる場合は100%）。片面・両面どちらでも印刷できます。",
    "Two pages per sheet side, folded and stapled into a booklet half the paper size, with smaller text. See How to "
    "assemble… for the steps.":
        "用紙の片面に2ページ。折ってホチキスで留め、用紙の半分のサイズの冊子にします（文字は小さくなります）。"
        "手順は「作り方…」を見てください。",
    "How to make the booklet": "冊子の作り方",
    "How to assemble…": "作り方…",
    "How to assemble": "作り方",
    "Close": "閉じる",
    "The latest version is downloaded from Bandai's site when you save or open it.":
        "保存または開くときに、バンダイのサイトから最新版をダウンロードします。",
    "Same setting as Paper in the print dialog": "印刷画面の「用紙」と同じ設定です",
    "Layout": "レイアウト",
    "Booklet": "冊子",
    "Manual: two files – print the fronts, put the stack back in the tray, print the backs":
        "手動: 2つのファイル – 表面を印刷し、用紙をトレイに戻して裏面を印刷",
    "Printing": "印刷",
    "Reverse back page order": "裏面のページ順を逆にする",
    "Manual printing: tick this if the backs came out in the wrong order": "手動印刷: 裏面の順番が逆になった場合にチェック",
    "Add an assembly guide page": "作り方のページを追加",
    "A first sheet with these steps (its back stays blank so the pages still pair up)":
        "この手順を載せた最初の1枚（裏面は白紙のままなので、ページの組み合わせはずれません）",
    "Open original": "オリジナルを開く",
    "Open Bandai's PDF as published": "バンダイが公開したPDFをそのまま開く",
    "Save PDF…": "PDFを保存…",
    "Last updated {date}": "最終更新 {date}",
    "No documents listed yet – use Refresh list": "資料はまだありません – 「リストを更新」を使ってください",
    "Refresh list": "リストを更新",
    "Read Bandai's Rules page again for new documents (Update cards does this too)":
        "バンダイのルールページを読み直して新しい資料を確認（「カードを更新」でも行います）",
    "Open rules folder": "ルールのフォルダを開く",
    "Rules: {n} document{s} on Bandai's site": "ルール: バンダイのサイトに資料{n}件",
    "Reading Bandai's Rules page…": "バンダイのルールページを読み込み中…",
    "Getting the latest {title}…": "最新の{title}を取得中…",
    "Save {title}": "{title}を保存",
    "Laying out pages…": "ページを配置中…",
    "Open PDF": "PDFを開く",
    "Open fronts PDF": "表面のPDFを開く",
    "Preparing {title}…": "{title}を準備中…",

    # ---- scenarios ----
    "Coming soon": "近日公開",
    "No preview": "プレビューなし",
    "Coming soon – it appears here once Bandai posts it": "近日公開 – バンダイが公開するとここに表示されます",
    "Not downloaded yet – use Cards → Update cards": "未ダウンロード – 「カード → カードを更新」を使ってください",
    "Updated {date}": "更新日 {date}",
    "Open Bandai's PDF as published (two-page spread)": "バンダイが公開したPDFをそのまま開く（見開き）",
    "Bandai's official scenarios. Each prints as two pages (the rulebook spread split down the middle), optionally "
    "with a page of goal cards. Click a scenario to select it.":
        "バンダイ公式のシナリオです。それぞれ2ページ（ルールブックの見開きを中央で分割）で印刷され、ゴールカードの"
        "ページも追加できます。シナリオをクリックして選択します。",
    "No scenarios yet – use Cards → Update cards to download the list.":
        "シナリオはまだありません – 「カード → カードを更新」でリストをダウンロードしてください。",
    "<b>Scenarios</b>": "<b>シナリオ</b>",
    "Add goal cards (2 per scenario)": "ゴールカードを追加（シナリオごとに2枚）",
    "Adds a page with two copies of the scenario goal card – one for each player – at 88 × 63 mm (tactics card size) "
    "with crop marks.\nThe card is cut out of Bandai's own PDF, nothing is redrawn.":
        "シナリオのゴールカード2枚（各プレイヤーに1枚）を88 × 63 mm（戦術カードのサイズ）でトンボ付きのページに追加します。"
        "\nカードはバンダイのPDFから切り出したもので、描き直してはいません。",
    "Pages are scaled to fit the paper with a small margin. Print goal cards at 100% / Actual size.":
        "ページは少し余白を残して用紙に合わせて縮小されます。ゴールカードは100%／実際のサイズで印刷してください。",
    "Save as PDF…": "PDFとして保存…",
    "Save scenarios PDF": "シナリオのPDFを保存",
    "Building scenarios PDF…": "シナリオのPDFを作成中…",
    "{n} scenario{s} selected → {pages} {paper} page{ps}": "シナリオ{n}件を選択 → {paper} {pages}ページ",
    "Select scenarios on the left.": "左側でシナリオを選択してください。",
    "Scenarios ({n})": "シナリオ ({n})",
    "Laying out {n} scenario(s)…": "シナリオ{n}件を配置中…",
    "Pages are already sized for {paper} paper.": "ページは{paper}用紙に合わせてあります。",
    " Print at 100% / Actual size so the goal cards come out 88 × 63 mm.":
        " ゴールカードが88 × 63 mmになるよう、100%／実際のサイズで印刷してください。",

    # ---- print dialog ----
    "Start printing": "印刷を開始",
    "Print settings": "印刷設定",
    "Double-sided – printer does it (duplex)": "両面 – プリンターで自動（両面印刷）",
    "Double-sided – manual (flip the stack or glue)": "両面 – 手動（用紙を裏返す、または貼り合わせ）",
    "Single-sided – fronts only": "片面 – 表面のみ",
    "Long edge (turn side to side)": "長辺とじ（左右にめくる）",
    "Short edge (turn end over end)": "短辺とじ（上下にめくる）",
    "Your printer prints the front, flips the sheet itself and prints the backs. One PDF. Leave the printer's duplex "
    "setting on “flip on long edge” (the usual default).":
        "プリンターが表面を印刷し、自動で裏返して裏面を印刷します。PDFは1つです。プリンターの両面設定は"
        "「長辺とじ」（通常の初期設定）のままにしてください。",
    "Two PDFs. Print the fronts, put the printed stack back in the tray flipped over, then print the backs. Or print "
    "both on separate sheets and glue them back to back.":
        "PDFは2つです。表面を印刷し、印刷した用紙を裏返してトレイに戻してから裏面を印刷します。"
        "または別々の用紙に印刷して背中合わせに貼り合わせます。",
    "Just the card fronts. Use this for sleeves or when you don't want a back.":
        "カードの表面だけです。スリーブを使う場合や裏面が不要な場合に。",
    "The sheet turns over like a book page (side to side). Most printers' default duplex setting. The backs are "
    "mirrored left↔right so they land behind their fronts.":
        "本のページのように（左右に）めくります。多くのプリンターの両面印刷の初期設定です。裏面は表面の真裏に来るよう"
        "左右反転して配置されます。",
    "The sheet turns over like a notepad (top to bottom). Pick this if your printer is set to flip on the short edge, "
    "or that's how you re-feed the stack.":
        "メモ帳のように（上下に）めくります。プリンターが短辺とじに設定されている場合や、そのように用紙を"
        "セットし直す場合に選びます。",
    "The paper in your printer. US Letter is standard in North America, A4 almost everywhere else. The number of cards "
    "per sheet can change slightly between the two. Also used for scenarios.":
        "プリンターの用紙です。北米ではUSレター、それ以外のほとんどの地域ではA4が標準です。1シートあたりのカード枚数が"
        "少し変わることがあります。シナリオにも使われます。",
    "The image printed on the back of every card. The built-in back is original art; you can also pick your own image "
    "(e.g. a scan of your card back).":
        "すべてのカードの裏面に印刷する画像です。内蔵の裏面はオリジナルのデザインで、自分の画像（カード裏面の"
        "スキャンなど）も選べます。",
    "Extends each card's edge colour past the cut line, so a slightly off cut leaves no white sliver. Cards get their "
    "own gap, so fewer may fit per sheet. 0 = cards touch, one cut per line.":
        "カードの端の色を裁断線の外まで延ばし、少しずれて切っても白い線が残らないようにします。カードごとに間隔が"
        "空くので、1シートの枚数が減ることがあります。0 = カード同士が接し、1本の線で切れます。",
    "Plain white space between neighbouring cards, so each card is cut on its own (handy with a paper trimmer or "
    "rounded-corner punch). Every card gets its own cut lines; fewer may fit per sheet. 0 = cards touch and share cut "
    "lines.":
        "隣り合うカードの間に白い余白を入れ、1枚ずつ切れるようにします（ペーパーカッターや角丸パンチに便利）。"
        "カードごとに裁断線ができ、1シートの枚数が減ることがあります。0 = カード同士が接し、裁断線を共有します。",
    "Short lines in the page margin that show exactly where to cut. They sit outside the cards.":
        "切る位置を正確に示す、ページ余白の短い線です。カードの外側に印刷されます。",
    "If the backs print slightly off, shift them here. Print the calibration sheet, hold it up to a light, measure "
    "the gap. +X moves backs right, +Y moves them up (as seen on the back).":
        "裏面が少しずれて印刷される場合はここで調整します。位置合わせシートを印刷して光にかざし、ずれを測ってください。"
        "+Xで裏面が右へ、+Yで上へ移動します（裏面から見て）。",
    "AI-enhanced cards go into the PDF at full quality (400 DPI, no compression). Tick this to store them as "
    "high-quality JPEG instead: about a quarter of the file size and it looks the same on paper. Useful for emailing "
    "the PDF or a print shop's upload limit. Original images aren't affected.":
        "AI高画質版のカードは最高画質（400 DPI、無圧縮）でPDFに入ります。チェックすると高品質JPEGで保存し、"
        "ファイルサイズは約4分の1、印刷した見た目は変わりません。PDFのメール送信や印刷所のアップロード制限に便利です。"
        "オリジナル画像には影響しません。",
    "Manual mode only. If, after re-feeding, the backs come out in the wrong order (sheet 1's backs on the last "
    "sheet), tick this.":
        "手動モードのみ。用紙をセットし直した後、裏面の順番が逆になる場合（1枚目の裏面が最後の用紙に印刷される）は"
        "チェックしてください。",
    "front": "表面",
    "fronts only": "表面のみ",
    "the printer flips the sheet for you": "プリンターが用紙を裏返します",
    "back (same sheet)": "裏面（同じ用紙）",
    "re-feed the printed stack flipped over – or glue two sheets": "印刷した用紙を裏返してセットし直す – または2枚を貼り合わせる",
    "turned over side to side (like a book page)": "左右にめくる（本のページのように）",
    "turned over end over end (like a notepad)": "上下にめくる（メモ帳のように）",
    "what you see on the back": "裏から見たところ",
    "Full quality": "最高画質",
    "Smaller PDF": "PDFを小さくする",
    "Estimated size of the AI-enhanced cards in this PDF (each card is stored once, however many copies you print).":
        "このPDFに含まれるAI高画質版カードの推定サイズ（印刷枚数にかかわらず、各カードは1回だけ保存されます）。",
    "cut line": "裁断線",
    "{mm} mm of edge colour past the cut line": "裁断線の外に端の色 {mm} mm",
    "No bleed: an off cut shows a white sliver": "塗り足しなし: ずれて切ると白い線が出ます",
    "{mm} mm of white space between cards": "カードの間に白い余白 {mm} mm",
    "No spacing: neighbours share one cut": "間隔なし: 隣のカードと裁断線を共有",
    "dashed = normal position · red = shifted X {dx} mm, Y {dy} mm": "破線 = 通常の位置 · 赤 = ずらした位置 X {dx} mm, Y {dy} mm",
    "fronts printed": "印刷した表面",
    "backs printed": "印刷した裏面",
    "Browse…": "参照…",
    "Use your own image for the card backs (e.g. a scan of your card back)": "カード裏面に自分の画像を使う（カード裏面のスキャンなど）",
    "Default": "標準",
    "Go back to the default red hex placeholder": "標準の赤い六角形の仮デザインに戻す",
    "Default – red hex placeholder": "標準 – 赤い六角形の仮デザイン",
    "Original placeholder art built into the app": "アプリ内蔵のオリジナル仮デザイン",
    "Choose back image": "裏面の画像を選択",
    "Images (*.png *.jpg *.jpeg *.webp)": "画像 (*.png *.jpg *.jpeg *.webp)",
    "Crop marks": "トンボ",
    "Mode": "モード",
    "Flip": "とじ方向",
    "Back": "裏面",
    "Bleed": "塗り足し",
    "Card spacing": "カードの間隔",
    "Back offset": "裏面の位置調整",
    "Preview": "プレビュー",
    "Sheet 1 – front": "1枚目 – 表面",
    "Sheet 1 – back": "1枚目 – 裏面",
    "Print at 100% / Actual size – turn off “Fit to page”.": "100%／実際のサイズで印刷 – 「ページに合わせる」はオフ。",
    "Calibration sheet…": "位置合わせシート…",
    "Test front/back alignment with a 2-page sheet before using cardstock": "厚紙を使う前に、2ページのシートで表裏の位置を確認",
    "Save {n} PDFs…": "PDFを{n}個保存…",
    "Duplex printing: keep your printer on “flip on long edge”.": "両面印刷: プリンターは「長辺とじ」のままにしてください。",
    "Fronts only: nothing is printed on the back.": "表面のみ: 裏面には何も印刷されません。",
    "Fronts only – nothing printed on the back": "表面のみ – 裏面には何も印刷されません",
    "{paper} · {n} card{s} · {per} per sheet · {sheets} sheet{ss}": "{paper} · {n}枚 · 1シート{per}枚 · {sheets}シート",
    " · cards rotated to fit": " · 収まるようにカードを回転",
    " · AI-enhanced: {n} of {total}": " · AI高画質版: {total}枚中{n}枚",
}
