# NexaPay incident lookup: tag -> (class, attack, goal, X.800 service)
RULES = {
 "sniff":      ("Passive","Eavesdropping","Confidentiality","Data confidentiality"),
 "alter":      ("Active","Modification of messages","Integrity","Data integrity"),
 "fake_login": ("Active","Phishing / masquerade","Confidentiality, authenticity","Authentication"),
 "ransomware": ("Active","Ransomware (denial of service)","Availability","Availability"),
 "replay":     ("Active","Replay","Integrity, authenticity","Authentication, data integrity"),
 "snoop":      ("Passive","Insider unauthorised access","Confidentiality","Access control"),
}

def lookup(tags):
    hits = [(t,) + RULES[t] for t in tags if t in RULES]
    if not hits:
        return "UNKNOWN: send to analyst", hits
    if len(hits) > 1:
        return "AMBIGUOUS: check every candidate, analyst review", hits
    return "OK", hits

TESTS = [("I1",["sniff"]),("I2",["alter"]),("I3",["fake_login"]),
         ("I4",["ransomware"]),("I5",["replay"]),("I6",["snoop"]),
         ("I7 admin account reads many records at 2 a.m.",["snoop","fake_login"])]

for name, tags in TESTS:
    status, hits = lookup(tags)
    print(name, "->", status)
    for h in hits:
        print("   ", " | ".join(h[1:]))
