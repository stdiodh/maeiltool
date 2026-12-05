"""English versions of the newer tools, written for visitors in Europe, the UK and elsewhere.
Each page is hand-written for an international reader (WHO BMI bands, EU/UK VAT, any currency), not a translation of the Korean page."""
from content import seg

def _f(id_, label, unit="", value="", mode="decimal", cur=False):
    u = f'<span class="unit cur-sym">€</span>' if cur else (f'<span class="unit">{unit}</span>' if unit else "")
    return (f'<div class="field"><label for="{id_}" id="{id_}-lbl">{label}</label><div class="inp">'
            f'<input id="{id_}" class="{"has-unit" if u else ""}" type="text" inputmode="{mode}" autocomplete="off" value="{value}">{u}</div></div>')

def _date(id_, label):
    return f'<div class="field"><label for="{id_}">{label}</label><div class="inp"><input type="date" id="{id_}"></div></div>'

def _result(k=""):
    return (f'<div class="result" id="out" hidden><div class="k" id="k">{k}</div><div class="big" id="big"></div>'
            '<div class="sub" id="sub"></div><div class="lines" id="lines"></div></div>'
            '<div class="btns"><button class="btn ghost" id="share" data-share="">Share result</button></div>')

def _stepper(id_, label, value):
    return (f'<div class="field"><span class="lbl">{label}</span><div class="stepper" id="{id_}" data-value="{value}">'
            f'<button type="button" aria-label="Fewer">−</button><output>{value}</output><button type="button" aria-label="More">+</button></div></div>')

CUR = seg("cur", [("€", "€ Euro"), ("£", "£ Pound"), ("$", "$ Dollar")], "Currency")
SHARE_LATER = '<div class="btns" id="share-box" hidden><button class="btn ghost" id="share" data-share="">Share result</button></div>'

# ---------------- Ladder game ----------------
EN_LADDER = dict(
    slug="en-ladder", path="/en/ladder-game/", alt="/tools/ladder/", short="Ladder game", icon="🪜", blurb="Pair names with prizes or chores",
    title="Ladder Game Online – Draw Lots for Prizes, Chores and Turns",
    h1="Ladder game",
    desc="An online ladder lottery (Amidakuji) for up to 8 people. Enter names and results, tap a name and watch it climb down to its result. Great for chores, prizes and who pays for coffee.",
    lead="Type the names and the results, then <b>tap a name</b> to follow its line down the ladder.",
    og_big="Ladder game", og_small="Amidakuji · up to 8 players",
    scripts=["ladder.js"],
    ui=(_stepper("cnt", "Players", 4)
        + '<div class="row2"><div><span class="lbl" style="font-weight:600;font-size:14.5px;color:var(--sub)">Players</span><div class="names" id="names" data-label="Player"></div></div>'
          '<div><span class="lbl" style="font-weight:600;font-size:14.5px;color:var(--sub)">Results</span><div class="names" id="results" data-label="Result"></div></div></div>'
        + '<div class="ladder-wrap"><div id="starts" style="position:relative;height:44px;margin:0 auto"></div><div id="ladder"></div><div id="ends" style="position:relative;height:36px;margin:0 auto"></div></div><p class="sr" id="lad-say" aria-live="polite"></p><p class="hint center" id="swipe" hidden>Swipe sideways to see the rest</p>'
        + '<ul class="list" id="maps"></ul>'
        + '<div class="btns"><button class="btn" id="all">Show all results</button><button class="btn ghost" id="again">New ladder</button></div>' + SHARE_LATER),
    content="""
<h2>How to play</h2>
<ol><li>Choose how many players there are (2 to 8).</li>
<li>Type each player's name on the left and a result on the right: a prize, a chore, a turn number, or "pays for coffee".</li>
<li>Tap a name. A marker follows the line straight down and <b>turns at every rung it meets</b>, so it ends on exactly one result. Or tap <b>Show all results</b> to send everyone down one after another.</li></ol>
<h2>Why it is fair</h2>
<p>A ladder always pairs each player with a different result: two lines can never end in the same place, because every rung simply swaps two neighbours. The rungs are placed with your browser's cryptographic random number generator, and the results stay hidden behind a question mark until a marker lands, so nobody can trace the lines in advance.</p>
<h2>Where the game comes from</h2>
<p>In Japan it is called <b>Amidakuji</b> and in Korea <b>sadari-tagi</b>, and it is a classic way to share out jobs or gifts at school and work. It is also known as "ghost leg" in Chinese-speaking countries.</p>
""",
    faq=[("Can two players get the same result?", "No. Each line ends on a different result, so with 4 players and 4 results everyone gets one result each."),
         ("Can I keep the same ladder?", "Yes. Changing names or results keeps the ladder as it is. Press New ladder to draw a fresh one.")],
)

