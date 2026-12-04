"""English pages for the file tools (universal, so they can draw visitors from any country)."""
from content import seg, DROP, IMAGE, PDF, GIF
from daily import COUNTER, QR, TIMER

SITE_NAME_EN = "MaeilTool"

EN_IMAGE = dict(
    slug="en-image", path="/en/image-compress/", alt=IMAGE["path"], short="Compress images", icon="🖼️",
    blurb="Shrink photos, convert to WebP/JPG",
    title="Compress Images – Reduce JPG, PNG, WebP Size",
    h1="Compress images",
    desc="Make photos and images much smaller with almost no visible quality loss. Convert to WebP, JPG or PNG and resize many images at once. Files never leave your device.",
    lead="Add as many images as you like. <b>Nothing is uploaded</b>: everything runs in your browser.",
    og_big="Compress images", og_small="JPG · PNG · WebP · nothing uploaded",
    scripts=["image.js"],
    ui=(DROP.format(t="📷 Choose images or drop them here", s="Multiple files OK · you can also paste (Ctrl+V)", a='accept="image/*" multiple')
        + '<div style="margin-top:16px">' + seg("fmt", [("webp", "WebP"), ("jpeg", "JPG"), ("png", "PNG")], "Output format")
        + '<div class="field"><label for="q">Quality <b id="qv">80%</b></label><input type="range" id="q" min="30" max="95" value="80"></div>'
        + '<div class="field"><label for="maxw">Max width</label><div class="inp"><select id="maxw"><option value="">Keep original size</option>'
          '<option value="3840">3840px (4K)</option><option value="1920" selected>1920px (web, blogs)</option><option value="1280">1280px</option>'
          '<option value="800">800px (thumbnails)</option></select></div></div></div>'
        + '<div id="res" hidden><div class="result"><div class="k">Result</div><div class="sub" id="sum" style="font-size:16px;font-weight:700;color:var(--text)"></div></div>'
          '<ul class="files" id="list"></ul><div class="btns"><button class="btn" id="all">Save all</button><button class="btn ghost" id="clear">Clear</button></div></div>'),
    content="""
<h2>How to use</h2>
<ol><li>Choose images or drop them into the box. On a phone you can pick several photos from your gallery.</li>
<li>Pick a format, quality and maximum width. Results update right away.</li>
<li>Tap <b>Save</b> for one image or <b>Save all</b> for everything.</li></ol>
<h2>Which format should I pick?</h2>
<ul><li><b>WebP</b> is usually 25–35% smaller than JPG at the same quality. Best for websites, blogs and online stores.</li>
<li><b>JPG</b> opens everywhere. Transparent areas become white. Good for email attachments and forms.</li>
<li><b>PNG</b> is lossless, so it barely shrinks unless you also resize. Use it for logos, screenshots and transparency.</li></ul>
<h2>What quality should I use?</h2>
<p>For photos, <b>75–85%</b> is hard to tell apart from the original and often cuts the file to 20–40% of its size. Phone photos are often 4000px wide; resizing to 1920px alone saves a lot. Keep the original size for printing.</p>
<h2>Are my photos private?</h2>
<p>Yes. Images are processed by your browser and are <b>never sent anywhere</b>, including our server, so ID cards and documents are safe to compress. It even works offline once the page is open. Location data (EXIF) is removed from the output.</p>
""",
    faq=[("Is there a limit on how many images?", "No fixed limit, but processing uses your device's memory. On phones, batches of about 30 images work best."),
         ("Why did a file get bigger?", "Already well-compressed images, or PNG output, can come out larger. If the result is bigger with the same format and size, we keep your original file.")],
)

