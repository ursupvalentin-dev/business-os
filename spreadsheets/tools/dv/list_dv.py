import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from listing import write
write(sys.argv[1] + "/Dividend Tracker - Etsy Listing.txt",
"Dividend Tracker Google Sheets, Dividend Income Spreadsheet, Dividend Calendar, Stock Portfolio Tracker, Passive Income Tracker",
["dividend tracker","dividend income","dividend calendar","dividend spreadsheet","passive income","stock tracker","portfolio tracker","google sheets","investment tracker","stock spreadsheet","dividend investing","income tracker","financial freedom"],
"""Know what you'll be paid, when, and how close you are to your income goal.

List your stocks and funds once. This Google Sheets tracker works out your yearly dividend income, your yield and your next paydays, and shows which bills your dividends already cover.

WHAT'S INSIDE (9 TABS)
• Start Here: a quick guide in plain words
• Dashboard: income a year, income a month after tax, yield, next paydays and biggest payers
• Setup: your monthly income goal, tax rate and warning levels
• Holdings: up to 30 stocks or funds, with yield, yield on cost, dividend raises and cuts
• Payments: a log for up to 400 dividends, reinvested or taken as cash
• Calendar: which months each stock pays you, all year long
• Income: this year against last year, by month and by sector
• Growth: 30 years of adding money, with and without reinvesting
• Bills Covered: list your bills and watch dividends pay them one by one

GOOD TO KNOW
• You type each stock's dividend. The sheet doesn't look dividends up for you.
• Live prices are optional and come from Google Finance. They can be delayed, and not every stock is covered.
• Growth results are estimates. Companies can cut dividends at any time.
• This is a tracking tool, not investment or tax advice.
• The companies in the example are made up.
• Digital product. Nothing is shipped. You need a free Google account.

FAQ
Does it work with monthly payers? Yes. Monthly, quarterly, twice a year and yearly.
Can I use it for ETFs and REITs? Yes, anything that pays a dividend.
Do I have to use live prices? No. You can type your own prices.
Can I use it on my phone? Yes, in the free Google Sheets app.""",
{"type":"Google Sheets dividend tracker mockup","name":"Dividend Tracker","text":"deep indigo #2F2B5E","light":"clean, bright daylight from the right","bg":"pale lavender #E8E7F4","grade":"modern, crisp, optimistic"},
[("Dashboard","silver laptop centered on a white desk, slightly angled, main listing image",["peach-colored mug","small green plant","indigo notebook"],"DIVIDEND TRACKER","Know your next payday",["9 tabs","Auto charts","Any device"]),
("Calendar","desktop monitor and tablet side by side showing the same screenshot",["small desk clock","jar of coins"],"SEE WHO PAYS YOU, AND WHEN","A full year of dividends",["Monthly to yearly payers","Expected and received"]),
("Bills Covered","lifestyle photo, hands only on a laptop keyboard at a bright kitchen counter",["cup of coffee","sealed plain envelopes"],"LET DIVIDENDS PAY THE BILLS","Cover them one by one",None),
("Growth","flat lay of a laptop on a peach linen cloth seen from above",["small seedling in a pot","brass paper clips"],"THE POWER OF REINVESTING","30 years at a glance",["With and without reinvesting","Goal year"]),
("Holdings","tablet propped on a stack of plain books with feature labels around it",["mint-green pen","reading glasses"],"SPOT RAISES AND CUTS","Yield and yield on cost for every stock",["Up to 30 holdings","Yield warnings","Optional live prices"])])
