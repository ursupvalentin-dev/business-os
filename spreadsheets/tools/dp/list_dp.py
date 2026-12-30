import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from listing import write
write(sys.argv[1] + "/3D Print Pricing & Profit - Etsy Listing.txt",
"3D Print Pricing Calculator Google Sheets, 3D Printing Cost Spreadsheet, Filament Tracker, Etsy Seller Profit Tracker, Quote Template",
["3d print pricing","3d printing cost","filament tracker","pricing calculator","google sheets","3d print business","3d printer owner","etsy seller tools","profit tracker","print farm tracker","custom quote","3d print shop","small business"],
"""Know what every print really costs, and what to charge for it.

Copy the grams and hours from your slicer. This Google Sheets calculator adds filament, power, printer wear, your time, failed prints and shop fees, then shows the lowest price to charge and the profit you'll keep.

WHAT'S INSIDE (10 TABS)
• Start Here: a quick guide in plain words
• Dashboard: sales, profit, orders to send and filament running low
• Setup: your power price, hourly pay, profit goal and up to 6 places you sell
• Printers: the real cost per hour for up to 8 printers
• Filament: 30 filaments that count down as you print, with reorder alerts
• Products: 60 products with cost, lowest price, profit and stock
• Custom Quote: price a one-off job and copy a ready-made message to your customer
• Print Log: 300 runs, good and failed, and what the fails cost you
• Sales: 300 orders with fees, costs and true profit
• Monthly: the full year, best products and best shops

GOOD TO KNOW
• The printers, prices and fees in the example are made up. Type in your own.
• It doesn't connect to your slicer, printer or shop. You type the numbers in.
• Shop fees change, so check your shop's help page and update them on Setup.
• This is a planning tool, not tax advice.
• Digital product. Nothing is shipped. You need a free Google account.

FAQ
Does it work with any printer? Yes. Type what it cost and how much power it uses.
Can I use it for resin? Yes. Type grams per bottle in place of grams per spool.
Does it handle several items on one plate? Yes. Type how many you make at once and the cost is split.
Can I use it on my phone? Yes, in the free Google Sheets app.""",
{"type":"Google Sheets 3D print pricing calculator mockup","name":"3D Print Pricing & Profit","text":"graphite #30343F","light":"clean soft studio light from the left","bg":"pale grey #E9EAEE","grade":"crisp, modern, workshop"},
[("Dashboard","silver laptop centered on a pale grey workbench, slightly angled, main listing image",["small teal 3D printed planter","spool of lime green filament","white mug"],"3D PRINT PRICING & PROFIT","Know what to charge for every print",["10 tabs","60 products","Any device"]),
("Products","desktop monitor with feature labels around it",["row of small geometric prints","digital caliper"],"WHAT DOES IT REALLY COST?","Filament, power, wear, time and fees",["Real cost per item","Lowest price to charge"]),
("Custom Quote","lifestyle photo, hands only typing on a laptop beside a finished print",["plain 3D printed sign blank","notebook"],"QUOTE A JOB IN A MINUTE","With a message ready to send",None),
("Filament","tablet propped against a shelf of colorful filament spools",["spools in teal, lime and graphite"],"NEVER RUN OUT MID-PRINT","Filament counts down as you print",["30 filaments","Reorder alerts"]),
("Monthly","laptop and tablet side by side showing the same screenshot",["small shipping box","roll of tape"],"SEE WHAT EARNS THE MOST","Your year, month by month",["Best products","Best shops"])])