EN_PDF = dict(
    slug="en-pdf", path="/en/pdf-merge/", alt=PDF["path"], short="Merge PDF", icon="📄", blurb="Combine PDFs in any order",
    title="Merge PDF Files Online – Combine PDFs Free (No Upload)",
    h1="Merge PDF files",
    desc="Combine several PDF files into one, in the order you choose. Free, no sign-up, and your files never leave your device.",
    lead="Put your PDFs in order and merge them into one file. <b>Nothing is uploaded.</b>",
    og_big="Merge PDF files", og_small="Reorder · nothing uploaded",
    scripts=["pdf.js"],
    ui=(DROP.format(t="📄 Choose PDF files or drop them here", s="You can select several at once", a='accept="application/pdf,.pdf" multiple')
        + '<ul class="files" id="list"></ul><div class="btns"><button class="btn" id="go" disabled></button></div>'
        + '<p class="note" id="msg" role="status" style="font-weight:600"></p>'),
    content="""
<h2>How to use</h2>
<ol><li>Choose all the PDFs you want to combine. You can add more later.</li>
<li>Use ↑ ↓ to set the order. The top file becomes the first pages.</li>
<li>Tap <b>Merge</b> to save <b>merged.pdf</b>.</li></ol>
<h2>Is it safe?</h2>
<p>Merging happens <b>inside your browser</b> using the open-source pdf-lib library. Your documents are never sent to a server. The library downloads once when you add the first file, so it may take a moment.</p>
<p class="note">Password-protected PDFs must be unlocked first. Fillable form fields may stop working after merging.</p>
""",
    faq=[("Does merging reduce quality?", "No. Pages are copied as they are, so text and images stay identical to the originals."),
         ("Is there a size limit?", "No fixed limit, but your device's memory is used. On phones we suggest a total under 200MB.")],
)

EN_GIF = dict(
    slug="en-gif", path="/en/video-to-gif/", alt=GIF["path"], short="Video to GIF", icon="🎞️", blurb="Turn a video clip into a GIF",
    title="Video to GIF Converter – MP4, MOV, WebM to GIF Free",
    h1="Convert video to GIF",
    desc="Turn any part of an MP4, MOV or WebM video into a high-quality GIF. Choose start time, length, size and frame rate. Files are deleted right after conversion.",
    lead="Pick a moment from your video and turn it into a <b>GIF</b>. Up to 15 seconds, 50MB.",
    og_big="Video to GIF", og_small="MP4 · MOV · WebM to GIF",
    scripts=["gif.js"],
    ui=(DROP.format(t="🎬 Choose a video or drop it here", s="MP4 · MOV · WebM · up to 50MB", a='accept="video/*"')
        + '<div id="opts" hidden style="margin-top:16px"><video id="vid" controls playsinline muted style="width:100%;border-radius:12px;background:#000;max-height:360px"></video>'
          '<p class="note" style="margin-top:4px"><span id="fname"></span> · <span id="len"></span></p>'
          '<div class="row2"><div class="field"><label for="st">Start (seconds)</label><div class="inp"><input id="st" inputmode="decimal" value="0"></div>'
          '<button type="button" class="chip" id="here" style="margin-top:8px">Start from current frame</button></div>'
          '<div class="field"><label for="du">Length</label><div class="inp"><select id="du"><option value="2">2s</option><option value="3" selected>3s</option><option value="5">5s</option><option value="8">8s</option><option value="10">10s</option><option value="15">15s</option></select></div></div></div>'
          '<div class="row2"><div class="field"><label for="wd">Width</label><div class="inp"><select id="wd"><option value="320">320px (light)</option><option value="480" selected>480px (best)</option><option value="640">640px (sharp)</option></select></div></div>'
          '<div class="field"><label for="fps">Frame rate</label><div class="inp"><select id="fps"><option value="10">10 (light)</option><option value="15" selected>15 (best)</option><option value="20">20 (smooth)</option></select></div></div></div>'
          '<button class="btn block" id="go">Make GIF</button>'
          '<div class="prog" id="prog" hidden><i></i></div></div>'
        + '<p class="note" id="msg" role="status" style="font-weight:600"></p>'
        + '<div id="out" hidden class="result" style="text-align:center"><img id="gif" alt="GIF preview" style="border-radius:10px;max-height:360px">'
          '<div class="sub">GIF size <b id="gsize"></b></div><div class="btns"><button class="btn" id="save">Save GIF</button></div></div>'),
    content="""
<h2>How to use</h2>
<ol><li>Choose a video; a preview appears below.</li>
<li>Pause where you want the GIF to begin and tap <b>Start from current frame</b>.</li>
<li>Choose length, width and frame rate, then tap <b>Make GIF</b>. It usually takes a few seconds.</li></ol>
<h2>Tips for smaller GIFs</h2>
<ul><li><b>Shorter is better</b>: 2–3 seconds is plenty for most GIFs.</li>
<li>Going from 480px to <b>320px</b> wide cuts the size by more than half.</li>
<li>Dropping from 15 to <b>10 fps</b> saves about 30%.</li></ul>
<h2>Quality</h2>
<p>GIFs can only use 256 colours per frame. We build a custom palette for every clip, which reduces banding and blotchy colours.</p>
<h2>Privacy</h2>
<p>Converting video is heavy work, so our server does it instead of your phone. Your video and the GIF are <b>deleted as soon as the conversion finishes</b> and are never stored or reused.</p>
""",
    faq=[("Does the GIF have sound?", "No. The GIF format cannot hold audio. Share the MP4 if you need sound."),
         ("Can I make GIFs longer than 15 seconds?", "Not at the moment. Long GIFs quickly reach tens of megabytes and most apps reject them.")],
)

