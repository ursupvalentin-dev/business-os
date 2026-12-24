"""Sheetsmith spec generator: Dividend Tracker (9 tabs)."""
import copy, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import common as C  # noqa: E402

INDIGO, MINT, PEACH, INDIGO_L, MINT_L, PEACH_L, WHITE = "2F2B5E", "1F7F69", "F4A97F", "E8E7F4", "DFF2EC", "FDEDE3", "FFFFFF"
C.configure(INK="2A2750", DARK=(INDIGO, MINT), MAIN=INDIGO, SUBC=INDIGO_L, BORDER="DDDCEA", CALC="F8F8FC")
from common import cell, bold, note, bad_input, date_of, kpi, card_border, title, sub, bar10, put, head, cf, eq, key, esc, okd, bad_date, col, DATE_FMT, MONEY  # noqa: E402
WARN, GOOD, BORDER, CALC, INK = C.WARN, C.GOOD, C.BORDER, C.CALC, C.INK
START, DASH_T, SET_T, HO_T, PA_T, CA_T, IN_T, GR_T, BI_T = ("Start Here", "Dashboard", "Setup", "Holdings", "Payments", "Calendar", "Income", "Growth", "Bills Covered")
q = lambda t: f"'{t}'"
SET, HO, PA, CA, IN, GR, BI = (q(t) for t in (SET_T, HO_T, PA_T, CA_T, IN_T, GR_T, BI_T))
NAMES = ["TD", "NAME", "LIVE", "GOAL", "TAX", "HIGH", "BIG", "YR", "VALUE", "COST", "INC", "YLD", "YOC", "NET", "RECY", "RECL", "GN"]
V = {n: f"{SET}!$R${4 + i}" for i, n in enumerate(NAMES)}
F0, NH, NP_, NS, NG, NB = 6, 30, 400, 12, 30, 12
HZ, PZ, GZ = F0 + NH - 1, F0 + NP_ - 1, 14 + NG
M, M2 = "$#,##0", "$#,##0.00"
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SECT = ["Technology", "Health care", "Financials", "Consumer staples", "Consumer discretionary", "Energy", "Utilities", "Real estate", "Industrials", "Communication", "Materials", "Funds"]
h = lambda c: f"{HO}!${c}${F0}:${c}${HZ}"
pa = lambda c: f"{PA}!${c}${F0}:${c}${PZ}"

# made-up companies: ticker, name, sector, shares, paid, price, dividend a share, last year's, pays, first month, pay day
EX = [("BRKW", "Brookwater Utilities", "Utilities", 85, 52.4, 61.2, 2.36, 2.24, "Quarterly", "Mar", 10), ("HOMR", "Homerun REIT", "Real estate", 140, 48.1, 53.75, 2.82, 2.76, "Monthly", "Jan", 15), ("PANT", "Pantry & Co", "Consumer staples", 60, 118.6, 142.3, 3.72, 3.52, "Quarterly", "Feb", 15), ("NWBK", "Northway Bank", "Financials", 95, 41.8, 55.1, 1.96, 1.8, "Quarterly", "Jan", 28),
      ("MEDL", "Medlark Health", "Health care", 45, 131.2, 158.9, 4.36, 4.12, "Quarterly", "Mar", 7), ("CHPS", "Chipstone Micro", "Technology", 38, 96.5, 171.4, 2.4, 2.08, "Quarterly", "Feb", 12), ("GRID", "Gridline Pipelines", "Energy", 120, 33.9, 39.6, 2.64, 2.6, "Quarterly", "Feb", 1), ("TOOL", "Ironleaf Tools", "Industrials", 32, 142.7, 187.5, 3.84, 3.6, "Quarterly", "Mar", 24),
      ("CALL", "Callwave Telecom", "Communication", 150, 21.6, 18.2, 1.1, 1.32, "Quarterly", "Jan", 20), ("SHOE", "Stride Footwear", "Consumer discretionary", 40, 88.4, 97.6, 1.72, 1.6, "Quarterly", "Jan", 5), ("DIVF", "Steady Dividend Fund", "Funds", 210, 68.2, 81.9, 2.72, 2.58, "Quarterly", "Mar", 28), ("BNDM", "Monthly Bond Fund", "Funds", 160, 24.9, 24.35, 1.02, 0.98, "Monthly", "Jan", 3),
      ("OREX", "Orex Mining", "Materials", 55, 62.3, 58.4, 3.1, 3.05, "Twice a year", "Apr", 18), ("TOLL", "Highgate Toll Roads", "Industrials", 180, 11.4, 12.1, 1.06, 1.04, "Twice a year", "Jan", 12)]
STEP = {"Monthly": 1, "Quarterly": 3, "Twice a year": 6, "Yearly": 12}


def default_data():
    pay = []
    for y in (2026, 2027):
        for t, _, _, sh, _, _, d1, d0, fr, m1, day in EX:
            for m in range(MON.index(m1) + 1, 13, STEP[fr]):
                if (y, m, day) <= (2027, 6, 15) and not (y == 2026 and t in ("TOLL", "OREX") and m < 7):
                    n = sh if y == 2027 else round(sh * (.82 if m < 7 else .92))
                    pay.append(((y, m, day), t, round(n * (d1 if y == 2027 else d0) * STEP[fr] / 12, 2), "No" if t in ("GRID", "CALL") else "Yes", None))
    pay.sort(key=lambda x: x[0])
    return {"name": "Morgan", "today": (2027, 6, 15), "live": "No", "goal": 1000, "tax": .15, "high": .08, "big": .2,
            "ho": [x[:10] for x in EX] + [(None,) * 10] * (NH - len(EX)), "pay": pay + [(None,) * 5] * (NP_ - len(pay)), "sect": list(SECT), "add": 600, "gy": None, "gd": .05, "gp": .04,
            "bills": [("Music streaming", 12), ("Cell phone", 55), ("Internet", 70), ("Water", 45), ("Electricity", 115), ("Car insurance", 130), ("Groceries", 480), ("Property tax", 310), ("Rent or mortgage", 1450)] + [(None, None)] * 3}


DATA = default_data()