# ---------------- Spin the wheel ----------------
EN_ROULETTE = dict(
    slug="en-roulette", path="/en/spin-the-wheel/", alt="/tools/roulette/", short="Spin the wheel", icon="🎡", blurb="Random picker wheel for food, games, prizes",
    title="Spin the Wheel – Random Name Picker Wheel (Free, No Sign-up)",
    h1="Spin the wheel",
    desc="Type your options and spin a wheel that slows down and stops on one. Pick lunch, a winner, a forfeit or whose turn it is. Up to 16 slices, results from a cryptographic random generator.",
    lead="Type your options, then press <b>Spin</b>. The wheel slows down and stops on one.",
    og_big="Spin the wheel", og_small="Random picker · up to 16 slices",
    scripts=["roulette.js"],
    ui=('<div class="wheel-box"><div class="wheel-pin" aria-hidden="true"></div><svg id="wheel" viewBox="-110 -110 220 220" role="img" aria-label="Wheel"></svg></div>'
        '<p class="wheel-res" id="wres" aria-live="polite"></p>'
        '<div class="btns"><button class="btn" id="spin">Spin</button></div>'
        '<div class="field" style="margin-top:14px"><label for="items">Options (one per line, or separated by commas · 2–16)</label>'
        '<div class="inp"><textarea id="items" style="min-height:120px" autocomplete="off">Pizza\nBurger\nSushi\nTacos\nPasta\nSalad</textarea></div>'
        '<div class="hint" id="ic"></div>'
        '<div class="chips" style="margin-top:8px"><button class="chip" data-set="lunch">Food</button><button class="chip" data-set="yn">Yes / No</button>'
        '<button class="chip" data-set="num">Numbers 1–6</button><button class="chip" data-set="fine">Forfeits</button></div></div>'
        '<label class="check"><input type="checkbox" id="drop"> Remove the picked option for the next spin</label>'
        '<ul class="list" id="hist" aria-label="Results so far"></ul>' + SHARE_LATER),
    content="""
<h2>How to use</h2>
<ol><li>Type your options, one per line or separated by commas. The buttons below fill in food, yes/no, numbers or forfeits.</li>
<li>Press <b>Spin</b> or tap the wheel. It spins fast, then slows right down. The slice under the red pointer wins.</li>
<li>Turn on "Remove the picked option" to draw a running order or several prizes without repeats.</li></ol>
<h2>Is the wheel fair?</h2>
<p>Yes. The winning slice is chosen <b>before</b> the wheel starts moving, using your browser's cryptographic random number generator (crypto.getRandomValues). The animation only shows that choice. Every slice has exactly the same chance, 1 divided by the number of options, and earlier spins do not affect later ones.</p>
<p>Your list is saved on this device for next time and added to the page address, so you can send a friend the same wheel. Nothing is stored on our server.</p>
<h2>Ideas</h2>
<ul><li>What's for dinner, which film to watch, where to travel</li>
<li>Classroom: who answers next, random groups, prize draws</li>
<li>Games: truth or dare, forfeits, who goes first</li></ul>
<p>Need to pair people with results? Try the <a href="/en/ladder-game/">ladder game</a>. Need several names at once or a number range? Use the <a href="/en/random-picker/">random picker</a>.</p>
""",
    faq=[("How many options can I add?", "Between 2 and 16. With more, the slices get too thin to read, so use the random picker instead."),
         ("Can I make one option more likely?", "Yes: type it twice. It gets two slices and twice the chance.")],
)

