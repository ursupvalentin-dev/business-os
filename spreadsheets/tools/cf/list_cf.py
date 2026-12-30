import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from listing import write
write(sys.argv[1] + "/Craft Fair & Market Tracker - Etsy Listing.txt",
"Craft Fair Tracker Google Sheets, Vendor Event Planner, Craft Show Sales and Inventory Spreadsheet, Packing List, Market Booth Profit",
["craft fair tracker","craft show planner","vendor event tracker","market vendor","google sheets","craft fair inventory","booth packing list","craft business","farmers market","sales tracker","craft fair checklist","small business","maker gift"],
"""Know which fairs are worth it, and what to bring to the next one.

Type in your products, booth fees and what you sold. This Google Sheets tracker works out your true profit and what you earned per hour at each fair, then tells you which ones to go back to.

WHAT'S INSIDE (10 TABS)
• Start Here: a quick guide in plain words
• Dashboard: fairs coming up, applications due, stock running low and your best fairs
• Setup: card fees, gas, your sales goal and what a good fair pays you per hour
• Products: 60 products with profit each, stock left and what sells best
• Fairs: 60 fairs with fees, hours, profit and a Go again or Maybe
• Fair Sales: 400 rows for what you sold, by cash, card or app
• Booth Planner: sales to break even, and how many of each product to bring
• Packing List: 31 things filled in for you, with room for 60
• Cash Box: count your cash and see if it's over or short
• Monthly: the full year, best fairs and cash against card

GOOD TO KNOW
• The fairs, prices and sales in the example are made up. Type in your own.
• What to bring is a guess from your past fairs. It gets better as you add more.
• It doesn't connect to card readers or shops. You type the numbers in.
• This is a planning tool, not tax advice.
• Digital product. Nothing is shipped. You need a free Google account.

FAQ
Does it work for farmers markets and pop-ups? Yes. Any event where you have a booth.
Can I sell online too? Yes. Type those in Sold elsewhere and your stock stays right.
Do I log every single sale? You don't have to. One row per product per fair is enough.
Can I use it on my phone at the booth? Yes, in the free Google Sheets app.""",
{"type":"Google Sheets craft fair and market tracker mockup","name":"Craft Fair & Market Tracker","text":"forest green #2E4D45","light":"warm outdoor market light","bg":"pale sky #EFF7F9","grade":"handmade, fresh, inviting"},
[("Dashboard","silver laptop centered on a light wood market table, slightly angled, main listing image",["speckled ceramic mug","small potted plant","kraft price tags"],"CRAFT FAIR TRACKER","Know which fairs are worth it",["10 tabs","60 fairs","Any device"]),
("Fairs","desktop monitor with feature labels around it",["string lights","folded linen"],"WHAT DID YOU REALLY MAKE?","Profit and pay per hour for each fair",["Booth fee and gas counted","Go again or maybe"]),
("Booth Planner","lifestyle photo, hands only packing pottery into a crate beside a tablet",["wooden crate","tissue paper"],"KNOW WHAT TO BRING","And how much to sell to break even",None),
("Packing List","phone and laptop side by side showing the same screenshot",["canvas tote","cash box"],"NEVER FORGET THE TENT WEIGHTS","A packing list that's already filled in",["31 things listed","Room for 60"]),
("Products","tablet propped on a booth display shelf",["beaded earrings on a stand","stack of greeting cards"],"SEE WHAT SELLS","Stock counts down after each fair",["60 products","Low stock alerts"])])