EN_COUNTER = dict(
    slug="en-counter", path="/en/word-counter/", alt=COUNTER["path"], short="Word counter", icon="✍️",
    blurb="Characters, words, lines as you type",
    title="Word Counter – Characters With & Without Spaces",
    h1="Word & character counter",
    desc="Count characters with and without spaces, words, lines, paragraphs and bytes as you type. Set a character limit and see how many are left. Text never leaves your device.",
    lead="Paste or type your text to see <b>characters, words and bytes</b> instantly. Your text stays on this device.",
    og_big="Word counter", og_small="Characters · words · limit tracker",
    scripts=["counter.js"],
    ui=('<div class="field" style="margin-bottom:8px"><label for="txt" class="sr">Your text</label><div class="inp"><textarea id="txt" placeholder="Type or paste your text here"></textarea></div></div>'
        + '<div class="live" aria-live="polite"><span><b id="l-all">0</b> characters <span class="sub">· <span id="l-ns">0</span> without spaces</span></span><span id="left"></span></div>'
          '<div class="meter" id="meter" hidden><i></i></div>'
        + '<div class="btns"><button class="btn" id="copy">Copy</button><button class="btn ghost" id="trim">Clean spaces</button><button class="btn ghost" id="clear">Clear</button></div>'
        + '<div class="field" style="margin-top:16px"><label for="lim">Character limit</label><div class="inp"><input id="lim" inputmode="numeric" placeholder="e.g. 280"></div>'
          '<div class="chips"><button class="chip" data-lim="160">160 (SMS)</button><button class="chip" data-lim="280">280 (X)</button><button class="chip" data-lim="2200">2,200 (Instagram)</button><button class="chip" data-lim="">None</button></div></div>'
        + '<div class="stats" style="margin-top:16px"><div class="stat main"><small>Characters</small><b id="c-all">0</b></div><div class="stat"><small>No spaces</small><b id="c-ns">0</b></div>'
          '<div class="stat"><small>Words</small><b id="c-w">0</b></div><div class="stat"><small>Bytes (UTF-8)</small><b id="c-b3">0</b></div>'
          '<div class="stat"><small>Lines / paragraphs</small><b id="c-l">0</b></div><div class="stat" hidden><b id="c-b2">0</b></div></div>'),
    content="""
<h2>How characters are counted</h2>
<ul><li><b>Characters</b> includes spaces and line breaks, which is how most forms, social networks and essay limits count.</li>
<li><b>No spaces</b> leaves out spaces, tabs and line breaks.</li>
<li>Emoji and accented letters count as <b>one character each</b>, the way you see them.</li>
<li><b>Words</b> are groups of characters separated by spaces.</li></ul>
<h2>Handy limits</h2>
<ul><li>SMS: 160 characters (70 if it contains emoji or non-Latin letters)</li>
<li>X (Twitter) post: 280 characters</li>
<li>Instagram caption: 2,200 characters</li>
<li>Meta description for search results: about 155–160 characters</li></ul>
<h2>Is my text private?</h2>
<p>Yes. Counting happens in your browser and nothing is sent to a server. Your text is kept only on this device so it survives a refresh; press <b>Clear</b> to remove it.</p>
""",
    faq=[("Does a line break count as a character?", "Yes, each line break counts as one character in the total. It is excluded from the no-spaces count."),
         ("What does Clean spaces do?", "It turns repeated spaces into one, trims spaces at line ends and removes extra blank lines. Handy for text copied from PDFs.")],
)