# ---------------- BMI ----------------
EN_BMI = dict(
    slug="en-bmi", path="/en/bmi-calculator/", alt="/calc/bmi/", short="BMI calculator", icon="⚖️", blurb="Metric or imperial, healthy weight range",
    title="BMI Calculator – Metric (kg, cm) and Imperial (lb, ft) with Healthy Weight Range",
    h1="BMI calculator",
    desc="Work out your body mass index in kg and cm or in pounds, feet and inches. See your WHO weight category and the healthy weight range for your height.",
    lead="Enter your height and weight to see your <b>BMI, category and healthy weight range</b>.",
    og_big="BMI calculator", og_small="kg · cm · lb · ft · WHO categories",
    scripts=["encalc.js"],
    ui=('<div id="app" data-calc="bmi">' + seg("unit", [("met", "Metric (cm, kg)"), ("imp", "Imperial (ft, lb)")])
        + '<div class="row2" id="f-met">' + _f("h", "Height", "cm", "170") + _f("w", "Weight", "kg", "68") + '</div>'
        + '<div id="f-imp" hidden><div class="row2">' + _f("ft", "Height (feet)", "ft", "5", "numeric") + _f("in", "and inches", "in", "7") + '</div>' + _f("lb", "Weight", "lb", "150") + '</div>'
        + _result("Body mass index (BMI)").replace('<div class="lines" id="lines"></div>', '<div class="bmi-bar en" id="bar" aria-hidden="true"><i></i><span>18.5</span><span>25</span><span>30</span><span>35</span><span>40</span></div><div class="lines" id="lines"></div>')
        + '</div>'),
    content="""
<h2>How BMI is calculated</h2>
<p>BMI is your <b>weight in kilograms divided by your height in metres squared</b>. Someone 1.70 m tall weighing 68 kg has a BMI of 68 ÷ (1.7 × 1.7) = 23.5. In imperial units the formula is 703 × weight in pounds ÷ height in inches squared.</p>
<h2>WHO categories for adults</h2>
<div class="tscroll"><table><tr><th>BMI</th><th>Category</th></tr>
<tr><td>below 18.5</td><td>Underweight</td></tr>
<tr><td>18.5 – 24.9</td><td>Healthy weight</td></tr>
<tr><td>25 – 29.9</td><td>Overweight</td></tr>
<tr><td>30 – 34.9</td><td>Obesity class I</td></tr>
<tr><td>35 – 39.9</td><td>Obesity class II</td></tr>
<tr><td>40 and above</td><td>Obesity class III</td></tr></table></div>
<p>Some health services use lower cut-offs for people of South Asian, Chinese, other Asian, Middle Eastern, Black African or African-Caribbean background, for example from 23 for overweight and 27.5 for obesity, because health risks start at a lower BMI.</p>
<h2>What BMI does not tell you</h2>
<ul><li><b>Muscle versus fat</b>: athletes can have a high BMI with little body fat.</li>
<li><b>Where fat sits</b>: waist size matters too. A waist more than half your height is a sign of raised risk.</li>
<li><b>Children and teenagers</b> need age- and sex-specific growth charts; these categories are for adults.</li></ul>
<p>The result is for information only and is not medical advice. Talk to a doctor about your own health.</p>
""",
    faq=[("What is a healthy weight for my height?", "The weight that gives a BMI from 18.5 to 24.9. The calculator shows this range for the height you enter."),
         ("Is BMI different for men and women?", "The formula and adult categories are the same. Women tend to have more body fat than men at the same BMI.")],
)

# ---------------- VAT (Europe) ----------------
VAT_RATES = [("AT", "Austria", 20), ("BE", "Belgium", 21), ("BG", "Bulgaria", 20), ("HR", "Croatia", 25), ("CY", "Cyprus", 19), ("CZ", "Czechia", 21),
             ("DK", "Denmark", 25), ("EE", "Estonia", 24), ("FI", "Finland", 25.5), ("FR", "France", 20), ("DE", "Germany", 19), ("GR", "Greece", 24),
             ("HU", "Hungary", 27), ("IE", "Ireland", 23), ("IT", "Italy", 22), ("LV", "Latvia", 21), ("LT", "Lithuania", 21), ("LU", "Luxembourg", 17),
             ("MT", "Malta", 18), ("NL", "Netherlands", 21), ("PL", "Poland", 23), ("PT", "Portugal", 23), ("RO", "Romania", 21), ("SK", "Slovakia", 23),
             ("SI", "Slovenia", 22), ("ES", "Spain", 21), ("SE", "Sweden", 25)]
