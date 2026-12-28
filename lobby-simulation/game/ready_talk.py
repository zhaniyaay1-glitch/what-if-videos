"""Free talk without a paid AI: understands what the student means and picks a ready, recorded answer.

It looks for word beginnings (Kazakh words change at the end), so small mistakes of the speech recognition do little harm.
Every meaning moves the guest's mood; good, concrete help calms him, excuses make him angrier.
"""
import re

PLAIN = str.maketrans("қғңөұүіәһёй", "кгноууиахеи")


def plain(t):
    return re.sub(r"\s+", " ", re.sub(r"[^\w ]", " ", t.lower().translate(PLAIN))).strip()


# meaning -> word beginnings; "a+b" means both words must be there. Written in normal Kazakh, compared in the plain form
WORDS = dict(
    rude="ақымақ есуас жынды кет+мұннан кетіңіз кетсеңіз+кет жап+аузы аузыңызды маған+бәрібір маған+бәрі+бір өзіңіз+кінәл сіз+кінәл сізге+кінә сіздің+кінә отстань дурак",
    calmdown="тынышталы сабыр дауыс+көтер айқай ұрыспа ашулан успокой",
    ours="біздің+қате біздің+кінә менің+қате біз+кінәл қателест біздің+тарап",
    blame="кінәм+емес кінәлі+емес кінәміз+емес мен+емес біз+емес тазалау+кінә тазалау+кешік тазалаушы қызметкерлер+кінә менің+шаруам менің+жұмысым+емес қатысым+жоқ",
    discount="жеңілдік жеңілдет тегін ақшаңыз қайтарамыз қайтарып+бер+ақша өтемақы бонус төлемейсіз скидк бесплатн",
    manager="менеджер мэнеджер басшы әкімші директор администратор",
    otherroom="басқа+бөлме басқа+нөмір бос+бөлме бос+нөмір люкс другой+номер",
    drink="шай кофе кофи сусын су+ішесіз су+берей су+әкел тамақ кешкі+ас ас+ішіп мейрамхана дәмхана асхана чай",
    internet="wi вай+фай вайфай интернет ноутбук құжат жұмыс+істе компьютер",
    place="үстел тыныш+жер тыныш+орын ыңғайлы+жер ыңғайлы+орын кресло креслода диван дәліз лобби лаундж отыра+тұр отырып+күт отырыңыз отыр+күт жайғас демал кабинет зал+отыр",
    time="минут жарты+сағат бір+сағат сағаттан+кейін сағатта сағат+он қазір+дайын жиырма он+бес отыз тоғызда онда+дайын",
    apology="кешір ғафу ғапу кешірім өкініш+дайын извин прост",
    empathy="түсінем түсініп түсінікті түсінемін шарша орныңыз+бол қиын+екен ұзақ+жол жол+жүр уақытыңыз маңызды+екен сезімі понима",
    solve="тексер шешем шешіп шешеміз көмектес хабарлас хабарласып анықта сұрап+бер сұрайын реттейм қадағала айтып+жібер жылдамдат тездет асықтыр қазір+барып помог",
    thanks="рахмет+күт рахмет+шыдам күткеніңіз+рахмет шыдамдылығыңыз+рахмет рахмет алғыс",
    wait="күте күтіңіз күтіп күтесіз аздап+шыда шыдаңыз подожд",
    refuse="мүмкін+емес алмаймын алмаймыз ештеңе+істе ештеңе көмектесе+алма болмайды қолымнан+келме білмеймін білмейм амал+жоқ жоқ+бөлме",
    question="не+керек не+қалай қалай+көмек қандай+көмек не+қалайсыз қандай+бөлме атыңыз қай+уақыт қайда+жұмыс не+ұсын не+болды",
    greet="сәлем сәлеметсіз қайырлы+кеш қош+келдіңіз армысыз здравств",
)
WORDS = {k: [[plain(w) for w in x.split("+")] for x in v.split()] for k, v in WORDS.items()}

