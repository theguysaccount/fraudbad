# -*- coding: utf-8 -*-
"""Candidate cases found in the weekly search, Nov 23–30, 2026. NOT LIVE: imported nowhere on main.
To publish candidate N, move its dict into content_more.NEW (and its sources into S), then build and check.
Every figure below was read on the cited page itself on Nov 30, 2026."""
from content import S

S.update({
    "doj_covidtax_600m": ("New York father and son plead guilty in $600M Covid tax fraud scheme", "U.S. Department of Justice", "Nov 24, 2026",
                          "https://www.justice.gov/opa/pr/new-york-father-and-son-plead-guilty-600m-covid-tax-fraud-scheme"),
    "doj_queens_pharm": ("Four family members, including two Chinese nationals, charged in $55M Medicare and Medicaid pharmacy fraud scheme", "U.S. Department of Justice", "Nov 24, 2026",
                         "https://www.justice.gov/opa/pr/four-family-members-including-two-chinese-nationals-charged-55m-medicare-and-medicaid"),
})

CANDIDATES = [
    # 1 ----------------------------------------------------------------------------------------------
    {
        "slug": "covid-tax-credit-returns-600m",
        "level": "federal", "place": "Internal Revenue Service", "tier": "confirmed", "type": "hard",
        "fig": "$600", "scale": "million in credits sought",
        "title": "8,000 fake tax returns for pandemic credits",
        "dek": "A New York tax-prep shop filed more than 8,000 false returns seeking over $600 million in pandemic tax credits. The IRS paid out about $46 million. The two men who ran it have pleaded guilty.",
        "sort": 600e6,
        "receipt": [
            ("Pandemic tax credits sought", "More than $600M", "doj_covidtax_600m"),
            ("False employment tax returns filed", "More than 8,000", "doj_covidtax_600m"),
            ("Paid out by the IRS", "About $46M", "doj_covidtax_600m"),
            ("Restitution the two men agreed to pay the IRS", "$46.76M", "doj_covidtax_600m"),
            ("Forfeiture agreed by Keith Williams", "$4.85M", "doj_covidtax_600m"),
        ],
        "redact": ("Keith Williams's sentence", "NOT YET SET"),
        "happened": [
            "Keith Williams ran Credit Reset, a business in New York that called itself a credit-repair company. He, Jamari Lewis and others there worked as tax preparers.",
            "They filed more than 8,000 false employment tax returns claiming the Employee Retention Credit and the pandemic sick and family leave credits. Returns claimed credits bigger than the wages reported, counted the same wages twice, or claimed two credits on the same pay.",
            "They made money from the Treasury refund checks and from client fees, and paid recruiters a cut of the checks.",
        ],
        "missed": [
            "Of the more than $600 million claimed, the IRS paid about $46 million before the case was brought.",
            "Williams pleaded guilty on Nov. 24, 2026, to conspiracy to defraud the United States and wire fraud. Lewis pleaded guilty to wire fraud on Nov. 19. Two others pleaded guilty earlier; one was sentenced to 36 months.",
        ],
        "sure": "Guilty pleas, announced by the Justice Department. The $600 million is what was claimed; the amount actually paid was about $46 million.",
        "sources": ["doj_covidtax_600m"],
    },
    # 2 ----------------------------------------------------------------------------------------------
    {
        "slug": "queens-pharmacies-medicaid-charged",
        "level": "federal", "place": "Medicare and New York Medicaid", "tier": "charged", "type": "hard",
        "fig": "$55", "scale": "million paid",
        "title": "Pain patches nobody needed, paid for with gift cards",
        "dek": "Prosecutors say a family running pharmacies in Queens collected more than $55 million from Medicare and Medicaid for prescriptions patients didn't need, paying them in cash and supermarket gift certificates to fill them.",
        "sort": 55e6,
        "receipt": [
            ("Paid to the pharmacies, Sep 2020–Mar 2026", "More than $55M", "doj_queens_pharm"),
            ("Assets seized so far", "About $12.4M", "doj_queens_pharm"),
            ("Real property listed for forfeiture", "$6.7M", "doj_queens_pharm"),
            ("People charged", "4", "doj_queens_pharm"),
        ],
        "redact": ("Convictions", "NONE YET"),
        "happened": [
            "Prosecutors say the pharmacies billed Medicare, Medicare Advantage, Medicaid and Medicaid managed-care plans for medically unnecessary prescriptions such as topical creams and pain patches.",
            "They say patients were paid in cash and supermarket gift certificates to fill the prescriptions, and the money was moved through shell companies.",
        ],
        "missed": [
            "Prosecutors say the real owners were hidden behind straw owners and falsified documents.",
            "A federal grand jury in Brooklyn returned the indictment on Nov. 20, 2026.",
        ],
        "sure": "These are charges. An indictment is merely an allegation. All defendants are presumed innocent until proven guilty beyond a reasonable doubt in a court of law.",
        "sources": ["doj_queens_pharm"],
    },
]

# self-check: every receipt row cites a source that exists and is listed
for _c in CANDIDATES:
    for _row in _c["receipt"]:
        assert _row[2] in S and _row[2] in _c["sources"], (_c["slug"], _row)
