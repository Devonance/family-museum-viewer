"""Writes numbers, dates, money and titles out the way a person says them, because Kokoro reads 1698 as "one thousand six hundred ninety-eight", $300 as "dollar three hundred" and Henry VIII as "Henry roman eight".
usage: python tools/spoken.py      shows examples and checks them"""
import re, sys
ONE = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(); TEN = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
two = lambda n: ONE[n] if n < 20 else TEN[n // 10] + ("-" + ONE[n % 10] if n % 10 else "")
def year(n):
    if n % 1000 == 0: return two(n // 1000) + " thousand"
    if 2000 < n < 2010: return "two thousand " + ONE[n % 10]
    return two(n // 100) + (" hundred" if n % 100 == 0 else " oh " + ONE[n % 100] if n % 100 < 10 else " " + two(n % 100))
def many(w): return w[:-1] + "ies" if w.endswith("y") else w + ("es" if w.endswith("x") else "s")
def decade(n): w = year(n).split(" "); h = w[-1].split("-"); h[-1] = many(h[-1]); w[-1] = "-".join(h); return " ".join(w)
def nth(n): return f"{n}{'th' if 10 < n % 100 < 14 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
MONTH = "(January|February|March|April|May|June|July|August|September|October|November|December)"; ROMAN = {r: i for i, r in enumerate("_ I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI".split())}; ORD = "_ First Second Third Fourth Fifth Sixth Seventh Eighth Ninth Tenth Eleventh Twelfth Thirteenth Fourteenth Fifteenth Sixteenth".split()
KING = "Edward|Henry|Charles|James|George|William|Richard|John|Elizabeth|Mary|Frederick|Philip|Louis|Robert|David|Pope [A-Z][a-z]+"
def money(m):
    a, n, c, big = m.group("a") or "", m.group("n"), m.group("c"), m.group("big") or ""; pound = m.group("s") == "£"; one = n == "1" and not big; w = "pound" if pound else "dollar"
    if a and not one: return f"{a}{n}-{w}"
    t = f"{n}{big} {w}" + ("" if one else "s")
    if c and c != "00": t += f" and {int(c)} " + ("pence" if pound else "cent" + ("" if int(c) == 1 else "s"))
    return a + t
def say(s):
    s = re.sub(r"\s*\([^()]*(?:\bpp?\. ?\d|\b\d+:\d+|\bfols?\. ?\d|\b\d+\.\d+-\d+\.\d+|\b[A-Z0-9]{4}-[A-Z0-9]{3,4}\b|\b\d{5,}\b)[^()]*\)|\s*\((?:[3-9]\d{3}|picture ?)\)", "", s); s = re.sub(r"\(\s*[,;]\s*", "(", s)          # page and film numbers are for the eye
    s = re.sub(r"\b(\d{4})[-–](\d{1,4})\b", lambda m: f"{m[1]} to {m[2] if len(m[2]) > 2 else two(int(m[2]))}", s).replace("–", " to ").replace("·", ", ").replace("& ", "and ").replace("…", "...")
    for a, b in ((r"\bSt\. ", "Saint "), (r"\bCo\. ", "County "), (r"\b(?:c|ca|abt)\. (?=\d)", "about "), (r"\bMr\. ", "Mister "), (r"\bMrs\. ", "Missus "), (r"\bDr\. (?=[A-Z])", "Doctor "), (r"\bMaj\. ", "Major "), (r"\bLieut\. ", "Lieutenant "), (r"\bEsq\.", "Esquire"), (r"\bdau\. ", "daughter "), (r"\bApr\. ", "April "), (r"\bD\.C\.", "D C"), (r"\bU\.S\.", "U S"), (r"\bNos?\. ?(?=\d)", "number ")): s = re.sub(a, b, s)
    s = re.sub(r"\b(World War) (I{1,2})\b", lambda m: m[1] + (" One" if m[2] == "I" else " Two"), s)
    s = re.sub(rf"\b((?:{KING})) (I|[IVX]{{2,5}}|V|X)\b(?!\.? [A-Z][a-z]+ was)", lambda m: f"{m[1]} the {ORD[ROMAN[m[2]]]}" if m[2] in ROMAN else m[0], s)
    s = re.sub(r"\b([A-Z][a-z]+) (II|III|IV|VI|VII|VIII|IX)\b", lambda m: f"{m[1]} {two(ROMAN[m[2]])}" if m[1] in ("Class", "Part", "Book", "Volume", "Chapter", "Act") else f"{m[1]} the {ORD[ROMAN[m[2]]]}", s)
    s = re.sub(r"(?<![\w.])((?:[A-Z]\. ?)+)(?=[A-Z][a-z]+)", lambda m: m[1].replace(". ", " ").replace(".", " ") if len(re.findall("[A-Z]", m[1])) > 1 or m.start() == 0 or re.search(r"(?:^|[ (\"“])(?:[A-Z][a-z]+|to|by|of|and|with|the|for|son|wife|from|named|was|as) $|[\"“(]$", s[max(0, m.start() - 24):m.start()]) else m[0], s)          # initials, without a stop in the middle of a name
    s = re.sub(r"(?P<a>\b[Aa]n? )?(?P<s>[£$]) ?(?P<n>\d{1,3}(?:,\d{3})+|\d+)(?:\.(?P<c>\d\d)\b)?(?P<big> (?:million|thousand|hundred))?", money, s)
    s = re.sub(r"\b(\d+)s\.?(?=,? (?:and )?\d+d\b)", lambda m: m[1] + (" shilling" if m[1] == "1" else " shillings"), s); s = re.sub(r"(?<=[\d a-z] )(\d+)d\b(?! y)|(?<=['‘\x22“])(\d+)d\b", lambda m: (m[1] or m[2]) + (" penny" if (m[1] or m[2]) == "1" else " pence"), s)
    s = re.sub(r"(?<![’'\d])\b([1-9]\d?)s\b(?!\w)", lambda m: m[0] if m[1][-1] == "0" and re.search(r"\b(?:his|her|their|my|early|late|mid|middle)[ -]$", s[max(0, m.start() - 9):m.start()]) and not re.match(r"\. [a-z]", s[m.end():]) else m[1] + (" shilling" if m[1] == "1" else " shillings"), s); s = re.sub(r"\b(shillings?|pence|penny)\.(?= ?[a-z\d,;:(—-]|[,;:])", r"\1", s)
    s = re.sub(rf"\b([12]?\d|3[01]) {MONTH}\b", lambda m: ("" if re.search(r"\bthe $", s[max(0, m.start() - 4):m.start()]) else "the ") + f"{nth(int(m[1]))} of {m[2]}", s); s = re.sub(rf"\b{MONTH} ([12]?\d|3[01])(?=,? \d{{4}}\b)", lambda m: f"{m[1]} {nth(int(m[2]))}", s)
    s = re.sub(r"\b(1[0-9]\d0|20\d0)[’']?s\b", lambda m: decade(int(m[1])), s); s = re.sub(r"(?<![\d.,/:#])(1\d{3}|20\d\d)\b(?!,\d{3}|\.\d|[/:]\d)", lambda m: year(int(m[1])), s)
    return re.sub(r"\s+", " ", re.sub(r" ([.,;:])", r"\1", s)).strip()
CASES = {"Born in 1698 and died 28 February 1701.": "Born in sixteen ninety-eight and died the 28th of February seventeen oh one.", "the 1790s, the 1610s and 1800s": "the seventeen nineties, the sixteen tens and eighteen hundreds", "It came to £17 2s. 6d. After that": "It came to 17 pounds 2 shillings 6 pence. After that",
  "with 13s. 4d. for his pains": "with 13 shillings 4 pence for his pains", "each got $200 or $1,190.36.": "each got 200 dollars or 1,190 dollars and 36 cents.", "Edward IV and Henry VIII": "Edward the Fourth and Henry the Eighth", "President George H. W. Bush.": "President George H W Bush.", "used 40s. each": "used 40 shillings each",
  "in his 40s, and": "in his 40s, and", "1738-9": "seventeen thirty-eight to nine", "she married D. H. Ubben, a": "she married D H Ubben, a", "left her 20s. for when": "left her 20 shillings for when", "A. Lincoln": "A Lincoln", "Museum, 1913-2006.": "Museum, nineteen thirteen to two thousand six.", "his son James I. He": "his son James the First. He", "where I sitt": "where I sitt", "Class IV, the men": "Class four, the men", "on 7 March 1861": "on the 7th of March eighteen sixty-one", "in 2011 and 1900": "in twenty eleven and nineteen hundred",
  "1,803 people": "1,803 people", "a £40 estate": "a 40-pound estate", "Mr. Smith": "Mister Smith", "November 20, 1730": "November 20th, seventeen thirty", "a soft G. In 1762": "a soft G. In seventeen sixty-two", "about £10 or £12, and": "about 10 pounds or 12 pounds, and"}
if __name__ == "__main__":
    bad = [f"{a!r} -> {say(a)!r}, not {b!r}" for a, b in CASES.items() if say(a) != b]; print(*bad or [f"{len(CASES)} examples right"], sep="\n"); sys.exit(bool(bad))