VAT_OTHER = [("GB", "United Kingdom", 20), ("CH", "Switzerland", 8.1), ("NO", "Norway", 25)]
_opt = lambda c, n, r: f'<option value="{c}" data-r="{r}">{n} – {r:g}%</option>'
EN_VAT = dict(
    slug="en-vat", path="/en/vat-calculator/", alt="/calc/vat/", short="VAT calculator", icon="🧾", blurb="Add or remove VAT, all EU rates",
    title="VAT Calculator – Add or Remove VAT for Every EU Country and the UK",
    h1="VAT calculator",
    desc="Add VAT to a net price or take VAT out of a gross price. Standard rates for all 27 EU countries, the UK, Switzerland and Norway are built in, or type your own rate.",
    lead="Pick a country, type an amount and get the <b>net price, VAT and gross price</b> at once.",
    og_big="VAT calculator", og_small="All EU rates · UK · add or remove VAT",
    scripts=["encalc.js"],
    ui=('<div id="app" data-calc="vat">'
        + '<div><div class="field"><label for="country">Country</label><div class="inp"><select id="country">'
        + '<optgroup label="European Union">' + "".join(_opt(*x) for x in VAT_RATES) + '</optgroup>'
        + '<optgroup label="Outside the EU">' + "".join(_opt(*x) for x in VAT_OTHER) + '</optgroup></select></div></div>'
        + '</div><div class="row2">' + _f("rate", "VAT rate", "%", "19") + '<div></div></div>'
        + seg("mode", [("add", "Add VAT"), ("remove", "Remove VAT")])
        + _f("amt", "Net amount (before VAT)", value="100", cur=True) + CUR
        + _result() + '</div>'),
    content="""
<h2>The formulas</h2>
<div class="tscroll"><table><tr><th>You have</th><th>You want</th><th>Formula (20% example)</th></tr>
<tr><td>Net price</td><td>Gross price</td><td>net × 1.20</td></tr>
<tr><td>Gross price</td><td>Net price</td><td>gross ÷ 1.20</td></tr>
<tr><td>Gross price</td><td>VAT in it</td><td>gross − gross ÷ 1.20, or gross ÷ 6</td></tr></table></div>
<p>A common mistake is to take 20% off a gross price. On €120 including 20% VAT, the VAT is <b>€20</b>, not €24, because VAT is charged on the net price.</p>
<h2>Standard VAT rates</h2>
<p>The list above shows each country's <b>standard</b> rate as of December 2026. The highest in the EU is Hungary at 27%; the lowest is Luxembourg at 17%. Most countries also have one or two reduced rates for things like food, books, medicine, public transport or hotels, often between 5% and 13%. Type the reduced rate in the rate box if your item uses one.</p>
<p>Rates change from time to time, sometimes mid-year. Several countries raised their standard rate in 2024 and 2025, for example Finland (25.5%), Estonia (24%), Slovakia (23%) and Romania (21%). For invoices, check your tax authority's current rate.</p>
<h2>Rounding</h2>
<p>Amounts are shown to the cent. On invoices, VAT is normally rounded per line or per invoice to the nearest cent; the exact rule depends on the country.</p>
""",
    faq=[("How do I remove 20% VAT?", "Divide the gross amount by 1.2. £60 including VAT is £50 before VAT, and the VAT is £10."),
         ("Can I use it for sales tax in the US?", "Yes: pick any country, type your local sales tax rate in the rate box and use Add VAT.")],
)

