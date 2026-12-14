# -*- coding: utf-8 -*-
"""Candidate cases found in the weekly run of 2026-12-14. NOT LIVE: imported nowhere on main.
Jack approves each one ("publish N") before it moves into content_more.py.
Same rule as the rest of the site: every number has a source id in S, or it does not ship."""
from content import S

S.update({
    "doj_harry": ("Telemedicine company owner convicted of $784M Medicare fraud for durable medicine equipment scheme", "U.S. Department of Justice", "Dec 10, 2026", "https://www.justice.gov/opa/pr/telemedicine-company-owner-convicted-784m-medicare-fraud-durable-medicine-equipment-scheme"),
    "oig_aca730": ("31 foreign nationals, including illegal aliens, indicted in $730M ACA enrollment fraud scheme", "HHS Office of Inspector General (repost of the Justice Department announcement)", "Dec 7, 2026", "https://oig.hhs.gov/fraud/enforcement/31-foreign-nationals-including-illegal-aliens-indicted-in-730m-aca-enrollment-fraud-scheme/"),
    "beckers_aca730": ("'Sprawling and complex': 31 foreign nationals indicted in $730M ACA fraud scheme", "Becker's Payer Issues", "Dec 8, 2026", "https://www.beckerspayer.com/payer/aca/sprawling-and-complex-31-foreign-nationals-indicted-in-730m-aca-fraud-scheme/"),
    "kctv_aca730": ("Wigs, makeup, racehorses: Kansas City indictment details alleged health insurance fraud scheme", "KCTV5 (Associated Press)", "Dec 7, 2026", "https://www.kctv5.com/2026/12/07/wigs-makeup-racehorses-kansas-city-indictment-details-alleged-health-insurance-fraud-scheme/?outputType=amp"),
})

CANDIDATES = [
    # 1 ---------------------------------------------------------------------------------------
    {
        "slug": "telemedicine-brace-kickbacks-784m",
        "level": "federal", "place": "Medicare (New Jersey federal court)", "tier": "confirmed", "type": "hard",
        "fig": "$247", "scale": "million",
        "title": "Medicare paid $247 million on $784 million in brace orders bought with kickbacks",
        "dek": "A jury convicted a telemedicine company owner who took bribes from brace suppliers, pharmacies and telemarketers in exchange for doctors' orders Medicare then paid.",
        "sort": 247e6,
        "receipt": [
            ("Billed to Medicare", "Over $784M", "doj_harry"),
            ("Paid by Medicare", "Over $247M", "doj_harry"),
            ("Revenue the owner claimed came from patient fees", "About $10M a year", "doj_harry"),
            ("Counts he was convicted on", "7", "doj_harry"),
            ("Verdict", "Jury, Dec 2026", "doj_harry"),
        ],
        "redact": ("Sentence", "SET FOR APRIL 22"),
        "happened": [
            "Creaghan Harry, a Florida man, owned telemedicine companies that sold doctors' orders. Brace suppliers, pharmacies and telemarketers paid his companies kickbacks and bribes for each order, and his companies paid doctors to sign orders for braces patients didn't need.",
            "Telemarketers in the Philippines and other countries pressured Medicare patients to accept the braces. Patients got three devices on average and sometimes a dozen. One got a knee brace for a leg that had been amputated.",
            "To hide the money, suppliers paid shell companies opened in the names of straw owners, and Harry moved it to his telemedicine companies. He told investors and doctors the companies earned about $10 million a year from patient fees.",
        ],
        "missed": [
            "The kickbacks went through shell companies in straw owners' names, so the money didn't look like it came from the suppliers whose claims Medicare was paying.",
        ],
        "sure": "Proven in court: a federal jury convicted him of health care fraud conspiracy, kickback conspiracy, four kickback counts and money laundering conspiracy. He has not been sentenced yet.",
        "sources": ["doj_harry"],
    },
    # 2 ---------------------------------------------------------------------------------------
    {
        "slug": "aca-fake-enrollees-730m",
        "level": "federal", "place": "ACA marketplace (Missouri federal court)", "tier": "charged", "type": "hard",
        "fig": "$730", "scale": "million",
        "title": "$730 million in ACA premiums for enrollees who mostly didn't exist",
        "dek": "Prosecutors say 31 people used stolen identities to get 333 Missouri broker licenses, then signed up hundreds of thousands of mostly fictitious people for fully subsidized ACA plans.",
        "sort": 730e6,
        "receipt": [
            ("Premiums the Treasury paid on the policies", "About $730M", "beckers_aca730"),
            ("Cost if the policies had run their full terms", "About $1.69B", "beckers_aca730"),
            ("Commissions collected from insurers", "At least $9M", "beckers_aca730"),
            ("People enrolled, most not real", "At least 536,000", "beckers_aca730"),
            ("Marketplace policies", "More than 144,000", "beckers_aca730"),
            ("Broker licenses obtained with other people's identities", "About 333", "kctv_aca730"),
            ("People charged / counts", "31 / 92", "kctv_aca730"),
        ],
        "redact": ("Convicted", "NONE YET"),
        "happened": [
            "A federal grand jury in Kansas City indicted 31 people. Prosecutors say they used other people's identities to get about 333 Missouri health insurance broker licenses; some allegedly wore disguises to sit the licensing exam.",
            "Prosecutors say they then used those licenses to sign up at least 536,000 people, most of them not real, in more than 144,000 ACA marketplace plans. In most or all cases the federal government paid the full premium. Insurers paid the brokers a commission per enrollee per month.",
            "The government is seeking to seize bank accounts, crypto wallets, vehicles, five properties and seven thoroughbred racehorses.",
        ],
        "missed": [
            "Missouri issued about 333 broker licenses in other people's names, prosecutors say, and the enrollments ran until a 15-month FBI investigation.",
        ],
        "sure": "These are charges. Everyone charged is presumed innocent until proven guilty in court. The dollar figures are the government's allegations.",
        "sources": ["oig_aca730", "beckers_aca730", "kctv_aca730"],
    },
]
