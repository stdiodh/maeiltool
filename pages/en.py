"""English pages for the file tools (universal, so they can draw visitors from any country)."""
from pages.ui import seg, stepper, DROP
from pages.tools_file import IMAGE, PDF, GIF
from pages.tools_daily import COUNTER, QR, TIMER

SITE_NAME_EN = "MaeilTool"

EN_IMAGE = dict(
    slug="en-image", path="/en/image-compress/", alt=IMAGE["path"], short="Compress images",
    blurb="Shrink photos, convert to WebP/JPG",
    title="Compress Images – Reduce JPG, PNG, WebP Size",
    h1="Compress images",
    desc="Make photos and images much smaller with almost no visible quality loss. Convert to WebP, JPG or PNG and resize many images at once. Files never leave your device.",
    lead="Add as many images as you like. <b>Nothing is uploaded</b>: everything runs in your browser.",
    og_big="Compress images", og_small="JPG · PNG · WebP · nothing uploaded",
    scripts=["imgload.js", "image.js"],
    ui=(DROP.format(t="📷 Choose images or drop them here", s="Multiple files OK · you can also paste (Ctrl+V)", a='accept="image/*" multiple')
        + '<div style="margin-top:16px">' + seg("fmt", [("webp", "WebP"), ("jpeg", "JPG"), ("png", "PNG")], "Output format")
        + '<div id="q-wrap">' + seg("q", [("90", "Sharper"), ("80", "Balanced"), ("60", "Smaller")], "Quality")
        + '<p class="hint" id="q-hint" style="color:var(--muted);font-weight:500;margin-top:-6px">Balanced looks almost the same and makes files much smaller.</p></div>'
        + '<div class="field"><label for="maxw">Max width</label><div class="inp"><select id="maxw"><option value="">Keep original size</option>'
          '<option value="3840">3840px (4K)</option><option value="1920" selected>1920px (web, blogs)</option><option value="1280">1280px</option>'
          '<option value="800">800px (thumbnails)</option></select></div></div>'
          '<div class="field"><label for="cap">Target file size</label><div class="inp"><select id="cap"><option value="">No target</option>'
          '<option value="1048576">Under 1 MB (forms, uploads)</option><option value="512000">Under 500 KB</option><option value="204800">Under 200 KB</option><option value="102400">Under 100 KB</option>'
          '</select></div><div class="hint" style="color:var(--muted);font-weight:500">If a file is bigger, quality is lowered first, then the image is made smaller.</div></div></div>'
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
<h2>Which quality should I pick?</h2>
<p><b>Balanced</b> suits most photos: it is hard to tell apart from the original and often cuts the file to 20–40% of its size. Pick <b>Sharper</b> for photos people will zoom into, and <b>Smaller</b> for messaging or tight upload limits. Phone photos are often 4000px wide; resizing to 1920px alone saves a lot. Keep the original size for printing.</p>
<h2>Are my photos private?</h2>
<p>Yes. Images are processed by your browser and are <b>never sent anywhere</b>, including our server, so ID cards and documents are safe to compress. It even works offline once the page is open. Location data (EXIF) is removed from the output.</p>
""",
    faq=[("How do I get a photo under 1 MB or 200 KB?", "Pick a target file size. Files over it get lower quality first, then smaller dimensions until they fit. Handy for upload forms with a size limit."),
         ("Is there a limit on how many images?", "No fixed limit, but processing uses your device's memory. On phones, batches of about 30 images work best."),
         ("Why did a file get bigger?", "Already well-compressed images, or PNG output, can come out larger. If the result is bigger with the same format and size, we keep your original file.")],
)

EN_PDF = dict(
    slug="en-pdf", path="/en/pdf-merge/", alt=PDF["path"], short="Merge PDF", blurb="Combine PDFs in any order",
    title="Merge PDF Files – Combine PDFs Without Uploading",
    h1="Merge PDF files",
    desc="Combine several PDF files into one, in the order you choose. Free, no sign-up, and your files never leave your device.",
    lead="Put your PDFs in order and merge them into one file. <b>Nothing is uploaded.</b>",
    og_big="Merge PDF files", og_small="Reorder · nothing uploaded",
    scripts=["imgload.js", "pdf.js"],
    ui=(DROP.format(t="📄 Choose PDFs or photos, or drop them here", s="Several at once · photos (JPG, PNG) become A4 pages", a='accept="application/pdf,.pdf,image/*" multiple')
        + '<ul class="files" id="list"></ul><div class="btns"><button class="btn" id="go" disabled></button></div>'
        + '<p class="note" id="msg" role="status" style="font-weight:600"></p>'),
    content="""
<h2>How to use</h2>
<ol><li>Choose all the PDFs or photos you want to combine. You can add more later. A single photo can be turned into a PDF too.</li>
<li>Use ↑ ↓ to set the order. The top file becomes the first pages.</li>
<li>Tap <b>Merge</b> to save <b>merged.pdf</b>.</li></ol>
<h2>Is it safe?</h2>
<p>Merging happens <b>inside your browser</b> using the open-source pdf-lib library. Your documents are never sent to a server. The library downloads once when you add the first file, so it may take a moment.</p>
<p class="note">Password-protected PDFs must be unlocked first. Fillable form fields may stop working after merging.</p>
""",
    faq=[("Does merging reduce quality?", "No. Pages are copied as they are, so text and images stay identical to the originals."),
         ("Can I add JPG photos?", "Yes. Each JPG or PNG photo becomes one A4 page, landscape photos on a landscape page, in the order you set."),
         ("Is there a size limit?", "No fixed limit, but your device's memory is used. On phones we suggest a total under 200MB.")],
)

EN_GIF = dict(
    slug="en-gif", path="/en/video-to-gif/", alt=GIF["path"], short="Video to GIF", blurb="Turn a video clip into a GIF",
    title="Video to GIF Converter – MP4, MOV and WebM to GIF",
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
    slug="en-counter", path="/en/word-counter/", alt=COUNTER["path"], short="Word counter",
    blurb="Characters, words, lines as you type",
    title="Word Counter – Characters With & Without Spaces",
    h1="Word & character counter",
    desc="Count characters with and without spaces, words, lines, paragraphs and bytes as you type. Set a character limit and see how many are left. Text never leaves your device.",
    lead="Paste or type your text to see <b>characters, words and bytes</b> instantly. Your text stays on this device.",
    og_big="Word counter", og_small="Characters · words · limit tracker",
    scripts=["counter.js"],
    ui=('<div class="cbar"><div class="live" aria-live="polite"><span><b id="l-all">0</b> characters <span class="sub">· <span id="l-ns">0</span> without spaces</span></span><span id="left"></span></div>'
          '<div class="cacts"><button type="button" class="mini" id="copy">Copy</button><button type="button" class="mini" id="clear">Clear</button></div>'
          '<div class="meter" id="meter" hidden><i></i></div></div>'
        + '<div class="field" style="margin-bottom:10px"><label for="txt" class="sr">Your text</label><div class="inp"><textarea id="txt" class="doc" placeholder="Type or paste your text here"></textarea></div></div>'
        + '<div class="goal"><label for="lim">Limit</label><div class="chips"><button class="chip" data-lim="160">160 SMS</button><button class="chip" data-lim="280">280 X</button><button class="chip" data-lim="2200">2,200 Instagram</button><button class="chip" data-lim="">None</button></div>'
          '<div class="inp goal-in"><input id="lim" inputmode="numeric" autocomplete="off" placeholder="Custom"></div>'
          '<button type="button" class="mini" id="trim">Clean spaces</button></div>'
        + '<div class="stats" style="margin-top:16px"><div class="stat main"><small>Characters</small><b id="c-all">0</b></div><div class="stat"><small>No spaces</small><b id="c-ns">0</b></div>'
          '<div class="stat"><small>Words</small><b id="c-w">0</b></div><div class="stat"><small>Bytes (UTF-8)</small><b id="c-b3">0</b></div>'
          '<div class="stat"><small>Lines / paragraphs</small><b id="c-l">0</b></div><div class="stat" hidden><b id="c-b2">0</b></div></div><p class="note" id="c-more" hidden></p>'),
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
    slug="en-qr", path="/en/qr-code-generator/", alt=QR["path"], short="QR code generator",
    blurb="Links, text and Wi-Fi, never expires",
    title="QR Code Generator – Link, Text or Wi-Fi, No Expiry",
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
        + '<div class="btns"><button class="btn" id="qsave">Save PNG</button><button class="btn ghost" id="qsvg" type="button">Save SVG (for print)</button></div>'),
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
    slug="en-timer", path="/en/online-timer/", alt=TIMER["path"], short="Timer & stopwatch",
    blurb="One tap timers, alarm sound, laps",
    title="Online Timer & Stopwatch – 1, 5, 25 Min with Alarm",
    h1="Online timer & stopwatch",
    desc="Start a 1, 3, 5, 10, 25 or 60 minute timer in one tap, or set your own. Alarm sound and vibration when time is up, plus a stopwatch with laps.",
    lead="Start with one tap. You get a <b>sound and vibration</b> when time is up.",
    og_big="Timer & stopwatch", og_small="One tap · alarm · laps",
    scripts=["timer.js"],
    ui=(seg("tmode", [("tm", "Timer"), ("pm", "Pomodoro"), ("sw", "Stopwatch")])
        + '<p class="pomo" id="pomo" hidden></p><div class="big-time" id="disp" aria-live="off">00:00</div>'
        + '<div class="chips" id="presets" style="justify-content:center"><button class="chip" data-min="1">1 min</button><button class="chip" data-min="3">3 min</button><button class="chip" data-min="5">5 min</button>'
          '<button class="chip" data-min="10">10 min</button><button class="chip" data-min="25">25 min</button><button class="chip" data-min="60">60 min</button></div>'
        + '<div class="row2" id="f-set" style="margin-top:16px"><div class="field"><label for="mm">Minutes</label><div class="inp"><input id="mm" inputmode="numeric" value="3"></div></div>'
          '<div class="field"><label for="ss">Seconds</label><div class="inp"><input id="ss" inputmode="numeric" value="0"></div></div></div>'
        + '<div class="btns"><button class="btn" id="start">Start</button><button class="btn ghost" id="lap" hidden>Lap</button><button class="btn ghost" id="reset">Reset</button></div><ul class="list" id="laps"></ul>'),
    content="""
<h2>How to use</h2>
<ul><li><b>Timer</b>: tap 1, 3, 5, 10, 25 or 60 minutes to start right away, or type minutes and seconds and press Start.</li>
<li><b>Stopwatch</b>: press Start, and Lap to record split times.</li>
<li><b>Pomodoro</b>: press Start for 25 minutes of focus followed by a 5-minute break, repeating on its own. Every fourth break is 15 minutes.</li>
<li>On a computer, the <b>space bar</b> starts and pauses.</li></ul>
<h2>Will it ring if I switch tabs?</h2>
<p>Yes. The time is measured from the clock, not by counting ticks, so it stays accurate in the background. The remaining time also shows in the tab title. While a timer runs, the screen is kept awake on supported phones.</p>
<h2>The 25 minute focus timer</h2>
<p>The Pomodoro technique alternates 25 minutes of focused work with a 5 minute break. Use the 25 and 5 minute buttons back to back.</p>
""",
    faq=[("I don't hear the alarm.", "Check that your phone is not on silent and the volume is up. Browsers only allow sound after you tap the page, so start the timer with a tap."),
         ("Does it work offline?", "Yes. Once the page is open, the timer keeps working without a connection.")],
)


# ---------- 2026-12: everyday tools that work anywhere ----------
from pages.tools_play import REACTION, TYPING, MEME, meme_gallery, meme_figs
from pages.calc_life import PERCENT, UNIT
from pages.tools_daily import RANDOM

EN_REACTION = dict(
    slug="en-reaction", path="/en/reaction-time-test/", alt=REACTION["path"], short="Reaction time test",
    blurb="Tap when it turns green. How fast are you?",
    title="Reaction Time Test – Tap When It Turns Green (ms)",
    h1="Reaction time test",
    desc="Test your reaction time in milliseconds. Tap the moment the box turns green, get your average of 5 tries, keep your best score and challenge a friend with a link.",
    lead="Tap the moment the box turns green. Your score is the <b>average of 5 tries</b>.",
    og_big="Reaction time test", og_small="Tap on green · average of 5 · challenge a friend",
    scripts=["reaction.js"],
    ui=('<p class="challenge" id="vs" hidden></p>'
        '<button type="button" class="rx" id="pad" data-s="idle"><b id="rx-t">Tap to start</b><span id="rx-s">Tap as fast as you can when it turns green</span></button>'
        '<ol class="dots" id="dots" aria-label="Progress"><li></li><li></li><li></li><li></li><li></li></ol>'
        '<div class="result" id="out" hidden><div class="k" id="k">Average of 5</div><div class="big" id="big"></div>'
        '<div class="sub" id="sub"></div><div class="lines" id="lines"></div></div>'
        '<div class="btns"><button class="btn" id="again" hidden>Play again</button><button class="btn ghost" id="share" hidden>Challenge a friend</button><button type="button" class="btn ghost card-btn" id="card">Save image</button></div>'
        '<p class="note center" id="best"></p>'),
    content="""
<h2>How it works</h2>
<ol><li>Tap the grey box to start. It turns dark navy: wait.</li>
<li>After one to four seconds it turns <b>green</b>. Tap as fast as you can. On a computer the space bar works too.</li>
<li>After five rounds you get your average and your fastest round. Tapping before green does not count, so that round starts again.</li></ol>
<h2>What is a good reaction time?</h2>
<p>Most people react to something they see in about 200 to 300 milliseconds. Screens and touch panels add their own delay, so the same person can score 20 to 50 ms differently on two devices. Use these bands for fun, not as a medical measure:</p>
<ul><li><b>Under 200 ms</b>: lightning, the range of trained gamers and athletes</li>
<li><b>200–250 ms</b>: very fast</li>
<li><b>250–300 ms</b>: fast, where most people land</li>
<li><b>300–350 ms</b>: average</li>
<li><b>Over 350 ms</b>: relaxed, common when you are tired or distracted</li></ul>
<h2>Getting a better score</h2>
<ul><li>Keep your finger just above the screen and look at the middle of the box.</li>
<li>A keyboard is usually a little faster than a phone screen.</li>
<li>Sleep makes a real difference. Reaction time slows noticeably when you are short on sleep.</li></ul>
<h2>Challenge a friend</h2>
<p>Press <b>Challenge a friend</b> to share a link with your average in it. When your friend opens it, your score appears above the box so they know what to beat. The score in the link is signed by the site, so editing the number in the address makes it invalid.</p>
""",
    faq=[("Where is my best score saved?", "Only in this browser on this device. Nothing is sent to a server, and clearing your browser data removes it."),
         ("Why is my score different on my phone?", "Screens refresh at different rates (60 Hz, 120 Hz) and touch panels have different delays. For a fair contest, use the same device.")],
)

EN_TYPING = dict(
    slug="en-typing", path="/en/typing-test/", alt=TYPING["path"], short="Typing test",
    blurb="Words per minute and accuracy",
    title="Typing Test – Check Your WPM and Accuracy",
    h1="Typing speed test",
    desc="Type the sentence on screen and see your words per minute (WPM) and accuracy right away. Short sentences, live mistakes, and your best score saved on your device.",
    lead="Type the sentence and see your <b>WPM and accuracy</b> instantly. Then try to beat your best.",
    og_big="Typing test", og_small="WPM · accuracy · best score",
    scripts=["typing.js"],
    ui=('<p class="challenge" id="vs" hidden></p><div class="ty-modes">' + seg("tlang", [("en", "English"), ("ko", "Korean")]) + seg("tmode", [("short", "Sentence"), ("long", "Passage"), ("daily", "Daily · ranked")]) + '</div>'
        + '<div class="ty-box"><p class="ty-src" id="src" aria-live="polite"></p><p class="ty-next" id="src-next" hidden></p>'
          '<label class="sr" for="ty">Type the sentence</label><input id="ty" class="ty-in" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="next" placeholder="Type here"></div>'
        + '<div class="stats" id="live"><div class="stat main"><small id="s-unit">WPM</small><b id="s-speed">0</b></div><div class="stat"><small>Accuracy</small><b id="s-acc">-</b></div><div class="stat"><small id="s-cnt-l">Sentences</small><b id="s-cnt">0</b></div></div>'
        + '<div class="btns"><button class="btn ghost" id="skip">New sentence</button><button class="btn ghost" id="reset">Start over</button></div>'
        + '<div class="result" id="out" hidden><div class="k" id="k">Last sentence</div><div class="big" id="big"></div><div class="sub" id="sub"></div><div class="lines" id="lines"></div></div>'
        + '<div class="btns"><button class="btn ghost" id="share" hidden>Challenge a friend</button><button type="button" class="btn ghost card-btn" id="card">Save image</button></div>'
        + '<p class="note center" id="best"></p>'),
    content="""
<h2>How it works</h2>
<ol><li>Pick <b>Sentence</b> for one line or <b>Passage</b> for a five-line text, then type what is shown above the box. The timer starts with your first key.</li>
<li>Correct letters turn dark and mistakes turn red, so you can see where you slipped.</li>
<li>In Sentence mode, you get your speed and accuracy when you reach the full stop. In Passage mode, each finished line moves you to the next, and the result comes at the end. Passage bests are kept separately.</li></ol>
<h2>How WPM is calculated</h2>
<p>Words differ in length, so typing tests count <b>every five characters, spaces included, as one word</b>. Only correctly typed characters count toward your speed. The clock runs from your first key to your last, and the first key is not counted, since n keys have n-1 gaps between them. A single sentence takes only a few seconds, so your <b>passage score</b> is the better measure. Rounds where autocomplete inserted several letters at once are not saved as a best. Your best score is kept only when accuracy is 90% or higher, so speed without care does not win.</p>
<h2>What is a good typing speed?</h2>
<ul><li><b>Under 30 WPM</b>: still learning where the keys are</li>
<li><b>30–40 WPM</b>: fine for messages and everyday work</li>
<li><b>40–60 WPM</b>: faster than most office workers</li>
<li><b>Over 70 WPM</b>: very fast</li></ul>
<h2>Practice tips</h2>
<ul><li>Rest your index fingers on F and J. The small bumps let you find them without looking.</li>
<li>Go for accuracy first. Once you stay above 95%, speed follows.</li>
<li>Ten minutes a day beats an hour once a week.</li></ul>
""",
    faq=[("Where do the sentences come from?", "We wrote them ourselves, plus a few well-known pangrams, sentences that use every letter of the alphabet."),
         ("Does it work on a phone?", "Yes, but autocorrect and predictive text change the results a lot. For a fair score, use a computer keyboard."),
         ("Is anything I type saved?", "No. Only your best score is saved, in this browser. Your typing is never sent anywhere.")],
)

EN_MEME = dict(
    slug="en-meme", path="/en/meme-generator/", alt=MEME["path"], short="Meme generator",
    blurb="Add top and bottom text to your photo",
    title="Meme Generator – Add Text to Your Photo, No Watermark",
    h1="Meme generator",
    desc="Make a meme from your own photo: classic top and bottom text or a white caption bar. Free, no watermark, and your photo never leaves your device.",
    lead="Pick a photo and type your text. <b>Your photo is never uploaded.</b>",
    og_big="Meme generator", og_small="Your photo + text · caption memes · no watermark",
    scripts=["meme.js"],
    ui=('<div class="drop" id="drop" role="button" tabindex="0"><b>🖼️ Choose or drop a photo</b><span>Paste (Ctrl+V) works too · or start from a plain background</span></div>'
        '<input type="file" id="pick" accept="image/*" hidden>'
        '<div class="chips" id="bgs" style="justify-content:center"><button class="chip" data-bg="#FFFFFF">White background</button><button class="chip" data-bg="#0F172A">Black background</button></div>'
        + meme_gallery(True) +
        '<button type="button" class="mback" id="mback" hidden>← Choose another photo or example</button>'
        '<div class="meme-box" id="mbox" hidden><canvas id="mcv" aria-label="Meme preview"></canvas></div>'
        + seg("mstyle", [("classic", "Outlined text"), ("caption", "Caption bar")], "Style")
        + '<div class="field"><label for="top" id="top-lbl">Top text</label><div class="inp"><input id="top" autocomplete="off" maxlength="80" placeholder="e.g. Me on Monday morning"></div></div>'
          '<div class="field" id="f-bot"><label for="bot">Bottom text</label><div class="inp"><input id="bot" autocomplete="off" maxlength="80" placeholder="e.g. Me on Friday night"></div></div>'
        + seg("msize", [("s", "Small"), ("m", "Medium"), ("l", "Large")], "Text size")
        + '<div class="btns"><button class="btn" id="msave" disabled>Save PNG</button><button class="btn ghost" id="mshare" disabled>Share</button><button class="btn ghost" id="mnext" hidden>Next example</button><button class="btn ghost" id="mnew" hidden>Another photo</button></div>'
        '<p class="note center" id="mmsg"></p>'),
    content="""
<h2>What you can make</h2>
""" + meme_figs(True) + """
<p>We drew these example pictures ourselves, so feel free to save and use them. Tap one under <b>Or start from an example</b> above to load the picture and text into the editor, then rewrite the text for your own situation.</p>
<h2>How to make a meme</h2>
<ol><li>Choose or drop a photo. You can also start from a plain white or black background for a text-only meme, or from one of the example pictures.</li>
<li>Pick a style. <b>Outlined text</b> is the classic white text with a black outline. <b>Caption bar</b> adds a white bar above the photo with black text, the format you see all over social media.</li>
<li>Type your text and the preview updates as you go. Long lines wrap and shrink to fit.</li>
<li>Press <b>Save PNG</b>, or on a phone use <b>Share</b> to send it straight to a chat.</li></ol>
<h2>Your photo stays on your device</h2>
<p>Nothing is uploaded. The meme is drawn in your browser and the file is created on your device when you save it. We never see your photo or your text.</p>
<h2>Tips for a better meme</h2>
<ul><li>Short text lands better. Set up the situation on top and deliver the twist at the bottom.</li>
<li>Close-up faces with a clear expression work best.</li>
<li>The caption bar does not cover the photo, so it handles longer text well.</li></ul>
<h2>Be kind and stay safe</h2>
<ul><li>Think twice before using photos of other people. Sharing someone's face without permission can hurt them and may break the law where you live.</li>
<li>Screenshots from films, TV or other people's art may be protected by copyright. Your own photos are the safest choice.</li></ul>
""",
    faq=[("Is there a watermark?", "No. Your meme is saved without any watermark."),
         ("Can I make an animated GIF meme?", "Not here. This tool makes still images. To turn a video clip into a GIF, use the video to GIF tool."),
         ("Saving does not work on my iPhone", "Press Share, then choose Save Image to put it in your Photos.")],
)

def _pct_ui():
    rows = [("of", "What is B% of A?", "A (total)", "B (%)", "50", "15"),
            ("ratio", "A is what % of B?", "A (part)", "B (total)", "30", "120"),
            ("change", "Percent change from A to B", "A (before)", "B (after)", "80", "92"),
            ("up", "Increase or decrease A by B%", "A (original)", "B (%)", "39", "20")]
    return "".join(
        f'<div data-calc="{k}" style="padding:4px 0 18px;border-bottom:1px solid var(--line);margin-bottom:16px">'
        f'<div class="lbl" style="font-weight:700;margin-bottom:8px">{t}</div>'
        f'<div class="row2"><div class="field" style="margin:0"><label for="{k}a">{a}</label><div class="inp"><input id="{k}a" inputmode="decimal" value="{va}"></div></div>'
        f'<div class="field" style="margin:0"><label for="{k}b">{b}</label><div class="inp"><input id="{k}b" inputmode="decimal" value="{vb}"></div></div></div>'
        f'<div style="margin-top:10px;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap"><b class="res" style="font-size:26px;font-variant-numeric:tabular-nums">-</b><span class="res-note" style="color:var(--sub);font-size:14px"></span></div></div>'
        for k, t, a, b, va, vb in rows)

EN_PERCENT = dict(
    slug="en-percent", path="/en/percentage-calculator/", alt=PERCENT["path"], short="Percentage calculator",
    blurb="% of a number, percent change, discounts",
    title="Percentage Calculator – Percent of, Percent Change, Discounts",
    h1="Percentage calculator",
    desc="Four everyday percentage calculations on one screen: B% of A, what percent A is of B, percent increase or decrease, and a price after a discount or markup.",
    lead="The four percentage questions people ask most, <b>answered as you type</b>.",
    og_big="Percentage calculator", og_small="% of · percent change · discounts",
    scripts=["percent.js"],
    ui=_pct_ui(),
    content="""
<h2>The four calculations</h2>
<ul><li><b>B% of A</b>: A × B ÷ 100. 15% of 50 is 7.5, handy for tips and tax.</li>
<li><b>A is what % of B</b>: A ÷ B × 100. 30 out of 120 is 25%, handy for scores and budgets.</li>
<li><b>Percent change</b>: (B − A) ÷ A × 100. Going from 80 to 92 is a 15% increase.</li>
<li><b>Increase or decrease by B%</b>: A × (1 ± B ÷ 100). A 39 item at 20% off costs 31.2.</li></ul>
<h2>Common mistakes</h2>
<ul><li><b>A 50% drop needs a 100% rise to recover.</b> 100 down 50% is 50, and 50 up 50% is only 75.</li>
<li><b>Percent and percentage points are different.</b> A rate going from 3% to 4% rose by 1 percentage point, which is a 33% increase.</li>
<li><b>Stacked discounts do not add up.</b> 20% off and then another 10% off is 28% off in total, not 30%.</li></ul>
""",
    faq=[("How do I work out a tip?", "Use the first row. Put the bill in A and the tip rate in B, for example 15 or 20."),
         ("Can I use negative numbers?", "Yes for percent change. For a decrease in the last row, the result also shows the price after the same percent off.")],
)

EN_UNIT = dict(
    slug="en-unit", path="/en/unit-converter/", alt=UNIT["path"], short="Unit converter",
    blurb="Length, weight, temperature and more",
    title="Unit Converter – Length, Weight, Temperature, Speed, Data",
    h1="Unit converter",
    desc="Convert length, weight, area, volume, temperature, speed and data size. Type one value and see it in every unit at once: cm to inches, kg to pounds, °C to °F and more.",
    lead="Type one value and see it in <b>every unit at once</b>.",
    og_big="Unit converter", og_small="cm ↔ in · kg ↔ lb · °C ↔ °F",
    scripts=["unit.js"],
    ui=('<div id="unit-app"><div class="field" id="cat-field"><div class="seg grid4" id="cat" role="group">'
        + "".join(f'<button type="button" data-v="{v}">{t}</button>' for v, t in
                  [("len", "Length"), ("wt", "Weight"), ("area", "Area"), ("vol", "Volume"), ("temp", "Temp"), ("speed", "Speed"), ("data", "Data")])
        + '</div></div><div class="row2"><div class="field"><label for="val">Value</label><div class="inp"><input id="val" inputmode="decimal" value="1"></div></div>'
          '<div class="field"><label for="from">From</label><div class="inp"><select id="from"></select></div></div></div><ul class="list" id="conv"></ul></div>'),
    content="""
<h2>Handy conversions</h2>
<ul><li>1 inch = 2.54 cm, 1 foot = 30.48 cm, 1 mile ≈ 1.609 km</li>
<li>1 kg ≈ 2.205 lb, 1 ounce ≈ 28.35 g</li>
<li>°F = °C × 9/5 + 32, so 20 °C is 68 °F and 37 °C is 98.6 °F</li>
<li>1 US gallon ≈ 3.785 liters</li>
<li>1 knot = 1.852 km/h</li></ul>
<h2>Why does my 1 TB drive show less space?</h2>
<p>Drive makers count 1 TB as 1,000,000,000,000 bytes, while most computers count in powers of 1,024. This converter uses 1,024, the way your computer shows it, so a 1 TB drive shows about 931 GB.</p>
""",
    faq=[("How many decimal places are shown?", "Up to six, with very small values shown to four significant figures and tiny values in scientific notation."),
         ("Does it work offline?", "Yes. Once the page has loaded, conversions run in your browser without a connection.")],
)

EN_RANDOM = dict(
    slug="en-random", path="/en/random-picker/", alt=RANDOM["path"], short="Random picker",
    blurb="Pick names or numbers fairly",
    title="Random Picker – Pick a Random Name or Number",
    h1="Random name & number picker",
    desc="Draw random names from a list or random numbers from a range, without repeats. Great for giveaways, teams, raffles, and deciding who goes first.",
    lead="Paste a list or set a range, then draw. <b>No repeats</b> in a single draw.",
    og_big="Random picker", og_small="Names · numbers · giveaways",
    scripts=["random.js"],
    ui=('<div class="field" id="mode-field"><div class="seg" id="mode" role="group"><button type="button" data-v="items">From a list</button><button type="button" data-v="num">Numbers</button><button type="button" data-v="team">Teams</button></div></div>'
        '<div id="f-items"><div class="field"><label for="items">Items (one per line, or separated by commas)</label><div class="inp"><textarea id="items" style="min-height:140px">Alex\nSam\nJordan\nTaylor\nRiley</textarea></div><div class="hint" id="ic" style="color:var(--sub)"></div></div></div>'
        '<div id="f-num" hidden><div class="row2"><div class="field"><label for="lo">From</label><div class="inp"><input id="lo" inputmode="numeric" autocomplete="off" value="1"></div></div>'
        '<div class="field"><label for="hi">To</label><div class="inp"><input id="hi" inputmode="numeric" autocomplete="off" value="100"></div></div></div>'
        '<label style="display:flex;align-items:center;gap:8px;font-weight:600;color:var(--sub);margin-bottom:12px"><input type="checkbox" id="sort" checked style="width:20px;height:20px;accent-color:var(--pri)"> Sort from smallest</label>'
        '<div class="chips" style="margin-bottom:16px"><button class="chip" data-preset="num,1,6,1">Dice</button><button class="chip" data-preset="num,1,100,1">1–100</button><button class="chip" data-preset="num,1,49,6">6 of 49</button></div></div>'
        + '<div id="f-cnt">' + stepper("cnt", "How many to draw", 1, lang="en") + '</div>'
        + '<div id="f-team" hidden>' + stepper("teams", "Number of teams", 2, lang="en") + '</div>' +
        '<div class="btns"><button class="btn" id="go">Draw</button></div><div id="res" aria-live="polite" style="min-height:64px;margin-top:12px"></div>'),
    content="""
<h2>How it works</h2>
<ul><li><b>From a list</b>: type or paste names, one per line or separated by commas, then press <b>Draw</b>. Your list is kept on this device for next time.</li>
<li><b>Numbers</b>: set a range, choose how many to draw and press <b>Draw</b>. The presets cover a dice roll, 1 to 100 and a 6-of-49 lottery style draw.</li>
<li><b>Teams</b>: list everyone, choose the number of teams and press <b>Make teams</b>. Players are shuffled and team sizes differ by one at most, so 10 players in 2 teams is always 5 v 5.</li>
<li>Within a single draw nobody is picked twice.</li></ul>
<h2>Is it really random?</h2>
<p>Yes. Picks use your browser's cryptographic random number generator, the same kind used for security keys, and every item has exactly the same chance. Listing a name twice doubles its chance, which is useful for weighted draws.</p>
""",
    faq=[("Can I pick teams?", "Draw as many names as one team needs, then draw again from the rest for the next team. Or set the count to the full list to shuffle everyone into an order."),
         ("Is there a limit?", "Lists can be as long as you like. Number ranges can hold up to 100,000 numbers.")],
)

from pages.en_more import EN_LADDER, EN_ROULETTE, EN_BMI, EN_VAT, EN_COMPOUND, EN_LOAN, EN_AGE, EN_DAYS, EN_SPLIT
from pages.games import EN_GAMES, EN_GAME_NEXT
from pages.ui import rank_board
EN_TYPING["board"] = rank_board(dict(rankh="Daily passage ranking", loading="Loading the ranking", more="Show top 50", nickl="Your name on the ranking", nameph="2–10 characters", save="Save"), "ty")
from pages.games import _EN_YR
EN_REACTION["board"] = rank_board(dict(rankh="Today's reaction ranking", loading="Loading the ranking", more="Show top 50", nickl="Your name on the ranking", nameph="2–10 characters", save="Save"), "rx")
EN_REACTION["content"] += ("<h2>Daily ranking</h2><p>After all 5 rounds your average goes on today's ranking, and only your fastest average of the day is kept. The server checks that every round is between 100 and 1500 ms "
                           "and that enough real time passed for the waits and reactions, which filters out impossible results. Screen and touch delay differ between devices, so the same person may score a little differently on a phone and a computer.</p>" + _EN_YR)
EN_TYPING["content"] += "<h2>Yearly best</h2>" + _EN_YR
from pages.icons import svg, attrs
from config import VALUE_PAGES
EN_TOOLS = [EN_COUNTER, EN_QR, EN_TIMER, EN_REACTION, EN_TYPING, EN_MEME, EN_PERCENT, EN_RANDOM, EN_IMAGE, EN_PDF, EN_GIF,
            EN_LADDER, EN_ROULETTE, EN_BMI, EN_VAT, EN_COMPOUND, EN_LOAN, EN_AGE, EN_DAYS, EN_SPLIT] + EN_GAMES
# 애드센스 승인 전에는 숨김 (catalog.HIDDEN_*와 같은 방식): 주소로만 열리고 목록·검색·광고에서 빠짐
EN_HIDDEN = [EN_UNIT]
EN_GROUPS = [("Relaxing games", EN_GAMES), ("Everyday tools", [EN_COUNTER, EN_QR, EN_TIMER, EN_PERCENT, EN_DAYS, EN_AGE]),
             ("Decide & play", [EN_ROULETTE, EN_LADDER, EN_RANDOM, EN_REACTION, EN_TYPING, EN_MEME]),
             ("Money & health", [EN_VAT, EN_COMPOUND, EN_LOAN, EN_SPLIT, EN_BMI]),
             ("File tools", [EN_IMAGE, EN_PDF, EN_GIF])]
if VALUE_PAGES:
    EN_TOOLS.insert(7, EN_UNIT); EN_GROUPS[1][1].insert(4, EN_UNIT); EN_HIDDEN = []
_by = {t["slug"]: t for t in EN_TOOLS + EN_HIDDEN}
for _s, _n in {"en-counter": ["en-typing", "en-qr", "en-percent"], "en-qr": ["en-counter", "en-meme", "en-image"], "en-timer": ["en-reaction", "en-typing", "en-random"],
               "en-reaction": ["en-typing", "en-random", "en-timer"], "en-typing": ["en-reaction", "en-counter", "en-timer"], "en-meme": ["en-gif", "en-image", "en-qr"],
               "en-percent": ["en-split", "en-random", "en-counter"], "en-unit": ["en-percent", "en-timer", "en-counter"], "en-random": ["en-reaction", "en-percent", "en-timer"],
               "en-image": ["en-pdf", "en-meme", "en-gif"], "en-pdf": ["en-image", "en-counter", "en-qr"], "en-gif": ["en-meme", "en-image", "en-timer"],
               "en-ladder": ["en-roulette", "en-random", "en-split"], "en-roulette": ["en-ladder", "en-random", "en-reaction"],
               "en-bmi": ["en-age", "en-days", "en-percent"], "en-vat": ["en-percent", "en-split", "en-loan"],
               "en-compound": ["en-loan", "en-percent", "en-vat"], "en-loan": ["en-compound", "en-percent", "en-vat"],
               "en-age": ["en-days", "en-bmi", "en-timer"], "en-days": ["en-age", "en-timer", "en-counter"],
               "en-split": ["en-percent", "en-vat", "en-roulette"], **EN_GAME_NEXT}.items():
    _by[_s]["next"] = [_by[x] for x in _n]

def en_home():
    from html import escape as _e
    # 한국어 홈과 같은 도구 찾기: data-k(이름·설명·제목)로 걸러 보여 줌 (site.js가 처리)
    tiles = lambda items: '<div class="grid">' + "".join(
        f'<a class="tile" href="{i["path"]}" data-k="{_e((i["short"] + " " + i["blurb"] + " " + i["title"] + " " + i["slug"].replace("-", " ")).lower())}" data-n="{_e(i["short"])}">'
        f'<span class="ic" {attrs(i)}>{svg(i, "")}</span><b>{i["short"]}</b><span>{i["blurb"]}</span></a>'
        for i in items) + "</div>"
    search = ('<div class="search"><label class="sr" for="tool-q">Search tools</label><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
              '<input id="tool-q" type="search" placeholder="Find a tool (e.g. PDF, sudoku, timer)" autocomplete="off" enterkeyhint="go"></div>'
              '<div id="qres" hidden><div class="grid"></div><p class="note" id="qnone" hidden>No tool matches that. Try another word, or tell us what you need on the <a href="/en/about/">contact page</a>.</p></div>')
    body = (search + '<div id="home-list">' + "".join(f'<div class="sec-h"><h2>{t}</h2></div>{tiles(items)}' for t, items in EN_GROUPS) + '</div>'
            + '<h2>Free, private, no install</h2><div class="prose"><p>MaeilTool is a set of everyday tools that work in your browser: a word counter, QR codes, a timer, '
            'percentages, date and age calculators, a spin-the-wheel picker and ladder game, VAT, loan, compound interest, '
            'bill-splitting and BMI calculators, a reaction time test, a typing test, a meme generator, file tools, and daily puzzles: a new sudoku, nonogram, '
            'word search and memory game every day, the same board for everyone. Almost everything runs on your device, so your text, '
            'photos and files stay with you. No sign-up, no watermark.</p></div>')
    return dict(path="/en/", lang="en", h1="Free everyday tools that respect your privacy",
                title="MaeilTool – Free Calculators, Everyday Tools, File Tools & Daily Puzzles",
                desc="Free tools you use every day: word counter, spin the wheel, VAT and loan calculators, image and PDF tools, plus a new sudoku, nonogram and word search every day. No sign-up.",
                lead="Count words, test your reflexes, make memes and fix files. Free, no sign-up.", body=body, section="/en/", wide=True,
                og="en-home", og_big="Free everyday tools\n& daily puzzles", og_small="Word counter · PDF · Sudoku · Nonogram")

# ---------- About · Privacy (English) ----------
def EN_STATIC_PAGES(email):
    contact = f'<a href="mailto:{email}">{email}</a>'
    about = f"""<div class="prose card">
<p><b>MaeilTool</b> ("maeil" means "every day" in Korean) is a free collection of tools people reach for every day: a word counter, QR codes, a timer, percentages and unit conversion, a typing test, a reaction time test, a meme generator, and image, PDF and video tools. There is nothing to install and no account to create.</p>
<h2>How we build it</h2>
<ul><li>Almost every tool runs entirely in your browser. Your text, photos and files are processed on your device and are not uploaded. The only exception is the video to GIF converter, which converts the clip on our server and deletes it as soon as it is done.</li>
<li>Each tool page explains how the result is calculated, so you can check it yourself.</li>
<li>We fix errors as soon as we hear about them. If something looks wrong, please tell us.</li></ul>
<h2>Contact</h2>
<p>Bug reports, corrections and ideas for new tools are welcome at {contact}. We usually reply within a few days.</p></div>"""
    privacy = f"""<div class="prose card">
<p>This policy explains what information MaeilTool ("the site") handles and how. Effective date: December 5, 2026.</p>
<h2>1. Information we collect</h2>
<p>The site has no sign-up and does not ask for your name, email or other personal details. Text and numbers you type into a tool are processed in your browser and are not stored on our server. Some tools put your inputs in the page address so you can share a result; that address only goes where you choose to share it.</p>
<h2>2. Files</h2>
<p>Image compression and PDF merging run on your device, and your files are never uploaded. The video to GIF converter processes the clip on our server and deletes both the upload and the result as soon as the conversion is finished.</p>
<h2>3. Information created automatically</h2>
<p>To keep the service running and secure, our server and our content delivery network may briefly keep access logs such as IP address, browser type and time of visit.</p>
<p>To learn which pages are useful, the site keeps its own simple visit statistics: the time, the page, the referring site's domain, whether the device is a phone, the country, how many ad slots the page has, whether it was opened as a home-screen app, whether it is the first page of your visit, campaign tags in the link (utm), and, if the page was opened in an app's built-in browser such as KakaoTalk or Naver, that app's name. To count daily visitors, the IP address and browser details are mixed with a random value that changes every day and turned into a short code that cannot be reversed. <b>The original IP address and browser details are not stored</b>, and the statistics are not sent to any outside analytics service. To leave the site owner's own visits out, the IP address of each request is compared in memory with the owner's address; that address is not stored either.</p>
<p>Convenience features such as your best reaction and typing scores, recently used tools, the last values you entered in a calculator, and the setting to leave your visits out of the statistics are kept only in your browser's storage on your device. Clearing your browser data removes them.</p>
<h2>4. Advertising and cookies</h2>
<p>The site may show ads from Google AdSense. Third-party vendors, including Google, use cookies to serve ads based on your prior visits to this website or other websites. Google's use of advertising cookies enables it and its partners to serve ads to you based on your visits to this site and/or other sites on the internet.</p>
<p>You can opt out of personalized advertising in <a href="https://adssettings.google.com" rel="nofollow noopener">Google Ads Settings</a>, and opt out of third-party vendors' cookies for personalized advertising at <a href="https://www.aboutads.info" rel="nofollow noopener">www.aboutads.info</a>. See <a href="https://policies.google.com/technologies/ads" rel="nofollow noopener">how Google uses information from sites that use its services</a> for details. You can also block cookies in your browser settings.</p>
<h2>5. Outside data</h2>
<p>Exchange rates on the Korean pages are fetched once a day from ExchangeRate-API. No information about you is sent in that process.</p>
<h2>6. Contact</h2>
<p>Questions about this policy: {contact}. If this policy changes, we will post the update on this page.</p></div>"""
    return [dict(path="/en/about/", lang="en", alt="/about/", h1="About MaeilTool", title="About MaeilTool",
                 desc="MaeilTool is a free collection of everyday tools that run in your browser: word counter, QR codes, timer, typing test, meme generator and file tools.", body=about),
            dict(path="/en/privacy/", lang="en", alt="/privacy/", h1="Privacy policy", title="Privacy Policy",
                 desc="What information MaeilTool handles, whether your files are uploaded, and how advertising cookies work and how to opt out.", body=privacy)]