def start_tab(data):
    steps = ["1. Holdings: list each stock or fund, your shares, what you paid, and its yearly dividend a share.", "2. Payments: type each dividend as it arrives.", "3. Setup: your monthly income goal, tax rate and warning levels.", "4. Dashboard: see your yearly income, yield and next paydays.", "5. Calendar and Income: which months pay you, and how you compare with last year.", "6. Growth: see what 30 years of reinvesting could do.", "7. Bills Covered: list your bills and watch dividends pay them off one by one."]
    tips = [("The example", "The companies in the example are made up. Replace them with your own."), ("Dividend a share", "The total for a year. If a stock pays $0.50 each quarter, type 2.00."), ("Yield", "Yearly dividends divided by today's price. Yield on cost uses what you paid instead."), ("Live prices", "Set to Yes on Setup and Google Finance fills any blank price. Prices can be delayed. Dividends are always typed by you."),
            ("Very high yields", "A yield far above similar companies can be a warning that a cut is coming."), ("Not advice", "This is a tracking tool, not investment or tax advice. Companies can cut dividends at any time."), ("Start fresh", "Clear the white cells on each tab. Leave Today blank on Setup.")]
    colors = [(WHITE, "White cells: type here."), (CALC, "Tinted cells: these calculate for you."), (GOOD, "Green: covered, raised or on track."), (PEACH_L, "Peach: worth a look."), (WARN, "Red: a cut, or something to check.")]
    return C.start_tab(START, "DIVIDEND TRACKER", "Know what you'll be paid, when, and how close you are to your income goal.", steps, tips, colors, "Thank you for your purchase! Happy payday.", INDIGO, MINT, MINT_L, PEACH)


def set_tab(data):
    rows = [("Your name", "name", None, "Shown on the Dashboard."), ("Today", "today", DATE_FMT, "Leave blank to use today. The example uses Jun 15, 2027."), ("Live prices", "live", None, "Yes = Google Finance fills any blank price. No = you type prices."), ("Monthly income goal", "goal", M, "The dividend income you want each month, after tax."),
            ("Tax on dividends", "tax", "0.0%", "Your own rate. Blank = 0%, for example in a Roth IRA."), ("Warn me when a yield is above", "high", "0.0%", "Blank = 8%."), ("Warn me when one stock is more than", "big", "0%", "Share of your dividend income. Blank = 20%.")]
    f, fm, at = [cell("B4", "Setting"), cell("C4", "Yours"), cell("D4", "Note")], [], {}
    for k, (lab, kk, fmt, n) in enumerate(rows):
        r = 5 + k
        put(f, r, "BCD", [lab, data[kk], n])
        at[kk] = f"C{r}"
        if fmt:
            fm.append({"range": f"C{r}", "format": fmt})
    p = lambda k, d: f"IF(ISNUMBER({at[k]}),{C.pct_in(at[k])},{d})"
    HT = F0 + NH
    vals = dict(TD=f"=IF({okd(at['today'])},INT({at['today']}),TODAY())", NAME=f'=TRIM({at["name"]}&"")', LIVE=f'=IF(LEFT({key(at["live"])},1)="y",1,0)', GOAL=f"=MAX(0,N({at['goal']}))", TAX=f"=MIN(0.9,MAX(0,{p('tax', 0)}))", HIGH=f"=IF(N({at['high']})>0,{C.pct_in(at['high'])},0.08)", BIG=f"=IF(N({at['big']})>0,{C.pct_in(at['big'])},0.2)", YR="=YEAR(R4)",
                VALUE=f"={HO}!M{HT}", COST=f"=ROUND(SUMPRODUCT({h('U')}*{h('V')}*({h('Y')}>0)),2)", INC=f"={HO}!N{HT}", YLD=f"=IF(R12=0,0,SUMIFS({h('Y')},{h('W')},\">0\")/R12)", YOC="=IF(R13=0,0,SUMPRODUCT(" + f"{h('Y')}*({h('V')}>0)" + ")/R13)", NET="=ROUND(R14*(1-R8)/12,2)",
                RECY=f"=ROUND(SUMIFS({pa('D')},{pa('S')},\">=\"&(R11*100+1),{pa('S')},\"<=\"&(R11*100+12)),2)", RECL=f"=ROUND(SUMIFS({pa('D')},{pa('S')},\">=\"&(R11*100-99),{pa('S')},\"<=\"&(R11*100-88)),2)", GN=f"=IF(OR(R7=0,R12+{GR}!R4=0),1000,IFERROR(MATCH(1,{GR}!$U$14:$U${GZ},0)-1,1000))")
    f += [cell(f"R{4 + i}", vals[n], DATE_FMT if n == "TD" else None) for i, n in enumerate(NAMES)]
    f += [cell("B14", "Ticker to try"), cell("C14", "NASDAQ:GOOG"), cell("D14", "Type a ticker the way Google Finance writes it. Works in Google Sheets only."), cell("B15", "Price found"), cell("C15", '=IF(TRIM(C14&"")="","",IFERROR(GOOGLEFINANCE(TRIM(C14&"")),"Not found"))', "#,##0.00")]
    return {"name": SET_T, "columns": [], "hide_gridlines": True, "tab_color": INDIGO, "grid_rows": 23, "grid_cols": 18, "column_widths": {"A": 2.5, "B": 38, "C": 20, "D": 70, "E": 2.5, "R": 10}, "hidden_columns": ["R"], "section_bars": [title("B2:D2", "SETUP"), sub("B13:D13", "TEST A TICKER", "left", MINT_L)], "formulas": f,
            "conditional_formats": [bad_date(at["today"])] + [bad_input(at[k]) for k in ("goal", "tax", "high", "big")], "validations": [{"range": at["live"], "type": "list", "values": ["Yes", "No"], "strict": False}],
            "fills": [{"range": "B4:D4", "color": PEACH_L}, {"range": "C15", "color": CALC}], "borders": [{"range": "B4:D11", "color": BORDER}, {"range": "B14:D15", "color": BORDER}], "number_formats": fm, "text_styles": [bold("B4:D4", 10, None, "center"), bold("B5:B15", 10), bold("C5:C15", 11, MINT, "center"), note("D5:D15", 9)]}


