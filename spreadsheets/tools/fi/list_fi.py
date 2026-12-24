import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from listing import write
write(sys.argv[1] + "/FIRE Calculator - Etsy Listing.txt",
"FIRE Calculator Google Sheets, Early Retirement Spreadsheet, Financial Independence Tracker, Lean Fat Barista FIRE, Retirement Planner",
["fire calculator","early retirement","fire spreadsheet","retirement planner","google sheets","fire movement","fire number","barista fire","investment tracker","net worth tracker","savings rate","financial freedom","retire early"],
"""Find your FIRE number, your FIRE date, and the fastest way there.

Type your age, what you've invested, what you save and what you spend. This Google Sheets calculator shows when work could become a choice.

WHAT'S INSIDE (9 TABS)
• Start Here: a quick guide in plain words
• Dashboard: your FIRE number, FIRE age, years to go, savings rate and milestones
• Setup: returns, inflation, withdrawal rate and Social Security or pension
• Accounts: what you have and what you add each year
• Spending: what you spend now and what you'd spend after FIRE
• FIRE Types: Lean, regular, Chubby, Fat and Barista FIRE side by side, plus 5 withdrawal rates
• What If: test 8 ideas and see how many years sooner each one gets you there
• Year by Year: up to 70 years of savings, growth and spending
• Check-Ins: log your total and watch the line climb

GOOD TO KNOW
• Everything is in today's dollars, after inflation.
• Results are estimates. They don't include taxes, fees or market swings.
• This is a planning tool, not financial advice.
• Digital product. Nothing is shipped. You need a free Google account.
• Example data is included. Clear the white cells to start.

FAQ
What's a FIRE number? Your yearly spending after FIRE divided by your withdrawal rate. At 4%, that's 25 times your spending.
Can I change the 4% rule? Yes. Type any withdrawal rate on Setup.
Can I set the age I want to stop working? Yes. The sheet shows whether your money lasts.
Can I use it on my phone? Yes, in the free Google Sheets app.""",
{"type":"Google Sheets early retirement calculator mockup","name":"FIRE Calculator","text":"charcoal #25303E","light":"warm golden-hour light from the left","bg":"soft cream with an ember tint #FBE6DD","grade":"warm, clean, confident"},
[("Dashboard","silver laptop centered on a light oak desk, slightly angled, main listing image",["ceramic coffee cup","small green plant","charcoal notebook"],"FIRE CALCULATOR","Your number. Your date.",["9 tabs","Auto charts","Any device"]),
("FIRE Types","desktop monitor and tablet side by side showing the same screenshot",["ember-colored candle","folded linen cloth"],"LEAN, FAT OR BARISTA?","Compare 5 kinds of FIRE",["Years to go","5 withdrawal rates"]),
("What If","lifestyle photo, hands only on a laptop keyboard at a sunny kitchen table",["bowl of oranges","open notebook with blank pages"],"WHAT IF YOU SAVED $250 MORE?","See how many years sooner",None),
("Year by Year","flat lay of a laptop on a cream desk seen from above",["compass","pair of sunglasses","map with no text"],"70 YEARS AT A GLANCE","Save, grow, then live on it",["Today's dollars","Social Security ready"]),
("Check-Ins","tablet propped on a stack of plain books with feature labels around it",["amber glass jar","fountain pen"],"WATCH IT CLIMB","Log your total, see your progress",["Easy check-ins","Progress chart","Milestones"])])