# ---------------- Compound interest ----------------
EN_COMPOUND = dict(
    slug="en-compound", path="/en/compound-interest-calculator/", alt="/calc/savings/", short="Compound interest", icon="📈", blurb="Savings growth with monthly deposits",
    title="Compound Interest Calculator – Savings Growth with Monthly Deposits",
    h1="Compound interest calculator",
    desc="See how savings or investments grow with compound interest. Add a starting amount and a monthly deposit, choose how often interest compounds and see the balance year by year.",
    lead="Enter a starting amount, a monthly deposit and a rate to see <b>how your money grows</b>.",
    og_big="Compound interest", og_small="Monthly deposits · year by year",
    scripts=["encalc.js"],
    ui=('<div id="app" data-calc="compound">'
        + '<div class="row2">' + _f("p", "Starting amount", value="1000", cur=True) + _f("pm", "Monthly deposit", value="200", cur=True) + '</div>'
        + '<div class="row2">' + _f("rate", "Interest rate per year", "%", "5") + _f("years", "Years", "yrs", "10") + '</div>'
        + '<div class="chips" style="margin:-4px 0 12px"><button class="chip" data-y="5">5 years</button><button class="chip" data-y="10">10</button><button class="chip" data-y="20">20</button><button class="chip" data-y="30">30</button></div>'
        + seg("freq", [("12", "Monthly"), ("4", "Quarterly"), ("1", "Yearly")], "Interest compounds")
        + CUR + _result("Balance at the end") + '</div>'),
    content="""
<h2>What compound interest means</h2>
<p>With compound interest you earn interest on your interest. €1,000 at 5% a year becomes €1,050 after one year; in the second year the 5% is paid on €1,050, giving €1,102.50, and so on. Over long periods this snowball effect matters more than the rate itself.</p>
<p>The formula for a single amount is <b>A = P × (1 + r/n)<sup>n×t</sup></b>, where P is the starting amount, r the yearly rate, n the number of compounding periods per year and t the number of years. Monthly deposits are added at the end of each month.</p>
<h2>The rule of 72</h2>
<p>Divide 72 by the yearly rate to estimate how many years it takes to double your money: about 14.4 years at 5%, 10 years at 7.2%. The calculator shows the exact doubling time.</p>
<h2>What this does not include</h2>
<ul><li><b>Tax</b> on interest or investment gains, which depends on your country and on tax-free accounts such as an ISA in the UK.</li>
<li><b>Inflation</b>: at 2% inflation, money loses about a fifth of its buying power in 11 years.</li>
<li><b>Fees and changing returns</b>: stock market returns vary from year to year; a fixed rate is only an assumption.</li></ul>
""",
    faq=[("APR, AER, APY: which rate should I enter?", "Enter the nominal yearly rate and pick how often it compounds. If your bank quotes an AER or APY (which already includes compounding), enter it and choose Yearly."),
         ("Does compounding frequency matter much?", "A little. €10,000 at 5% for 10 years gives €16,289 compounded yearly and €16,470 compounded monthly.")],
)

# ---------------- Loan / mortgage ----------------
EN_LOAN = dict(
    slug="en-loan", path="/en/loan-calculator/", alt="/calc/loan/", short="Loan calculator", icon="🏦", blurb="Monthly payment and total interest",
    title="Loan Calculator – Monthly Payment, Total Interest (Mortgage, Car, Personal)",
    h1="Loan calculator",
    desc="Work out the monthly payment and total interest of a mortgage, car loan or personal loan with fixed repayments. Enter the amount, interest rate and term.",
    lead="Enter the loan amount, rate and term to see your <b>monthly payment and total interest</b>.",
    og_big="Loan calculator", og_small="Monthly payment · total interest",
    scripts=["encalc.js"],
    ui=('<div id="app" data-calc="loan">'
        + _f("p", "Loan amount", value="200000", cur=True)
        + '<div class="row2">' + _f("rate", "Interest rate per year", "%", "4") + _f("years", "Term", "yrs", "25") + '</div>'
        + '<div class="chips" style="margin:-4px 0 12px"><button class="chip" data-y="5">5 years</button><button class="chip" data-y="15">15</button><button class="chip" data-y="25">25</button><button class="chip" data-y="30">30</button></div>'
        + CUR + _result("Monthly payment") + '</div>'),
    content="""
<h2>How the payment is worked out</h2>
<p>Most mortgages and loans are <b>repayment (annuity) loans</b>: you pay the same amount every month, and each payment covers that month's interest plus a slice of the loan. Early payments are mostly interest; later ones are mostly principal.</p>
<p>The monthly payment is <b>M = P × i ÷ (1 − (1 + i)<sup>−n</sup>)</b>, where P is the amount borrowed, i the monthly rate (yearly rate ÷ 12) and n the number of months.</p>
<h2>Ways to pay less interest</h2>
<ul><li><b>A shorter term</b>: €200,000 at 4% costs about €116,700 in interest over 25 years, but about €66,300 over 15 years.</li>
<li><b>Overpaying</b> when your lender allows it reduces the balance that interest is charged on.</li>
<li><b>A lower rate</b>: one percentage point on a large mortgage is worth tens of thousands over the term.</li></ul>
<h2>What is not included</h2>
<p>Arrangement fees, insurance, interest-only periods and variable rates change the real cost. Compare offers using the APR or the EU's standardised ESIS sheet, which include fees.</p>
""",
    faq=[("Does it work for car and personal loans?", "Yes. Any loan with fixed equal monthly payments works the same way."),
         ("What if my rate changes?", "Enter the current rate to see the payment now. When the rate changes, re-enter the remaining balance, the new rate and the years left.")],
)