def ho_tab(data):
    f = [cell("B3", "One row for each stock or fund. Type the white columns; the rest is worked out for you.")]
    put(f, 5, "BCDEFGHIJKLMNOPQR", ["Ticker", "Company", "Sector", "Shares", "Paid a share", "Price you type", "Dividend a share (year)", "Last year's dividend", "Pays", "First pay month", "Price used", "Value", "Income a year", "Yield", "Yield on cost", "Dividend raise", "Status"])
    t = HZ + 1
    for k in range(NH):
        r = F0 + k
        put(f, r, "BCDEFGHIJK", data["ho"][k])
        m3 = f'LEFT({key(f"K{r}")},3)'
        fr = f'LEFT({key(f"J{r}")},1)'
        f += [cell(f"T{r}", f"={key(f'B{r}')}"), cell(f"L{r}", f'=IF(T{r}="","",IF(ISNUMBER(G{r}),G{r},IF({V["LIVE"]}=1,IFERROR(GOOGLEFINANCE(TRIM(B{r}&"")),""),"")))', M2), cell(f"U{r}", f'=IF(T{r}="",0,MAX(0,N(E{r})))'), cell(f"V{r}", f"=MAX(0,N(F{r}))"), cell(f"W{r}", f"=ROUND(U{r}*MAX(0,N(L{r})),2)"),
              cell(f"X{r}", f'=IF({fr}="m",1,IF(OR({fr}="t",{fr}="s",{fr}="h"),6,IF(OR({fr}="y",{fr}="a"),12,3)))'), cell(f"Y{r}", f"=ROUND(U{r}*MAX(0,N(H{r})),2)"),
              cell(f"Z{r}", f'=IF(ISNUMBER(K{r}),MIN(12,MAX(1,INT(K{r}))),IF({m3}="",X{r},IFERROR(INT((SEARCH({esc(m3)},"janfebmaraprmayjunjulaugsepoctnovdec")+2)/3),X{r})))'), cell(f"AA{r}", f'=IF(Y{r}>0,Y{r}+{NH + 10 - k}/1000000,"")'), cell(f"AB{r}", f"={key(f'D{r}')}"),
              cell(f"M{r}", f'=IF(T{r}="","",W{r})', M), cell(f"N{r}", f'=IF(T{r}="","",Y{r})', M2), cell(f"O{r}", f'=IF(OR(T{r}="",N(L{r})<=0),"",MAX(0,N(H{r}))/L{r})', "0.0%"), cell(f"P{r}", f'=IF(OR(T{r}="",V{r}=0),"",MAX(0,N(H{r}))/V{r})', "0.0%"), cell(f"Q{r}", f'=IF(OR(T{r}="",N(H{r})<=0,N(I{r})<=0),"",H{r}/I{r}-1)', "+0.0%;-0.0%;0.0%"),
              cell(f"R{r}", f'=IF(T{r}="","",IF(U{r}=0,"Add shares",IF(N(H{r})<=0,"Add a dividend",IF(N(L{r})<=0,"Add a price",IF(N(Q{r})<0,"Dividend cut",IF(O{r}>{V["HIGH"]},"High yield",IF(Y{r}>{V["BIG"]}*$N${t},"Big share of income","OK")))))))')]
    f += [cell(f"B{t}", "Total"), cell(f"M{t}", f"=ROUND(SUM(W{F0}:W{HZ}),2)", M), cell(f"N{t}", f"=ROUND(SUM(Y{F0}:Y{HZ}),2)", M2), cell(f"O{t}", f"={V['YLD']}", "0.0%"), cell(f"P{t}", f"={V['YOC']}", "0.0%")]
    s = f"R{F0}:R{HZ}"
    hid = ["T", "U", "V", "W", "X", "Y", "Z", "AA", "AB"]
    return {"name": HO_T, "columns": [], "hide_gridlines": True, "tab_color": MINT, "grid_rows": t + 1, "grid_cols": 28, "freeze": f"C{F0}", "column_widths": dict({"A": 2.5, "B": 11, "C": 25, "D": 22, "E": 9, "F": 11, "G": 11, "H": 14, "I": 13, "J": 14, "K": 11, "L": 11, "M": 13, "N": 13, "O": 9, "P": 10, "Q": 11, "R": 20, "S": 2.5}, **{c: 3 for c in hid}), "hidden_columns": hid,
            "section_bars": [title("B2:R2", "HOLDINGS")], "formulas": f, "conditional_formats": [bad_input(f"E{F0}:I{HZ}"), eq(s, "OK", GOOD), eq(s, "Dividend cut", WARN), cf(s, f'$R{F0}<>""', PEACH_L), cf(f"Q{F0}:Q{HZ}", f"AND(ISNUMBER($Q{F0}),N($Q{F0})>0)", GOOD), cf(f"Q{F0}:Q{HZ}", f"AND(ISNUMBER($Q{F0}),N($Q{F0})<0)", WARN), cf(f"B{F0}:B{HZ}", f'AND($T{F0}<>"",COUNTIF($T${F0}:$T${HZ},{esc(f"$T{F0}")})>1)', WARN)],
            "fills": [{"range": "B5:K5", "color": INDIGO}, {"range": "L5:R5", "color": MINT}, {"range": f"L{F0}:R{HZ}", "color": CALC}, {"range": f"B{t}:R{t}", "color": MINT_L}], "borders": [{"range": f"B5:R{t}", "color": BORDER}], "row_heights": {"5": 40},
            "validations": [{"range": f"D{F0}:D{HZ}", "type": "list_range", "source": f"={IN}!$H$23:$H${22 + NS}", "strict": False}, {"range": f"J{F0}:J{HZ}", "type": "list", "values": list(STEP), "strict": False}, {"range": f"K{F0}:K{HZ}", "type": "list", "values": MON, "strict": False}],
            "number_formats": [{"range": f"E{F0}:E{HZ}", "format": "#,##0.##"}, {"range": f"F{F0}:I{HZ}", "format": M2}], "text_styles": [note("B3", 10), head("B5:R5"), bold(f"B{F0}:B{t}", 10), {"range": f"E{F0}:R{t}", "align": "center"}, bold(f"N{F0}:N{t}", 11, MINT, "center"), bold(f"M{t}", 11, None, "center"), bold(f"O{t}:P{t}", 11, None, "center")]}