EN_QR = dict(
    slug="en-qr", path="/en/qr-code-generator/", alt=QR["path"], short="QR code generator", icon="🔳",
    blurb="Links, text and Wi-Fi, never expires",
    title="Free QR Code Generator – Link, Text, Wi-Fi (No Expiry)",
    h1="QR code generator",
    desc="Make a QR code for a link, text or Wi-Fi network and save it as PNG. Static QR codes that never expire, with no sign-up and no tracking.",
    lead="Type a link, text or Wi-Fi details and the <b>QR code appears instantly</b>. It never expires.",
    og_big="QR code generator", og_small="Link · Text · Wi-Fi · never expires",
    scripts=["vendor/qrcode.js", "qr.js"],
    ui=(seg("qkind", [("url", "Link"), ("text", "Text"), ("wifi", "Wi-Fi")])
        + '<div class="field" id="f-text"><label for="qtxt" id="qtxt-lbl">Link (URL)</label><div class="inp"><input id="qtxt" autocomplete="off" autocapitalize="off" spellcheck="false" style="font-size:17px" value=""></div></div>'
        + '<div id="f-wifi" hidden><div class="field"><label for="ssid">Network name (SSID)</label><div class="inp"><input id="ssid" autocomplete="off" autocapitalize="off" style="font-size:17px"></div></div>'
          '<div class="field"><label for="wpw">Password (leave empty if none)</label><div class="inp"><input id="wpw" autocomplete="off" autocapitalize="off" spellcheck="false" style="font-size:17px"></div></div></div>'
        + '<div class="qr-box"><canvas id="qcv" aria-label="QR code"></canvas><span id="qempty">Your QR code will appear here</span></div><p class="note center" id="qmsg"></p>'
        + '<div class="field" style="margin-top:12px"><label for="qsize">Download size</label><div class="inp"><select id="qsize"><option value="300">Small (about 300px)</option><option value="600" selected>Medium (about 600px)</option><option value="1200">Print (about 1200px)</option></select></div></div>'
        + '<div class="btns"><button class="btn" id="qsave">Save PNG</button></div>'),
    content="""
<h2>How to use</h2>
<ol><li>Choose Link, Text or Wi-Fi and fill in the details. The QR code updates as you type.</li>
<li>Scan it with your phone camera to check it.</li>
<li>Press <b>Save PNG</b>. Pick the Print size for posters and flyers.</li></ol>
<h2>Does it expire?</h2>
<p>No. Many QR sites route your code through their own short link and stop it working when a trial ends. These are <b>static QR codes</b>: the content itself is in the pattern, so it works forever, even if this site disappears. The trade-off is that you cannot change the content later.</p>
<h2>Wi-Fi QR codes</h2>
<p>Guests scan the code and join your network without typing the password. Most iPhone and Android cameras support it. Your network name and password stay in your browser and are not sent anywhere.</p>
""",
    faq=[("Can I put a logo in the middle?", "Not yet. Plain codes scan most reliably, especially when printed small."),
         ("How big should I print it?", "At least 2 × 2 cm (about 1 inch) for scanning from a short distance. Use the Print size for sharp results.")],
)

