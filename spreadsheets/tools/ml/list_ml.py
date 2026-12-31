import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from listing import write
write(sys.argv[1] + "/Mileage Log - Etsy Listing.txt",
"Mileage Log Google Sheets, Business Mileage Tracker 2027, IRS Rate Tax Deduction Spreadsheet, Car Expense and Gas Tracker, Reimbursement",
["mileage log","mileage tracker","business mileage","google sheets","tax deduction","car expense tracker","gas tracker","self employed","small business","mileage template","vehicle log","freelancer taxes","2027 mileage log"],
"""Log a trip in seconds, and know what every mile is worth.

Save the places you drive to often. Then pick a date and a place, and this Google Sheets log fills in the miles, the reason and the right IRS rate for that day.

WHAT'S INSIDE (10 TABS)
• Start Here: a quick guide in plain words
• Dashboard: business miles, tax you could save, who owes you and your next service
• Setup: IRS rates for 2026 and 2027 filled in, including the July 2026 change
• Places: 40 saved places with miles, type and reason
• Trips: 600 trips for business, medical, charity and personal driving
• Cars: 5 cars with odometer readings, business use and service reminders
• Car Costs: 300 rows for gas, insurance and repairs
• Paid Back: what clients or an employer owe you for miles
• Tax Time: the mileage rate against your real costs, and a check that your log is complete
• Monthly: every month and quarter, and where you drive most

GOOD TO KNOW
• The trips, places and costs in the example are made up. Type in your own.
• It doesn't track you by GPS. You type in your trips.
• When the IRS announces a new rate, you add one row. Check irs.gov before you file.
• Tax savings are a rough estimate. This is not tax advice.
• Digital product. Nothing is shipped. You need a free Google account.

FAQ
Can I use it for 2026 and 2027? Yes. Each trip uses the rate for its own date. Change the year on Setup to see its totals.
What if my work pays me for miles? Pick who pays on the trip. It's added to what they owe you and left out of your tax totals.
Can I track more than one car? Yes, up to 5.
Can I use it on my phone? Yes, in the free Google Sheets app.""",
{"type":"Google Sheets mileage log mockup","name":"Mileage Log","text":"deep indigo #2F3B73","light":"bright daylight","bg":"soft mint #EFF8F4","grade":"clean, fresh, organized"},
[("Dashboard","silver laptop centered on a light desk, slightly angled, main listing image",["car keys on a leather fob","travel coffee cup","folded road map"],"MILEAGE LOG","Know what every mile is worth",["10 tabs","5 cars","2026 and 2027 rates"]),
("Trips","desktop monitor with feature labels around it",["sunglasses","small plant"],"LOG A TRIP IN SECONDS","Pick a place and the rest fills in",["600 trips","The right rate for each date"]),
("Tax Time","lifestyle photo, hands only sorting receipts beside a tablet",["paper receipts","pen"],"READY FOR TAX TIME","See which way gives you more",None),
("Cars","phone and laptop side by side showing the same screenshot",["car keys","notebook"],"EVERY CAR IN ONE PLACE","Odometer, costs and next service",["Up to 5 cars","Service reminders"]),
("Paid Back","tablet propped on a cafe table",["cappuccino","business cards"],"GET PAID FOR YOUR MILES","See who still owes you",["15 clients","Payments added up"])])