def pa_tab(data):
    f = [cell("B3", "Type each dividend when it lands in your account.")]
    put(f, 5, "BCDEFG", ["Date", "Ticker", "Amount", "Reinvested?", "Note", "Company"])
    for k in range(NP_):
        r = F0 + k
        put(f, r, "BCDEF", data["pay"][k])
        f += [cell(f"S{r}", f"=IF(AND({okd(f'B{r}')},N(D{r})>0),YEAR(B{r})*100+MONTH(B{r}),0)"), cell(f"T{r}", f"={key(f'C{r}')}"), cell(f"G{r}", f'=IF(T{r}="","",IFERROR(INDEX({h("C")},MATCH({esc(f"T{r}")},{h("T")},0))&"","Not in Holdings"))')]
    f += [cell("I5", "This year"), cell("J5", "Amount"), cell("I6", "Received"), cell("J6", f"={V['RECY']}", M2), cell("I7", "Reinvested"), cell("J7", f'=ROUND(SUMIFS(D{F0}:D{PZ},S{F0}:S{PZ},">="&({V["YR"]}*100+1),S{F0}:S{PZ},"<="&({V["YR"]}*100+12),E{F0}:E{PZ},"Yes"),2)', M2), cell("I8", "Taken as cash"), cell("J8", "=ROUND(J6-J7,2)", M2), cell("I9", "Payments"), cell("J9", f'=COUNTIFS(S{F0}:S{PZ},">="&({V["YR"]}*100+1),S{F0}:S{PZ},"<="&({V["YR"]}*100+12))', "0")]
    return {"name": PA_T, "columns": [], "hide_gridlines": True, "tab_color": PEACH, "grid_rows": PZ + 1, "grid_cols": 20, "freeze": f"A{F0}", "column_widths": {"A": 2.5, "B": 16, "C": 12, "D": 14, "E": 14, "F": 28, "G": 28, "H": 3, "I": 18, "J": 14, "S": 3, "T": 3}, "hidden_columns": ["S", "T"],
            "section_bars": [title("B2:J2", "PAYMENTS")], "formulas": f, "conditional_formats": [bad_date(f"B{F0}:B{PZ}"), bad_input(f"D{F0}:D{PZ}"), eq(f"G{F0}:G{PZ}", "Not in Holdings", PEACH_L), cf(f"B{F0}:B{PZ}", f'AND($B{F0}="",ISNUMBER($D{F0}))', PEACH_L)],
            "fills": [{"range": "B5:G5", "color": INDIGO}, {"range": f"G{F0}:G{PZ}", "color": CALC}, {"range": "I5:J5", "color": MINT}, {"range": "I6:J9", "color": CALC}], "borders": [{"range": f"B5:G{PZ}", "color": BORDER}, {"range": "I5:J9", "color": BORDER}],
            "validations": [{"range": f"C{F0}:C{PZ}", "type": "list_range", "source": f"={HO}!$B${F0}:$B${HZ}", "strict": False}, {"range": f"E{F0}:E{PZ}", "type": "list", "values": ["Yes", "No"], "strict": False}], "number_formats": [{"range": f"B{F0}:B{PZ}", "format": DATE_FMT}, {"range": f"D{F0}:D{PZ}", "format": M2}],
            "text_styles": [note("B3", 10), head("B5:G5"), head("I5:J5"), {"range": f"B{F0}:B{PZ}", "align": "center"}, bold(f"C{F0}:C{PZ}", 10, None, "center"), bold(f"D{F0}:D{PZ}", 11, MINT, "center"), {"range": f"E{F0}:E{PZ}", "align": "center"}, bold("I6:I9", 10), bold("J6:J9", 11, MINT, "center")]}


def ca_tab(data):
    f = [cell("B3", f'="Expected dividends in "&{V["YR"]}&", before tax. Actual pay dates can move a little."')]
    put(f, 5, "BC", ["Ticker", "Pays"])
    mc = [col(4 + i) for i in range(12)]
    f += [cell(f"{c}5", MON[i]) for i, c in enumerate(mc)] + [cell(f"{c}4", i + 1) for i, c in enumerate(mc)] + [cell("P5", "Year"), cell("Q5", "Received so far")]
    t = F0 + NH
    for k in range(NH):
        r = F0 + k
        f += [cell(f"B{r}", f'=TRIM({HO}!B{r}&"")'), cell(f"C{r}", f'=IF(OR({HO}!T{r}="",{HO}!Y{r}=0),"",IF({HO}!X{r}=1,"Monthly",IF({HO}!X{r}=3,"Quarterly",IF({HO}!X{r}=6,"Twice a year","Yearly"))))')]
        f += [cell(f"{c}{r}", f'=IF(OR({HO}!$Y{r}=0,MOD({c}$4-{HO}!$Z{r},{HO}!$X{r})<>0),"",ROUND({HO}!$Y{r}*{HO}!$X{r}/12,2))', M) for c in mc]
        f += [cell(f"P{r}", f'=IF({HO}!Y{r}=0,"",SUM(D{r}:O{r}))', M), cell(f"Q{r}", f'=IF({HO}!T{r}="","",ROUND(SUMIFS({pa("D")},{pa("T")},{esc(f"{HO}!$T{r}")},{pa("S")},">="&({V["YR"]}*100+1),{pa("S")},"<="&({V["YR"]}*100+12)),2))', M)]
    f += [cell(f"B{t}", "Expected")] + [cell(f"{c}{t}", f"=ROUND(SUM({c}{F0}:{c}{t - 1}),2)", M) for c in mc + ["P"]] + [cell(f"Q{t}", f"={V['RECY']}", M)]
    f += [cell(f"B{t + 1}", "Received")] + [cell(f"{c}{t + 1}", f'=IF({c}$4>MONTH({V["TD"]}),"",ROUND(SUMIFS({pa("D")},{pa("S")},{V["YR"]}*100+{c}$4),2))', M) for c in mc] + [cell(f"P{t + 1}", f"={V['RECY']}", M)]
    return {"name": CA_T, "columns": [], "hide_gridlines": True, "tab_color": INDIGO, "grid_rows": t + 21, "grid_cols": 17, "freeze": f"C{F0}", "column_widths": dict({"A": 2.5, "B": 12, "C": 14, "P": 11, "Q": 16}, **{c: 8.5 for c in mc}), "hidden_rows": [4],
            "section_bars": [title("B2:Q2", "DIVIDEND CALENDAR"), sub(f"B{t + 3}:Q{t + 3}", "EXPECTED EACH MONTH", "left", PEACH_L)], "formulas": f, "conditional_formats": [cf(f"D{F0}:O{t - 1}", f"ISNUMBER(D{F0})", MINT_L)],
            "fills": [{"range": "B5:Q5", "color": INDIGO}, {"range": f"B{F0}:Q{t - 1}", "color": CALC}, {"range": f"B{t}:Q{t}", "color": PEACH_L}, {"range": f"B{t + 1}:Q{t + 1}", "color": MINT_L}], "borders": [{"range": f"B5:Q{t + 1}", "color": BORDER}],
            "text_styles": [note("B3", 10), head("B5:Q5"), bold(f"B{F0}:B{t + 1}", 10), {"range": f"C{F0}:Q{t - 1}", "align": "center", "size": 10}, bold(f"P{F0}:P{t - 1}", 10, None, "center"), bold(f"D{t}:Q{t + 1}", 10, None, "center")],
            "charts": [{"type": "bar", "anchor": f"B{t + 4}", "data": f"{IN_T}!E5:E17", "categories": f"{IN_T}!B6:B17", "width": 31, "height": 7.5, "colors": [MINT], "legend": False}]}


