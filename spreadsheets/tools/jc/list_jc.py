import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from listing import write
write(sys.argv[1] + "/Contractor Job Costing - Etsy Listing.txt",
"Contractor Job Costing Spreadsheet Google Sheets, Construction Estimate Template, Job Profit Tracker, Change Orders, Invoices, Labor Costs",
["job costing","contractor template","construction budget","estimate template","google sheets","job cost tracker","contractor invoice","change order form","construction","handyman business","remodeling business","profit calculator","small business"],
"""Find out which jobs make money while there's still time to fix them.

Type in your jobs, crew hours and receipts. This Google Sheets tracker adds up what each job has cost so far, works out what it's likely to cost by the end, and warns you when it's heading over budget.

WHAT'S INSIDE (10 TABS)
• Start Here: a quick guide in plain words
• Dashboard: open jobs, who owes you, changes waiting for a yes and your best jobs
• Setup: overhead, the profit you want and up to 15 crew members
• Estimate: list the work and get the price to ask for, with a message to copy
• Jobs: 60 jobs with budget, spent so far, likely final cost and likely profit
• Time: 400 rows of crew hours, priced for you
• Costs: 400 rows for materials, subs, permits and rentals
• Change Orders: 100 rows. The job's price goes up when the client says yes
• Invoices: 200 rows with due dates and late warnings
• Monthly: hours, job costs, money in and how many jobs you win

GOOD TO KNOW
• The jobs, names and prices in the example are made up. Type in your own.
• Likely final cost is a guess, based on what you've spent and how much of the job is done.
• It doesn't create printable invoices or connect to your bank. It tracks them.
• This is a planning tool, not tax or legal advice.
• Digital product. Nothing is shipped. You need a free Google account.

FAQ
What trades is it for? Remodelers, builders, painters, roofers, electricians, handymen and more.
I work alone. Is it still useful? Yes. Add yourself as the only crew member, so your own time counts.
Can it handle deposits and part payments? Yes. Use one invoice row for each payment.
Can I use it on my phone at the job? Yes, in the free Google Sheets app.""",
{"type":"Google Sheets contractor job costing mockup","name":"Contractor Job Costing","text":"steel blue #33414E","light":"crisp morning light through a workshop window","bg":"cool light gray #E8ECEF","grade":"sturdy, clean, professional"},
[("Dashboard","silver laptop centered on a solid wood workbench, slightly angled, main listing image",["tape measure","carpenter pencil","rolled house plans"],"CONTRACTOR JOB COSTING","Know which jobs make money",["10 tabs","60 jobs","Any device"]),
("Jobs","desktop monitor with feature labels around it",["yellow hard hat","coffee mug"],"CATCH IT BEFORE IT COSTS YOU","See the likely profit while the job is open",["Over budget warnings","Likely final cost"]),
("Estimate","lifestyle photo, hands only writing measurements beside a tablet",["wood samples","folding ruler"],"PRICE IT RIGHT","Your overhead and profit are built in",None),
("Invoices","phone and laptop side by side showing the same screenshot",["leather tool pouch","work gloves"],"KNOW WHO OWES YOU","Late payments turn red",["Due dates filled in","200 invoices"]),
("Monthly","tablet propped against a stack of lumber",["speed square","pencil"],"YOUR WHOLE YEAR","Hours, costs and money in",["Best paying jobs","Jobs you win"])])
