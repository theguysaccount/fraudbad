# -*- coding: utf-8 -*-
"""Candidate cases found in the weekly run of 2026-12-21. NOT LIVE: imported nowhere on main.
Jack approves each one ("publish N") before it moves into content_more.py.
Same rule as the rest of the site: every number has a source id in S, or it does not ship."""
from content import S

S.update({
    "gao_subs27": ("GAO-27-109418: Navy submarine construction programs, persistent challenges hinder progress", "U.S. Government Accountability Office", "Dec 21, 2026", "https://www.gao.gov/products/gao-27-109418"),
    "doj_taxshelter": ("Texas promoter and Texas return preparer plead guilty to operating an illegal tax shelter", "U.S. Department of Justice", "Dec 14, 2026", "https://www.justice.gov/opa/pr/texas-promoter-and-texas-return-preparer-plead-guilty-operating-illegal-tax-shelter"),
    "doj_wound56": ("Nevada man charged in $56M Medicare wound care fraud scheme", "U.S. Department of Justice", "Dec 16, 2026", "https://www.justice.gov/opa/pr/nevada-man-charged-56m-medicare-wound-care-fraud-scheme"),
    "gao_crop27": ("GAO-27-108614: USDA needs to better address risks in livestock and crop programs", "U.S. Government Accountability Office", "Dec 14, 2026", "https://files.gao.gov/reports/GAO-27-108614/index.html"),
    # Same id and entry as content_more.py on main; repeated so this file stands alone.
    "pa_data": ("FY2026 improper payments dataset: every program's results, root causes, recoveries and compliance (FY2004–FY2026)", "PaymentAccuracy.gov (OMB and CFO Council); totals summed by FraudBad", "Dec 21, 2026", "https://paymentaccuracy.gov/assets/files/FY2026_Dataset.xlsx"),
})