def in_tab(data):
    f = [cell("B3", "What came in, month by month and year by year, before tax.")]
    put(f, 5, "BCDEF", ["Month", f'={V["YR"]}-1&""', f'={V["YR"]}&""', "Expected", "Change from last year"])
    for i in range(12):
        r = 6 + i
        g = lambda y: f'ROUND(SUMIFS({pa("D")},{pa("S")},({y})*100+{i + 1}),2)'
        f += [cell(f"B{r}", MON[i]), cell(f"C{r}", "=" + g(V["YR"] + "-1"), M), cell(f"D{r}", "=" + g(V["YR"]), M), cell(f"E{r}", f"={CA}!{col(4 + i)}{F0 + NH}", M), cell(f"F{r}", f'=IF(OR({i + 1}>=MONTH({V["TD"]}),C{r}=0),"",D{r}/C{r}-1)', "+0%;-0%;0%")]
    f += [cell("B18", "Total")] + [cell(f"{c}18", f"=ROUND(SUM({c}6:{c}17),2)", M) for c in "CDE"]
    put(f, 5, "HIJ", ["Year", "Received", "Growth"])
    for k in range(6):
        r = 6 + k
        y = f"({V['YR']}-{5 - k})"
        f += [cell(f"H{r}", f'={V["YR"]}-{5 - k}&""'), cell(f"I{r}", f'=ROUND(SUMIFS({pa("D")},{pa("S")},">="&({y}*100+1),{pa("S")},"<="&({y}*100+12)),2)', M), cell(f"J{r}", '=""' if k == 0 else "So far" if k == 5 else f'=IF(I{r - 1}=0,"",I{r}/I{r - 1}-1)', "+0%;-0%;0%")]
    put(f, 22, "HIJK", ["Sector", "Value", "Income a year", "Share of income"])
    put(f, 22, "BCDEF", ["Biggest payers", "Company", "Income a year", "Share of income", "Yield"])
    z = 22 + NS
    for k in range(NS + 1):
        r = 23 + k
        if k < NS:
            f.append(cell(f"H{r}", data["sect"][k])) if data["sect"][k] is not None else None
            x = key(f"$H{r}")
            dup = f'SUMPRODUCT((LOWER(TRIM($H$23:$H${r}&""))={x})*1)>1'
            f += [cell(f"{c}{r}", f'=IF(OR({x}="",{dup}),"",ROUND(SUMIFS({h(s)},{h("AB")},{esc(x)}),2))', M) for c, s in (("I", "W"), ("J", "Y"))]
        else:
            f += [cell(f"H{r}", "Not set")] + [cell(f"{c}{r}", f"=ROUND({V[n]}-SUM({c}23:{c}{z}),2)", M) for c, n in (("I", "VALUE"), ("J", "INC"))]
        f.append(cell(f"K{r}", f'=IF(OR(J{r}="",{V["INC"]}=0),"",J{r}/{V["INC"]})', "0%"))
    for k in range(10):
        r = 23 + k
        f += [cell(f"S{r}", f'=IF(COUNT({h("AA")})<{k + 1},0,MATCH(LARGE({h("AA")},{k + 1}),{h("AA")},0))')]
        ix = lambda c: f'=IF($S{r}=0,"",INDEX({h(c)},$S{r}))'
        f += [cell(f"B{r}", f'=IF($S{r}=0,"",TRIM(INDEX({h("B")},$S{r})&""))'), cell(f"C{r}", f'=IF($S{r}=0,"",INDEX({h("C")},$S{r})&"")'), cell(f"D{r}", ix("Y"), M), cell(f"E{r}", f'=IF($S{r}=0,"",D{r}/{V["INC"]})', "0%"), cell(f"F{r}", ix("O"), "0.0%")]
    e = z + 1
    return {"name": IN_T, "columns": [], "hide_gridlines": True, "tab_color": MINT, "grid_rows": e + 20, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 17, "C": 25, "D": 15, "E": 16, "F": 21, "G": 3, "H": 25, "I": 15, "J": 15, "K": 16, "L": 2.5, "S": 3}, "hidden_columns": ["S"],
            "section_bars": [title("B2:K2", "INCOME"), sub("B21:F21", "BIGGEST PAYERS", "left", PEACH_L), sub("H21:K21", "BY SECTOR", "left", MINT_L), sub(f"B{e + 2}:F{e + 2}", "THIS YEAR AND LAST YEAR"), sub(f"H{e + 2}:K{e + 2}", "INCOME BY SECTOR", "left", PEACH_L)], "formulas": f,
            "conditional_formats": [cf(x, f"AND(ISNUMBER({a}),N({a})>0)", GOOD) for x, a in (("F6:F17", "$F6"), ("J6:J10", "$J6"))] + [cf(x, f"AND(ISNUMBER({a}),N({a})<0)", PEACH_L) for x, a in (("F6:F17", "$F6"), ("J6:J10", "$J6"))],
            "fills": [{"range": "B5:F5", "color": INDIGO}, {"range": "B6:F17", "color": CALC}, {"range": "B18:F18", "color": INDIGO_L}, {"range": "H5:J5", "color": MINT}, {"range": "H6:J11", "color": CALC}, {"range": "B22:F22", "color": INDIGO}, {"range": "B23:F32", "color": CALC}, {"range": "H22:K22", "color": MINT}, {"range": f"I23:K{e}", "color": CALC}, {"range": f"H{e}", "color": CALC}],
            "borders": [{"range": x, "color": BORDER} for x in ("B5:F18", "H5:J11", "B22:F32", f"H22:K{e}")], "text_styles": [note("B3", 10), head("B5:F5"), head("H5:J5"), head("B22:F22"), head("H22:K22"), bold("B6:B18", 10), {"range": "C6:F18", "align": "center"}, bold("D6:D18", 11, MINT, "center"), bold("H6:H11", 10, None, "center"), bold("I6:I11", 11, MINT, "center"), {"range": "J6:J11", "align": "center"}, 
                            bold("B23:B32", 10), {"range": "D23:F32", "align": "center"}, bold("D23:D32", 11, MINT, "center"), bold(f"H23:H{e}", 10), {"range": f"I23:K{e}", "align": "center"}, bold(f"J23:J{e}", 11, MINT, "center")],
            "charts": [{"type": "bar", "anchor": f"B{e + 3}", "data": f"{IN_T}!C5:D17", "categories": f"{IN_T}!B6:B17", "width": 17.5, "height": 8, "colors": [PEACH, MINT]}, {"type": "barh", "anchor": f"H{e + 3}", "data": f"{IN_T}!J22:J{e}", "categories": f"{IN_T}!H23:H{e}", "width": 13.5, "height": 8, "colors": [INDIGO], "legend": False}]}