# ---------------- Age ----------------
EN_AGE = dict(
    slug="en-age", path="/en/age-calculator/", alt="/calc/age/", short="Age calculator", icon="🎂", blurb="Exact age in years, months, days",
    title="Age Calculator – Exact Age in Years, Months and Days, Next Birthday",
    h1="Age calculator",
    desc="Find your exact age in years, months and days from your date of birth, the day of the week you were born, how many days you have lived and how long until your next birthday.",
    lead="Enter a date of birth to see the <b>exact age</b> and the countdown to the next birthday.",
    og_big="Age calculator", og_small="Years · months · days · next birthday",
    scripts=["encalc.js"],
    ui=('<div id="app" data-calc="age"><div class="row2">' + _date("dob", "Date of birth") + _date("on", "Age on (today)") + '</div>' + _result("Age") + '</div>'),
    content="""
<h2>How age is counted</h2>
<p>Your age goes up by one on each birthday. Between birthdays, the calculator counts whole months since your last birthday and then the remaining days. Someone born on 15 June 1995 is 31 years, 5 months and 20 days old on 5 December 2026.</p>
<p>People born on <b>29 February</b> usually celebrate on 28 February or 1 March in other years. In the UK, for example, the legal birthday in a non-leap year is 1 March, which is what this calculator uses.</p>
<h2>Useful for</h2>
<ul><li>Forms and applications that ask for age on a certain date: change the "Age on" date.</li>
<li>Working out how old someone was at an event in the past.</li>
<li>Fun facts: days lived and the weekday you were born.</li></ul>
<p>In Korea, people used to count age differently (you were 1 at birth and everyone aged on New Year's Day). Since 2023 Korea uses the international age shown here for official purposes.</p>
""",
    faq=[("How many days old am I?", "The calculator shows the total number of days from your date of birth to the chosen date."),
         ("Is my data saved?", "No. The calculation happens in your browser. The dates are only kept in the page address so you can share the result.")],
)

