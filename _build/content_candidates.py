# -*- coding: utf-8 -*-
"""Candidate cases found in the weekly search, Nov 30 – Dec 7, 2026. NOT LIVE: imported nowhere on main.
To publish candidate N, move its dict into content_more.NEW (and its sources into S), then build and check.
Every figure below was read on the cited page itself on Dec 7, 2026."""
from content import S

S.update({
    "doj_apollomdx_142m": ("FBI \"Most Wanted Fraudster\" returned to Houston to face charges in $142M Medicare fraud scheme",
                           "U.S. Department of Justice", "Dec 4, 2026",
                           "https://www.justice.gov/opa/pr/fbi-most-wanted-fraudster-returned-houston-face-charges-142m-medicare-fraud-scheme"),
    "doj_karlstorz_53m": ("Medical device company to pay $53 million to resolve False Claims Act allegations relating to improper inducements",
                          "U.S. Attorney's Office, District of New Jersey", "Nov 30, 2026",
                          "https://www.justice.gov/usao-nj/pr/medical-device-company-pay-53-million-resolve-false-claims-act-allegations-relating"),
})

CANDIDATES = [
    # 1 ----------------------------------------------------------------------------------------------
    {
        "slug": "genetic-testing-lab-medicare-charged",
        "level": "federal", "place": "Medicare", "tier": "charged", "type": "hard",
        "fig": "$142", "scale": "million billed",
        "title": "Genetic tests nobody needed, and an owner who fled",
        "dek": "Prosecutors say a Houston-area lab billed Medicare about $142 million for genetic tests that weren't needed, bought with kickbacks and backed by fake doctors' orders. Medicare paid about $95 million. The owner cut off her ankle monitor and fled to Vietnam; she was brought back on Dec. 4, 2026.",
        "sort": 142e6,
        "receipt": [
            ("Claims sent to Medicare, Dec 2019–May 2022", "About $142M", "doj_apollomdx_142m"),
            ("Paid by Medicare on those claims", "About $95M", "doj_apollomdx_142m"),
            ("Years on the run after cutting off her ankle monitor", "Dec 2022 – Dec 2026", "doj_apollomdx_142m"),
        ],
        "redact": ("Convictions", "NONE YET"),
        "happened": [
            "Prosecutors say the owner of ApolloMDx, an independent lab in Harris County, Texas, and others billed Medicare for genetic testing that was medically unnecessary, paid for with kickbacks and bribes, and based on made-up doctors' orders.",
            "A separate indictment says that after her first arrest in June 2022 she had the data on seized devices wiped remotely.",
        ],
        "missed": [
            "Medicare paid about $95 million of the roughly $142 million billed before the scheme was stopped.",
            "Released with a GPS ankle monitor, she allegedly cut it off and flew to Vietnam on a private plane under a false identity. She was on the FBI's Most Wanted Fraudsters list and was returned to Houston on Dec. 4, 2026.",
        ],
        "sure": "These are charges. An indictment is merely an allegation. All defendants are presumed innocent until proven guilty beyond a reasonable doubt in a court of law.",
        "sources": ["doj_apollomdx_142m"],
    },
    # 2 ----------------------------------------------------------------------------------------------
    {
        "slug": "karl-storz-kickbacks-settlement",
        "level": "federal", "place": "Medicare and Medicaid", "tier": "settled", "type": "hard",
        "fig": "$53", "scale": "million settlement",
        "title": "Free equipment for hospitals, billed back to Medicare",
        "dek": "Karl Storz Endoscopy-America will pay $53 million to settle claims that it gave hospitals free or cut-price equipment, loans, meals and grants to win purchases paid partly by Medicare and Medicaid. Two former compliance employees brought the case.",
        "sort": 53e6,
        "receipt": [
            ("Total settlement", "$53M", "doj_karlstorz_53m"),
            ("Paid to the United States", "$46.35M", "doj_karlstorz_53m"),
            ("Paid to states for Medicaid claims", "$6.65M", "doj_karlstorz_53m"),
            ("Share for the two whistleblowers", "$8.75M", "doj_karlstorz_53m"),
        ],
        "redact": ("Finding of liability", "NONE"),
        "happened": [
            "The government says that from 2014 through 2019 the company ran \"Centers of Excellence\" at U.S. hospital systems that sometimes gave preferred customers free or deeply discounted equipment to drive purchases paid partly by Medicare and Medicaid.",
            "It also says the company used long no-cost equipment loans, meals, support for unrelated charitable efforts, and research grants to doctors to sway hospital buying.",
        ],
        "missed": [
            "It took two of the company's own compliance employees filing a whistleblower suit in 2020 to bring the case.",
        ],
        "sure": "A settlement, announced by the Justice Department. A settlement is not an admission: the claims are allegations only and there has been no determination of liability.",
        "sources": ["doj_karlstorz_53m"],
    },
]

# self-check: every receipt row cites a source that exists and is listed
for _c in CANDIDATES:
    for _row in _c["receipt"]:
        assert _row[2] in S and _row[2] in _c["sources"], (_c["slug"], _row)
