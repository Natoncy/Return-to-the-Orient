# chosen Karim lines: id -> (mood, pools)
SEL = [
    # greetings
    ("7026600", "Positve"),
    ("7026602", "Positve"),
    ("7026660", "Positve"),
    ("7026664", "Positve"),
    ("7026601", "Positve"),
    # trade menu
    ("7026663", "Positve"),
    ("7026661", "Positve"),
    # deal done
    ("7026634", "Positve"),
    ("7026633", "Positve"),
    ("7026674", "Positve"),
    # thanks
    ("7026730", "Positve"),
    ("7026731", "Positve"),
    ("7026732", "Positve"),
    # decline
    ("7026650", "Negative"),
    ("7026651", "Negative"),
    ("7026652", "Negative"),
    # idle chatter
    ("7026770", "Positve"),
    ("7026771", "Positve"),
    ("7050030", "Positve"),
    # quests
    ("7026720", "Neutral"),
    ("7026721", "Neutral"),
    ("7026722", "Neutral"),
    ("7026740", "Positve"),
    ("7026741", "Positve"),
    ("7026750", "Neutral"),
    ("7026751", "Neutral"),
    ("7026760", "Neutral"),
    ("7026761", "Neutral"),
    ("7026762", "Neutral"),
    # mutual benefit
    ("203781", "Positve"),
]
POOLS = [
    # name, ids
    ("Welcome", ["7026600", "7026602", "7026660", "7026664", "7026601"]),
    ("Discovered", ["7026600", "7026602"]),
    ("OpenTrade", ["7026663", "7026664", "7026661"]),
    ("TradeDone", ["7026634", "7026633", "7026674"]),
    ("Thanks", ["7026730", "7026731", "7026732"]),
    ("Decline", ["7026650", "7026651", "7026652"]),
    ("Idle", ["7026770", "7026771", "7050030", "7026601"]),
    ("QuestInvitation", ["7026720", "7026721", "7026722"]),
    ("QuestResolve", ["7026740", "7026741"]),
    ("QuestReminder", ["7026750", "7026751"]),
    ("QuestAborted", ["7026760", "7026761", "7026762"]),
    ("Agreement", ["203781"]),
]
# trigger -> {inherited index: pool name}
TRIGGERS = {
    "ClickKontor": {0: "Welcome", 1: "Welcome"},
    "ParticipantDiscovered": {0: "Discovered"},
    "OpenActiveTradeMenu": {0: "OpenTrade"},
    "ActiveTradeConfirmation": {0: "TradeDone"},
    "MenuIdleMessage": {0: "Idle"},
    "DiplomacyOfferGiftAccepted": {1: "Thanks"},
    "DiplomacyAcceptFlatter": {0: "Thanks"},
    "DiplomacyOfferTraderightsAccepted": {0: "Agreement"},
    "DiplomacyOfferRejected": {0: "Decline"},
    "DiplomacyOfferGiftRejected": {0: "Decline"},
    "DiplomacyAskForQuestRejected": {0: "Decline"},
    "DiplomacyRequestSupportFleetRejected": {0: "Decline"},
    "NoQuestAvailable": {0: "Decline"},
    "QuestInvitation": {0: "QuestInvitation"},
    "QuestSuccessful": {0: "Thanks"},
    "QuestResolveConfirmation": {0: "QuestResolve"},
    "QuestReminder": {0: "QuestReminder"},
    "QuestAborted": {0: "QuestAborted"},
    "QuestFailed": {0: "QuestAborted"},
}
LANGS = [("en_us", "eng"), ("de_de", "ger"), ("fr_fr", "fra"), ("ru_ru", "rus")]