def gr_tab(data):
    f = [cell("B3", "What could happen if you keep adding money and reinvesting. An estimate, not a promise.")]
    rows = [("I add a month", "add", M, "New money for dividend stocks."), ("Starting yield", "gy", "0.0%", "Blank = your own yield from Holdings."), ("Dividends grow a year", "gd", "0.0%", "Average raise. Blank = 5%."), ("Prices grow a year", "gp", "0.0%", "Blank = 4%.")]
    put(f, 5, "BDE", ["My guesses", "Yours", "Note"])
    fm = []
    for k, (lab, kk, fmt, n) in enumerate(rows):
        r = 6 + k
        put(f, r, "BDE", [lab, data[kk], n])
        fm.append({"range": f"D{r}", "format": fmt})
    p = lambda c, d: f"=IF(ISNUMBER({c}),{C.pct_in(c)},{d})"
    f += [cell("R4", "=MAX(0,N(D6))"), cell("R5", p("D7", V["YLD"])), cell("R6", p("D8", "0.05")), cell("R7", p("D9", "0.04"))]
    f.append(cell("B11", f'=IF({V["GOAL"]}=0,"Set a monthly goal on Setup to see when you could reach it.",IF({V["GN"]}>=1000,"Your goal of "&TEXT({V["GOAL"]},"$#,##0")&" a month is more than {NG} years away. Try adding more each month.",IF({V["GN"]}=0,"You\'ve reached your goal of "&TEXT({V["GOAL"]},"$#,##0")&" a month!","You could reach "&TEXT({V["GOAL"]},"$#,##0")&" a month in "&({V["YR"]}+{V["GN"]})&", "&{V["GN"]}&IF({V["GN"]}=1," year"," years")&" from now.")))'))
    put(f, 13, "BCDEFGH", ["Year", "You've added", "Portfolio value", "Income a year", "Income a month after tax", "If you don't reinvest", "Toward goal"])
    for n in range(NG + 1):
        r, b = 14 + n, 13 + n
        fac = f"((1+$R$6)/(1+$R$7))^{n}"
        f += [cell(f"B{r}", f'={V["YR"]}+{n}&""'), cell(f"C{r}", f"=ROUND($R$4*12*{n},2)", M), cell(f"D{r}", f"={V['VALUE']}" if n == 0 else f"=ROUND(D{b}*(1+$R$7)+$R$4*12+E{b}*(1-{V['TAX']}),2)", M), cell(f"S{r}", f"={V['VALUE']}" if n == 0 else f"=ROUND(S{b}*(1+$R$7)+$R$4*12,2)"),
              cell(f"E{r}", f"=ROUND(D{r}*$R$5*{fac},2)", M), cell(f"F{r}", f"=ROUND(E{r}*(1-{V['TAX']})/12,2)", M), cell(f"G{r}", f"=ROUND(S{r}*$R$5*{fac}*(1-{V['TAX']})/12,2)", M), cell(f"H{r}", f'=IF({V["GOAL"]}=0,"",MIN(1,F{r}/{V["GOAL"]}))', "0%"), cell(f"U{r}", f"=IF(AND({V['GOAL']}>0,F{r}>={V['GOAL']}),1,0)")]
    e = GZ
    return {"name": GR_T, "columns": [], "hide_gridlines": True, "tab_color": PEACH, "grid_rows": e + 20, "grid_cols": 21, "column_widths": {"A": 2.5, "B": 12, "C": 16, "D": 18, "E": 17, "F": 24, "G": 22, "H": 15, "I": 2.5, "R": 5, "S": 5, "T": 3, "U": 3}, "hidden_columns": list("RSTU"),
            "section_bars": [title("B2:H2", "GROWTH"), sub(f"B{e + 2}:H{e + 2}", "MONTHLY INCOME AFTER TAX", "left", PEACH_L)], "formulas": f, "conditional_formats": [bad_input("D6:D9"), cf("B11:H11", f'OR(LEFT($B$11,4)="You ",LEFT($B$11,6)="You\'ve")', GOOD), cf("B11:H11", '$B$11<>""', PEACH_L), cf(f"B14:H{e}", "$U14=1", GOOD)],
            "fills": [{"range": "B5:H5", "color": MINT}, {"range": "B13:H13", "color": INDIGO}, {"range": f"B14:H{e}", "color": CALC}], "borders": [{"range": "B5:H9", "color": BORDER, "inner_vertical": False}, {"range": f"B13:H{e}", "color": BORDER}], "number_formats": fm,
            "text_styles": [note("B3", 10), head("B5:D5"), bold("E5", 9, WHITE, "left"), bold("B6:B9", 10), bold("D6:D9", 11, MINT, "center"), note("E6:E9", 9), bold("B11", 11), head("B13:H13"), bold(f"B14:B{e}", 10, None, "center"), {"range": f"C14:H{e}", "align": "center"}, bold(f"F14:F{e}", 11, MINT, "center")],
            "charts": [{"type": "line", "anchor": f"B{e + 3}", "data": f"{GR_T}!F13:G{e}", "categories": f"{GR_T}!B14:B{e}", "width": 24, "height": 8, "colors": [MINT, PEACH]}]}