CANDIDATES = [
    # 1 ---------------------------------------------------------------------------------------
    {
        "slug": "columbia-submarine-overrun",
        "level": "federal", "place": "U.S. Navy", "tier": "overrun", "type": "soft",
        "fig": "$11.7", "scale": "billion cost increase",
        "title": "The Navy's top submarine program costs $11.7 billion more and is running late",
        "dek": "GAO says the Columbia class submarine program's acquisition costs rose $11.7 billion, and the first boat was 18 months or more behind its contracted delivery date.",
        "sort": 11.7e9,
        "receipt": [
            ("Increase in Columbia class acquisition costs", "$11.7B", "gao_subs27"),
            ("First Columbia boat, behind contracted delivery", "18 months or more", "gao_subs27"),
            ("First 10 boats of the newest Virginia class group, average slip", "3 years", "gao_subs27"),
            ("GAO recommendations on both programs since 2024", "16", "gao_subs27"),
        ],
        "redact": ("Full scope of supplier investment needed", "NOT IDENTIFIED"),
        "happened": [
            "The Columbia class is the Defense Department's top acquisition priority. It will carry the sea-based part of the U.S. nuclear force and replace a retiring submarine.",
            "GAO reported in December 2026 that acquisition costs had increased by $11.7 billion. Based on program estimates as of July 2025, the lead boat was 18 months or more behind its contracted delivery date.",
            "The Virginia class attack submarine is late too. Delivery of the first 10 boats in its most recent group has slipped by an average of 3 years, and costs have climbed.",
        ],
        "missed": [
            "GAO says the Defense Department has invested billions of dollars since 2018 to expand submarine suppliers, but hasn't identified the full scope of investment needed or taken key steps to improve oversight of it.",
            "GAO says steps the Defense Department and the Navy have taken so far have not improved performance trends.",
        ],
        "sure": "Measured by GAO from Navy program data. The delay is based on July 2025 estimates. Cost growth isn't fraud; it's money beyond what was planned.",
        "sources": ["gao_subs27"],
    },
    # 2 ---------------------------------------------------------------------------------------
    {
        "slug": "sham-trust-tax-shelter",
        "level": "federal", "place": "IRS (Northern District of Texas)", "tier": "confirmed", "type": "hard",
        "fig": "$200", "scale": "million in lost taxes",
        "title": "Sham trusts hid $1.5 billion in income from the IRS",
        "dek": "A promoter and a tax preparer in Texas pleaded guilty to conspiring to run a tax shelter that cost the government an estimated $200 million or more.",
        "sort": 200e6,
        "receipt": [
            ("Estimated tax loss to the United States", "Over $200M", "doj_taxshelter"),
            ("Income sheltered", "Over $1.5B", "doj_taxshelter"),
            ("Fees to the promoter", "Over $8M", "doj_taxshelter"),
            ("Price clients often paid for the shelter", "Over $100,000", "doj_taxshelter"),
            ("Guilty pleas", "2", "doj_taxshelter"),
        ],
        "redact": ("Sentences", "SET FOR APRIL 1, 2027"),
        "happened": [
            "Duncan MacDonald, the promoter, and Thomas Weickgenant, a tax return preparer, told clients they could assign their income to trusts and put off paying tax forever while still controlling the money. The trusts were shams.",
            "They encouraged some clients to backdate trusts and file amended returns claiming refunds for earlier years. Weickgenant filed false returns for clients.",
            "MacDonald also evaded tax on the millions he took in fees and lied to federal investigators.",
        ],
        "missed": [
            "When the IRS tried to audit some clients, Weickgenant told them not to speak with the agency. He encouraged at least one not to comply with a court order enforcing an IRS summons.",
        ],
        "sure": "Admitted in guilty pleas. Both men pleaded guilty to conspiring to defraud the United States; Weickgenant also to impeding the tax laws, MacDonald also to making transactions with money from a crime. The tax loss is the government's estimate. Neither has been sentenced.",
        "sources": ["doj_taxshelter"],
    },
    # 3 ---------------------------------------------------------------------------------------
    {
        "slug": "wound-graft-medicare-charged",
        "level": "federal", "place": "Medicare (Northern District of Illinois)", "tier": "charged", "type": "hard",
        "fig": "$39", "scale": "million paid",
        "title": "Medicare paid $39 million for wound grafts prosecutors say were never applied or were applied by impostors",
        "dek": "A Nevada man is charged with billing Medicare over $56 million for wound grafts in the months before Medicare cut what it pays for them.",
        "sort": 39e6,
        "receipt": [
            ("Billed to Medicare", "Over $56M", "doj_wound56"),
            ("Paid by Medicare", "Over $39M", "doj_wound56"),
            ("Health care fraud counts", "9", "doj_wound56"),
            ("Conspiracy counts", "2", "doj_wound56"),
            ("People charged in this indictment", "1", "doj_wound56"),
        ],
        "redact": ("Convicted", "NONE YET"),
        "happened": [
            "A federal grand jury in the Northern District of Illinois indicted a Las Vegas man tied to a Chicago-area medical practice. Prosecutors say claims were filed for costly amniotic wound grafts that were never applied, or were applied by people posing as medical professionals.",
            "Prosecutors say the scheme paid kickbacks for patients' health information and used it to target the most vulnerable, including people with Alzheimer's and other dementia.",
        ],
        "missed": [
            "Medicare sharply cut its payment rates for these grafts on January 1, 2026. Prosecutors say the scheme ran in the months before the cut, and that claims were backdated so the work looked like it was done before it.",
        ],
        "sure": "These are charges. The person charged is presumed innocent until proven guilty in court. The dollar figures are the government's allegations.",
        "sources": ["doj_wound56"],
    },
    # 4 ---------------------------------------------------------------------------------------
    {
        "slug": "crop-insurance-improper-payments",
        "level": "federal", "place": "Department of Agriculture", "tier": "noproof", "type": "soft",
        "fig": "$1.16", "scale": "billion paid wrong",
        "title": "Crop insurance errors hit $1.16 billion, and USDA hasn't fully checked for fraud",
        "dek": "USDA's improper-payment estimate for federal crop insurance rose from $168 million in fiscal 2021 to $1.16 billion in fiscal 2026. GAO says USDA has not done a comprehensive fraud risk assessment of the program.",
        "sort": 1161.58e6,
        "receipt": [
            ("Improper payments, FY2021", "$168M (1.41%)", "gao_crop27"),
            ("Improper payments, FY2024", "$579M (2.43%)", "gao_crop27"),
            ("Improper payments, FY2025", "$755M (3.29%)", "gao_crop27"),
            ("Improper payments, FY2026", "$1.16B (5.61%)", "pa_data"),
            ("Overpayments within the FY2026 figure", "$890M", "pa_data"),
            ("Comprehensive fraud risk assessment", "Not done", "gao_crop27"),
        ],
        "redact": ("How much of it is fraud", "NOT MEASURED"),
        "happened": [
            "The federal crop insurance program pays farmers for losses. Each year USDA reviews a sample of policies and estimates how much was paid improperly.",
            "The estimate has gone up in every year since fiscal 2021. The error rate rose from 1.41% to 5.61%, with one small dip in fiscal 2024.",
        ],
        "missed": [
            "GAO reported in December 2026 that USDA hasn't done a comprehensive fraud risk assessment of crop insurance. USDA officials told GAO they had assessed fraud risks; GAO found the documents they provided weren't a comprehensive assessment.",
            "GAO also found USDA's sampling doesn't line up with the program's risks, which raises the risk that the estimates are too low. USDA agreed with GAO's recommendations.",
        ],
        "sure": "USDA's own estimates: fiscal 2021–2025 as published by GAO, fiscal 2026 from the government's official dataset. Improper payments include errors and missing paperwork, not only fraud.",
        "sources": ["gao_crop27", "pa_data"],
    },
]

for _c in CANDIDATES:
    for _row in _c["receipt"]:
        assert _row[2] in S and _row[2] in _c["sources"], (_c["slug"], _row)
