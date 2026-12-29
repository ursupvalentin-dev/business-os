import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from listing import write
write(sys.argv[1] + "/Garden Planner - Etsy Listing.txt",
"Garden Planner Google Sheets, Vegetable Garden Spreadsheet, Planting Calendar, Garden Layout, Harvest Tracker, Raised Bed Planner",
["garden planner","vegetable garden","planting calendar","garden spreadsheet","google sheets","garden layout","harvest tracker","raised bed planner","seed starting","garden journal","garden log","gardening gift","seed inventory"],
"""Know what to plant, when to plant it, and what it's worth.

Type your last spring frost and first fall frost. This Google Sheets planner works out when to start seeds, when to plant outside and when to expect your first harvest, for every plant on your list.

WHAT'S INSIDE (10 TABS)
• Start Here: a quick guide in plain words
• Dashboard: what's ready to pick, what to plant next and today's garden jobs
• Setup: your frost dates and season length
• Plant List: 26 plants to start with, room for 40, with dates, spacing and seeds you still need
• My Garden: up to 60 plantings in 8 beds, with harvest dates and how full each bed is
• Planting Calendar: a colorful full-year chart of start, plant, grow and harvest
• Garden Map: a 20 x 16 square foot grid that colors itself by plant type
• Care: jobs that repeat, plus a job list for every month
• Harvest: weigh what you pick and see what it would cost at the store
• Budget: 8 categories, and whether your garden has paid for itself

GOOD TO KNOW
• Planting times are a general guide. Your seed packet, area and weather come first.
• You look up your own frost dates. The sheet doesn't check the forecast.
• The store prices in the example are made up. Type your own.
• The monthly job list follows a spring-to-fall season. Change it to suit your area.
• Digital product. Nothing is shipped. You need a free Google account.

FAQ
Can I add my own plants? Yes, up to 40 in total.
Does it work for pots and raised beds? Yes. Give each one a name and a size.
Can I use it again next year? Yes. Make a copy and change your frost dates.
Can I use kilos? Yes, for harvests. Bed sizes are in feet and spacing is in inches.
Can I use it on my phone? Yes, in the free Google Sheets app.""",
{"type":"Google Sheets garden planner mockup","name":"Garden Planner","text":"forest green #2F5D3A","light":"warm morning sunlight with soft leaf shadows","bg":"pale leaf green #E6F0E0","grade":"fresh, sunny, natural"},
[("Dashboard","silver laptop centered on a weathered wooden garden table, slightly angled, main listing image",["terracotta pot with basil","small hand trowel","three ripe tomatoes"],"GARDEN PLANNER","Know what to plant and when",["10 tabs","Dates fill in","Any device"]),
("Planting Calendar","desktop monitor and tablet side by side showing the same screenshot",["plain seed envelopes","small watering can"],"YOUR WHOLE SEASON AT A GLANCE","From first seed to last harvest",["Start, plant, grow, harvest","Based on your frost dates"]),
("Garden Map","flat lay of a laptop on burlap seen from above",["garden twine","green leaves"],"DRAW YOUR BEDS","It colors itself by plant type",None),
("My Garden","lifestyle photo, hands only in garden gloves holding a tablet beside a raised bed",["wooden plant markers","young lettuce"],"WILL IT ALL FIT?","See how full each bed is",["8 beds","60 plantings"]),
("Harvest","tablet propped on a wooden crate of vegetables with feature labels around it",["carrots","yellow kitchen scale"],"WHAT'S YOUR GARDEN WORTH?","Weigh it, log it, add it up",["Top 10 plants","Month by month","lb or kg"])])