def bi_tab(data):
    f = [cell("B3", "List your monthly bills, smallest or most important first. Dividends pay them from the top down.")]
    f += [cell("B5", "Dividends a month, after tax"), cell("D5", f"={V['NET']}", M2), cell("B6", "Bills covered"), cell("D6", f'=COUNTIF(G9:G{8 + NB},"Covered")&" of "&COUNTIF(C9:C{8 + NB},">0")')]
    put(f, 8, "BCDEFGH", ["Bill", "A month", "Covered now", "How much", "Progress", "Status", "Invest this much more"])
    for k in range(NB):
        r = 9 + k
        put(f, r, "BC", data["bills"][k])
        pr = f"SUMIF(C$9:C{r - 1},\">0\")" if k else "0"
        f += [cell(f"D{r}", f'=IF(N(C{r})<=0,"",ROUND(MIN(C{r},MAX(0,{V["NET"]}-{pr})),2))', M2), cell(f"E{r}", f'=IF(D{r}="","",D{r}/C{r})', "0%"), cell(f"F{r}", f'=IF(D{r}="","",{bar10(f"E{r}")})'), cell(f"G{r}", f'=IF(D{r}="","",IF(D{r}>=C{r},"Covered",IF(D{r}>0,"Partly covered","Not yet")))'),
              cell(f"H{r}", f'=IF(D{r}="","",IF(D{r}>=C{r},0,IF({V["YLD"]}=0,"-",ROUND(MAX(0,{pr}+C{r}-{V["NET"]})*12/({V["YLD"]}*(1-{V["TAX"]})),0))))', '$#,##0;-$#,##0;"-"')]
    z = 8 + NB
    f += [cell(f"B{z + 1}", "Total"), cell(f"C{z + 1}", f'=ROUND(SUMIF(C9:C{z},">0"),2)', M2), cell(f"D{z + 1}", f"=ROUND(SUM(D9:D{z}),2)", M2), cell(f"E{z + 1}", f'=IF(C{z + 1}=0,"",D{z + 1}/C{z + 1})', "0%"), cell(f"B{z + 2}", "\"Invest this much more\" covers that bill and every bill above it, at your yield today.")]
    s = f"G9:G{z}"
    return {"name": BI_T, "columns": [], "hide_gridlines": True, "tab_color": INDIGO, "grid_rows": z + 22, "grid_cols": 9, "column_widths": {"A": 2.5, "B": 28, "C": 14, "D": 16, "E": 13, "F": 18, "G": 18, "H": 24, "I": 2.5},
            "section_bars": [title("B2:H2", "BILLS COVERED"), sub(f"B{z + 4}:H{z + 4}", "BILLS AND DIVIDENDS", "left", PEACH_L)], "formulas": f, "conditional_formats": [bad_input(f"C9:C{z}"), eq(s, "Covered", GOOD), eq(s, "Partly covered", PEACH_L)],
            "fills": [{"range": "B5:D6", "color": MINT_L}, {"range": "B8:H8", "color": INDIGO}, {"range": f"D9:H{z}", "color": CALC}, {"range": f"B{z + 1}:H{z + 1}", "color": INDIGO_L}], "borders": [{"range": "B5:D6", "color": BORDER, "inner_vertical": False}, {"range": f"B8:H{z + 1}", "color": BORDER}], "number_formats": [{"range": f"C9:C{z}", "format": M2}],
            "text_styles": [note("B3", 10), bold("B5:B6", 10), bold("D5:D6", 11, MINT, "center"), head("B8:H8"), bold(f"B9:B{z + 1}", 10), {"range": f"C9:E{z}", "align": "center"}, bold(f"D9:D{z}", 11, MINT, "center"), bold(f"F9:F{z}", 10, MINT), {"range": f"G9:H{z}", "align": "center"}, bold(f"C{z + 1}:E{z + 1}", 11, None, "center"), note(f"B{z + 2}", 9)],
            "charts": [{"type": "bar", "anchor": f"B{z + 5}", "data": f"{BI_T}!C8:D{z}", "categories": f"{BI_T}!B9:B{z}", "width": 25, "height": 8, "colors": [PEACH, MINT]}]}