# ---------------- Days between dates ----------------
EN_DAYS = dict(
    slug="en-days", path="/en/days-between-dates/", alt="/calc/dday/", short="Days between dates", icon="📅", blurb="Count days, weeks and weekdays",
    title="Days Between Dates Calculator – Count Days, Weeks and Working Days",
    h1="Days between dates",
    desc="Count the days between two dates, with weeks, months and the number of weekdays (Monday to Friday). Count down to a holiday, a trip or a deadline.",
    lead="Pick two dates to count the <b>days, weeks and weekdays</b> between them.",
    og_big="Days between dates", og_small="Days · weeks · weekdays · countdown",
    scripts=["encalc.js"],
    ui=('<div id="app" data-calc="days"><div class="row2">' + _date("d1", "Start date") + _date("d2", "End date") + '</div>'
        + '<div class="chips" style="margin:-4px 0 12px"><button class="chip" data-add="7">+1 week</button><button class="chip" data-add="30">+30 days</button><button class="chip" data-add="90">+90 days</button><button class="chip" data-add="100">+100 days</button><button class="chip" data-add="365">+1 year</button></div>'
        + '<label class="check"><input type="checkbox" id="inc"> Count the end date too</label>'
        + _result("Days between") + '</div>'),
    content="""
<h2>How days are counted</h2>
<p>By default the calculator counts the days from the start date up to, but not including, the end date: from Monday to Friday is 4 days. Tick <b>Count the end date too</b> when both days should count, for example for a hotel stay or leave from Monday to Friday inclusive (5 days).</p>
<h2>Weekdays</h2>
<p>Weekdays are Monday to Friday. Public holidays differ by country and region and are not removed, so subtract the holidays that fall in your period for an exact number of working days.</p>
<h2>Handy uses</h2>
<ul><li>Countdowns to Christmas, a wedding, a trip or exams</li>
<li>Notice periods, delivery times and deadlines (try the +30 and +90 day buttons)</li>
<li>Visa stays: the Schengen rule allows 90 days in any 180-day period</li></ul>
""",
    faq=[("Do leap years count?", "Yes. 29 February is counted like any other day."),
         ("What if the end date is before the start date?", "The calculator swaps them and still shows the number of days between.")],
)

# ---------------- Split the bill ----------------
EN_SPLIT = dict(
    slug="en-split", path="/en/split-bill-calculator/", alt="/calc/dutch/", short="Split the bill", icon="🍽️", blurb="Tip and share per person",
    title="Split the Bill Calculator – Tip and Amount per Person",
    h1="Split the bill",
    desc="Split a restaurant bill between friends with or without a tip. Choose the tip percentage and the number of people, and round up each share if you like.",
    lead="Enter the bill, the tip and the number of people to see <b>what each person pays</b>.",
    og_big="Split the bill", og_small="Tip · per person · round up",
    scripts=["encalc.js"],
    ui=('<div id="app" data-calc="split">' + _f("bill", "Bill amount", value="86.40", cur=True)
        + _f("tip", "Tip", "%", "10")
        + '<div class="chips" style="margin:-4px 0 12px"><button class="chip" data-tip="0">No tip</button><button class="chip" data-tip="5">5%</button><button class="chip" data-tip="10">10%</button><button class="chip" data-tip="15">15%</button><button class="chip" data-tip="20">20%</button></div>'
        + _stepper("ppl", "People", 2)
        + '<label class="check"><input type="checkbox" id="round"> Round each share up to a whole amount</label>'
        + CUR + _result("Each person pays") + '</div>'),
    content="""
<h2>How much to tip in Europe</h2>
<p>Tipping customs differ a lot. Use these as a rough guide and check the bill first: if it says <b>service included</b> (service compris, servizio incluso, Bedienung inbegriffen), no extra tip is expected.</p>
<div class="tscroll"><table><tr><th>Country</th><th>Usual tip in restaurants</th></tr>
<tr><td>United Kingdom</td><td>10–12.5%, often added as a service charge</td></tr>
<tr><td>Germany, Austria</td><td>round up or 5–10%, said when paying</td></tr>
<tr><td>France, Italy, Spain</td><td>service is included; leave small change for good service</td></tr>
<tr><td>Netherlands, Belgium</td><td>round up or about 5–10%</td></tr>
<tr><td>Nordic countries</td><td>not expected; round up if you wish</td></tr>
<tr><td>United States</td><td>15–20% before tax</td></tr></table></div>
<h2>Fair splitting</h2>
<p>An even split is quickest. If someone had much more, work out their share first, take it off the bill and split the rest. With <b>round up</b> on, everyone pays a whole amount and the extra goes to the tip.</p>
""",
    faq=[("Should the tip be on the amount before or after tax?", "In Europe prices include VAT, so the tip is simply a share of the bill. In the US people usually tip on the amount before sales tax."),
         ("Can I split between more than 50 people?", "The counter goes up to 50. For bigger groups, split per table and add the totals.")],
)

EN_MORE = [EN_LADDER, EN_ROULETTE, EN_BMI, EN_VAT, EN_COMPOUND, EN_LOAN, EN_AGE, EN_DAYS, EN_SPLIT]
