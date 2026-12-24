import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from listing import write
write(sys.argv[1] + "/Cash Stuffing Budget - Etsy Listing.txt",
"Cash Stuffing Budget Spreadsheet Google Sheets, Cash Envelope Tracker, Paycheck Budget Planner, Sinking Funds Tracker, Bank Slip Calculator",
["cash stuffing","cash envelopes","envelope budget","sinking funds","google sheets","budget spreadsheet","paycheck budget","cash budget","budget planner","money tracker","savings tracker","2027 budget","budget by paycheck"],
"""Real cash, zero guessing. Know what's in every envelope.

This Google Sheets budget plans each payday, tells you which bills to ask the bank for, and keeps track of every envelope as you spend.

WHAT'S INSIDE (10 TABS)
• Start Here: a quick guide
• Dashboard: every envelope, your next payday and your latest spending
• Setup: your name, start month and the bills you like to use
• Envelopes: up to 20, with a set amount for each payday
• Paydays: up to 26, so every dollar gets a job
• Stuffing: change any envelope on any payday
• Bank Slip: how many $100, $50, $20, $10, $5 and $1 bills you need
• Cash Log: write down spending, or move cash between envelopes
• Sinking Funds: goals, dates and how much each payday needs
• Monthly: cash in, cash out and where it went

GOOD TO KNOW
• Digital product. Nothing is shipped.
• You need a free Google account.
• Example data is included. Clear the white cells to start.
• This is a tracking tool, not financial advice.

FAQ
Am I paid weekly, every two weeks or twice a month? All work, because you type your own dates. There's room for 26 paydays: a full year if you're paid every two weeks or twice a month, or half a year if you're paid weekly (then start a fresh copy).
Can I skip $100 bills? Yes. Choose No for any bill on Setup.
Do I need real cash? No. It works for digital envelopes too.
Can I use it on my phone? Yes, in the free Google Sheets app.""",
{"type":"Google Sheets cash envelope budget template mockup","name":"Cash Stuffing Budget","text":"forest green #1F4D3A","light":"soft morning daylight from the left","bg":"warm cream with a sage tint #E4EFE6","grade":"clean, natural, slightly warm"},
[("Dashboard","silver laptop centered on a cream desk, slightly angled, main listing image",["sage and blush paper cash envelopes","small eucalyptus sprig","gold pen"],"CASH STUFFING BUDGET","Every envelope in one place",["10 tabs","Auto totals","Any device"]),
("Bank Slip","tablet standing upright with a phone beside it showing the same screenshot",["zip binder in forest green","plain play-money slips"],"KNOW WHICH BILLS TO ASK FOR","Your bank slip, done for you",["$100 to $1","Skip any bill"]),
("Envelopes","lifestyle photo, hands only stuffing a paper envelope beside an open laptop",["open budget binder","cup of tea","linen cloth"],"WHAT'S IN IT RIGHT NOW?","Up to 20 envelopes",None),
("Sinking Funds","flat lay of a laptop on a sage desk seen from above",["small wrapped gift","toy car","postcard with no text"],"BIG BILLS, NO SURPRISES","See what each payday needs",["Goal dates","On track or not"]),
("Monthly","desktop monitor on a tidy desk with feature labels around it",["stack of blush envelopes","honey-colored notebook"],"SEE WHERE THE CASH WENT","12 months at a glance",["Cash in and out","Pick any month","Auto chart"])])