def dash_tab(data):
    f = [cell("B3", f'=IF({V["NAME"]}="","",{V["NAME"]}&"  |  ")&TEXT({V["TD"]},"mmmm d, yyyy")'), cell("R4", f"=IF({V['GOAL']}=0,0,MIN(1,{V['NET']}/{V['GOAL']}))"), cell("R5", f'=COUNTIF({h("R")},"Dividend cut")'), cell("R6", f'=COUNTIF({h("R")},"High yield")')]
    ks = [kpi("B5", "INCOME A YEAR", f"={V['INC']}", M, INDIGO), kpi("D5", "A MONTH, AFTER TAX", f"={V['NET']}", M, MINT), kpi("F5", "PORTFOLIO VALUE", f"={V['VALUE']}", M, PEACH), kpi("H5", "YIELD", f"={V['YLD']}", "0.0%", INDIGO),
          kpi("B9", "RECEIVED THIS YEAR", f"={V['RECY']}", M, MINT), kpi("D9", "YIELD ON COST", f"={V['YOC']}", "0.0%", PEACH), kpi("F9", "BILLS COVERED", f"={BI}!D6", None, INDIGO), kpi("H9", "GOAL REACHED IN", f'=IF({V["GOAL"]}=0,"-",IF({V["GN"]}>=1000,"{NG}+ years",IF({V["GN"]}=0,"Now",{V["YR"]}+{V["GN"]})))', "0", MINT)]
    f.append(cell("B13", f'=IF({V["GOAL"]}=0,"Set a monthly goal on Setup.",{bar10("R4")}&"  "&TEXT({V["NET"]},"$#,##0")&" of "&TEXT({V["GOAL"]},"$#,##0")&" a month")'))
    s = lambda c: f'{c}&IF({c}=1," stock"," stocks")'
    f.append(cell("B14", f'=IF({V["INC"]}=0,"Start on Holdings: add your stocks, shares and dividends.",IF(R5>0,"Heads up: "&{s("R5")}&" cut the dividend. Check Holdings.",IF(R6>0,"Heads up: "&{s("R6")}&" with a very high yield. Check Holdings.",IF(AND({V["GOAL"]}>0,R4>=1),"Goal reached! Your dividends pay you enough each month.","All good. No cuts and no yield warnings."))))'))
    put(f, 17, "BCDE", ["Coming up", "Expected", "Paydays", "Received"])
    for k in range(6):
        r = 18 + k
        f += [cell(f"S{r}", f"=EDATE({V['TD']}-DAY({V['TD']})+1,{k})"), cell(f"B{r}", f'=TEXT(S{r},"mmmm yyyy")')]
        cc = f"INDEX({CA}!$D${F0 + NH}:$O${F0 + NH},MONTH(S{r}))"
        f += [cell(f"C{r}", f"={cc}", M), cell(f"D{r}", f"=COUNT(INDEX({CA}!$D${F0}:$O${F0 + NH - 1},0,MONTH(S{r})))", "0"), cell(f"E{r}", (f"=ROUND(SUMIFS({pa('D')},{pa('S')},{V['YR']}*100+MONTH(S{r})),2)" if k == 0 else '="-"'), M)]
    put(f, 17, "GHI", ["Stock or fund", "Income a year", "Share"])
    for k in range(6):
        r, x = 18 + k, 23 + k
        f += [cell(f"G{r}", f'=IF({IN}!S{x}=0,"",IF({IN}!C{x}="",{IN}!B{x},{IN}!C{x}))'), cell(f"H{r}", f"={IN}!D{x}", M), cell(f"I{r}", f"={IN}!E{x}", "0%")]
    put(f, 27, "BCDE", ["Bill", "", "A month", "Status"])
    for k in range(6):
        r, x = 28 + k, 9 + k
        f += [cell(f"B{r}", f'=TRIM({BI}!B{x}&"")'), cell(f"D{r}", f'=IF(N({BI}!C{x})<=0,"",{BI}!C{x})', M), cell(f"E{r}", f"={BI}!G{x}")]
    put(f, 27, "GHI", ["In the future", "A month, after tax", "Value"])
    for k, n in enumerate((0, 5, 10, 15, 20, 30)):
        r, x = 28 + k, 14 + n
        f += [cell(f"G{r}", "Today" if n == 0 else f"In {n} years"), cell(f"H{r}", f"={GR}!F{x}", M), cell(f"I{r}", f"={GR}!D{x}", M)]
    y = 35
    sE = "E28:E33"
    return {"name": DASH_T, "columns": [], "hide_gridlines": True, "tab_color": INDIGO, "grid_rows": y + 20, "grid_cols": 19, "column_widths": {"A": 2.5, "B": 20, "C": 15, "D": 15, "E": 18, "F": 12, "G": 26, "H": 18, "I": 16, "J": 2.5, "R": 8, "S": 5}, "hidden_columns": ["R", "S"],
            "section_bars": [title("B2:I2", "MY DIVIDENDS"), sub("B16:E16", "NEXT PAYDAYS"), sub("G16:I16", "BIGGEST PAYERS", "left", PEACH_L), sub("B26:E26", "BILLS COVERED", "left", MINT_L), sub("G26:I26", "WHERE I'M HEADING"), sub(f"B{y}:I{y}", "EXPECTED AND RECEIVED THIS YEAR", "left", PEACH_L)], "kpi_cards": ks, "formulas": f,
            "conditional_formats": [cf("B14:I14", 'OR(LEFT($B$14,8)="All good",LEFT($B$14,4)="Goal")', GOOD), cf("B14:I14", '$B$14<>""', PEACH_L), eq(sE, "Covered", GOOD), eq(sE, "Partly covered", PEACH_L)],
            "fills": [{"range": "B17:E17", "color": INDIGO}, {"range": "G17:I17", "color": MINT}, {"range": "B27:E27", "color": MINT}, {"range": "G27:I27", "color": INDIGO}] + [{"range": x, "color": CALC} for x in ("B18:E23", "G18:I23", "B28:E33", "G28:I33")],
            "borders": [card_border(k) for k in ks] + [{"range": x, "color": BORDER} for x in ("B17:E23", "G17:I23", "G27:I33")] + [{"range": "B27:E33", "color": BORDER, "inner_vertical": False}],
            "text_styles": [note("B3", 11), bold("B13", 12, MINT), bold("B14", 11)] + [head(x) for x in ("B17:E17", "G17:I17", "B27:E27", "G27:I27")] + [bold(x, 10) for x in ("B18:B23", "G18:G23", "B28:B33", "G28:G33")] + [{"range": x, "align": "center"} for x in ("C18:E23", "H18:I23", "D28:E33", "H28:I33")] + [bold(x, 10, MINT, "center") for x in ("C18:C23", "H18:H23", "H28:H33")],
            "charts": [{"type": "bar", "anchor": f"B{y + 1}", "data": f"{IN_T}!D5:E17", "categories": f"{IN_T}!B6:B17", "width": 27, "height": 8.5, "colors": [MINT, PEACH]}]}


def build_spec(data=None):
    d = copy.deepcopy(data or DATA)
    tabs = [x(d) for x in (start_tab, dash_tab, set_tab, ho_tab, pa_tab, ca_tab, in_tab, gr_tab, bi_tab)]
    return {"filename": "Dividend Tracker", "locale": "en_US", "theme": {"header_font": WHITE, "border": BORDER, "accent": MINT, "section_colors": [INDIGO, INDIGO_L, PEACH_L], "chart_palette": [MINT, PEACH, INDIGO]}, "tabs": tabs}


if __name__ == "__main__":
    s = build_spec()
    json.dump(s, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
    print("tabs", len(s["tabs"]))