# meaning -> how the mood moves, and the answers: (who, recording); later answers are used when the first was already said
SAY = dict(
    rude=(1.6, [("arman", "f16"), ("arman", "f12")]),
    calmdown=(.9, [("arman", "r2c"), ("arman", "f12")]),
    ours=(-1., [("arman", "r2a"), ("arman", "f2")]),
    blame=(.9, [("arman", "r1c"), ("arman", "f11")]),
    discount=(-1., [("arman", "f7"), ("arman", "f19")]),
    manager=(-.8, [("arman", "f8"), ("arman", "f22")]),
    otherroom=(-.3, [("arman", "f10"), ("arman", "f21")]),
    drink=(-.8, [("arman", "f5"), ("arman", "f19")]),
    internet=(-.8, [("arman", "f6"), ("arman", "f4")]),
    place=(-.9, [("arman", "f4"), ("arman", "f19")]),
    time=(-.5, [("arman", "f9"), ("arman", "f19")]),
    apology=(-.7, [("arman", "r1a"), ("arman", "f2")]),
    empathy=(-.6, [("arman", "f3"), ("arman", "f2")]),
    solve=(-.4, [("arman", "f22"), ("arman", "r2b")]),
    thanks=(-.4, [("arman", "f19"), ("arman", "f22")]),
    wait=(.4, [("arman", "r1b"), ("arman", "f13")]),
    refuse=(.8, [("arman", "f14"), ("arman", "f15")]),
    question=(-.2, [("arman", "f18"), ("arman", "f6")]),
    greet=(0., [("arman", "f1")]),
    silence=(.5, [("arman", "f17"), ("arman", "f13")]),
    other=(.1, [("arman", "f20"), ("arman", "f21"), ("arman", "f18")]),
)
ORDER = list(WORDS)  # the first meaning found in this order gives the answer, all of them move the mood
GOOD = {"ours", "discount", "manager", "drink", "internet", "place", "time", "apology", "empathy", "solve"}
DANA = dict(otherroom="g1", time="g2", place="g3", internet="g3", manager="g4", drink="g5", apology="g6", other="g6", solve="g6", question="g2")


def meanings(said):
    words = plain(said).split()
    if not words:
        return ["silence"]
    has = lambda p: any(w.startswith(p) for w in words)
    m = [k for k in ORDER if any(all(has(p) for p in alt) for alt in WORDS[k])]
    if "ours" in m:  # "our mistake" is not an excuse
        m = [k for k in m if k not in ("blame", "rude")]
    if "blame" in m or "calmdown" in m:
        m = [k for k in m if k not in ("rude", "solve")]
    if GOOD & set(m):  # "please wait" next to real help is polite, not empty
        m = [k for k in m if k not in ("wait", "greet") and not (k == "refuse" and len(GOOD & set(m)) > 1)]
    return m or ["other"]


class Guest:
    def __init__(self):
        self.mood, self.turns, self.used, self.bad = 1.2, 0, set(), 0

    def answer(self, said):
        self.turns += 1
        m = meanings(said)
        step = sum(SAY[k][0] for k in m if k in GOOD) if GOOD & set(m) else 0
        step = max(-1.5, step) + sum(SAY[k][0] for k in m if k not in GOOD)
        self.mood = max(-2.5, min(3.4, self.mood + step))
        self.bad = self.bad + 1 if step > .3 else 0
        words = plain(said).split()
        to_dana = any(w.startswith("дана") for w in words)
        out = lambda who, k, end=False: dict(who=who, line=k, mood="calm" if self.mood < -.3 else "angry" if self.mood > 1.6 else "tense", finished=end, meaning="+".join(m))
        if to_dana and not self.used & {"dana" + m[0]} and m[0] in DANA:
            self.used.add("dana" + m[0])
            return out("dana", DANA[m[0]])
        if self.mood <= -1.3 and self.turns >= 3:
            return out("arman", "e_calm", True)
        if (self.mood >= 3 and self.turns >= 3) or self.bad >= 4:
            return out("arman", "e_angry", True)
        if self.turns >= 12:
            return out("arman", "f23" if self.mood < 1 else "e_angry", True)
        if "otherroom" in m and "dana" not in self.used:  # a promise that the hotel cannot keep: Dana corrects it
            self.used.add("dana")
            return out("dana", "g1")
        for k in m + ["other"]:
            for who, line in SAY[k][1]:
                if line not in self.used:
                    self.used.add(line)
                    return out(who, line)
        self.used -= {"f20", "f21", "f18", "f22", "f13"}
        return out("arman", "f21" if self.mood > .5 else "f19")