EN_TIMER = dict(
    slug="en-timer", path="/en/online-timer/", alt=TIMER["path"], short="Timer & stopwatch", icon="⏱️",
    blurb="One tap timers, alarm sound, laps",
    title="Online Timer & Stopwatch – 1, 5, 25 Min with Alarm",
    h1="Online timer & stopwatch",
    desc="Start a 1, 3, 5, 10, 25 or 60 minute timer in one tap, or set your own. Alarm sound and vibration when time is up, plus a stopwatch with laps.",
    lead="Start with one tap. You get a <b>sound and vibration</b> when time is up.",
    og_big="Timer & stopwatch", og_small="One tap · alarm · laps",
    scripts=["timer.js"],
    ui=(seg("tmode", [("tm", "Timer"), ("sw", "Stopwatch")])
        + '<div class="big-time" id="disp" aria-live="off">00:00</div>'
        + '<div class="chips" id="presets" style="justify-content:center"><button class="chip" data-min="1">1 min</button><button class="chip" data-min="3">3 min</button><button class="chip" data-min="5">5 min</button>'
          '<button class="chip" data-min="10">10 min</button><button class="chip" data-min="25">25 min</button><button class="chip" data-min="60">60 min</button></div>'
        + '<div class="row2" id="f-set" style="margin-top:16px"><div class="field"><label for="mm">Minutes</label><div class="inp"><input id="mm" inputmode="numeric" value="3"></div></div>'
          '<div class="field"><label for="ss">Seconds</label><div class="inp"><input id="ss" inputmode="numeric" value="0"></div></div></div>'
        + '<div class="btns"><button class="btn" id="start">Start</button><button class="btn ghost" id="lap" hidden>Lap</button><button class="btn ghost" id="reset">Reset</button></div><ul class="list" id="laps"></ul>'),
    content="""
<h2>How to use</h2>
<ul><li><b>Timer</b>: tap 1, 3, 5, 10, 25 or 60 minutes to start right away, or type minutes and seconds and press Start.</li>
<li><b>Stopwatch</b>: press Start, and Lap to record split times.</li>
<li>On a computer, the <b>space bar</b> starts and pauses.</li></ul>
<h2>Will it ring if I switch tabs?</h2>
<p>Yes. The time is measured from the clock, not by counting ticks, so it stays accurate in the background. The remaining time also shows in the tab title. While a timer runs, the screen is kept awake on supported phones.</p>
<h2>The 25 minute focus timer</h2>
<p>The Pomodoro technique alternates 25 minutes of focused work with a 5 minute break. Use the 25 and 5 minute buttons back to back.</p>
""",
    faq=[("I don't hear the alarm.", "Check that your phone is not on silent and the volume is up. Browsers only allow sound after you tap the page, so start the timer with a tap."),
         ("Does it work offline?", "Yes. Once the page is open, the timer keeps working without a connection.")],
)

EN_TOOLS = [EN_COUNTER, EN_QR, EN_TIMER, EN_IMAGE, EN_PDF, EN_GIF]

def en_home():
    tiles = '<div class="grid">' + "".join(
        f'<a class="tile" href="{i["path"]}"><span class="ic">{i["icon"]}</span><b>{i["short"]}</b><span>{i["blurb"]}</span></a>'
        for i in EN_TOOLS) + "</div>"
    body = (tiles + '<h2>Free, private, no install</h2><div class="prose"><p>MaeilTool is a set of everyday tools that work in your browser: a word counter, QR codes, a timer, and file tools. '
            'Text, QR codes, image compression and PDF merging run entirely on your device, so your data stays with you. No sign-up, no watermark.</p></div>')
    return dict(path="/en/", lang="en", h1="Free everyday tools that respect your privacy",
                title="MaeilTool – Free Word Counter, QR Code, Timer & File Tools",
                desc="Free online tools you use every day: word counter, QR code generator, timer and stopwatch, image compressor, PDF merger and video to GIF. No sign-up, no watermark.",
                lead="Count words, make QR codes, time things and fix files. Free, no sign-up.", body=body, section="/en/", wide=True,
                og="en-home", og_big="Free everyday tools", og_small="Word counter · QR code · Timer · Files")
