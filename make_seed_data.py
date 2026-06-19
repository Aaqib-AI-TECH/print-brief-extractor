"""Write the seed evaluation dataset to disk.

This ships 26 hand-authored synthetic briefs with verified ground truth so the
pipeline can be evaluated immediately, with no API calls needed to get started.
Run generate_data.py if you want to expand the set with LLM-generated briefs.

Usage:
    python make_seed_data.py
"""

from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path("data")
BRIEFS_DIR = DATA_DIR / "briefs"

# Each entry: (id, brief_text, ground_truth_fields)
# colour: "full colour" is recorded as CMYK by domain convention.
SEED = [
    ("b01",
     "Hi, we need 500 business cards for our new sales hire. Double sided, full colour, "
     "350gsm silk with a matt laminate finish. Standard size 85x55mm. Need them by Friday "
     "27th June, we'll collect from the shop. Cheers, Dave - dave@brightspark.co.uk",
     dict(job_type="business_cards", product="double-sided business cards", quantity=500,
          size="85x55mm", paper_stock="silk", gsm=350, finish="matt lamination",
          colour_mode="CMYK", deadline="Friday 27th June", delivery="collection",
          contact="dave@brightspark.co.uk")),

    ("b02",
     "Looking for 2500 A5 flyers, single sided, 170gsm gloss. CMYK. For a festival promo. "
     "Deliver to our office by 10th July please. Contact: Priya 07700 900123",
     dict(job_type="flyers", product="A5 flyers single sided", quantity=2500, size="A5",
          paper_stock="gloss", gsm=170, finish=None, colour_mode="CMYK", deadline="10th July",
          delivery="delivery", contact="Priya 07700 900123")),

    ("b03",
     "Need a quote for 1000 A4 brochures, 8 pages, folded to A5. 150gsm silk inside, 250gsm "
     "cover with soft touch lamination. Full colour throughout. Deadline end of month. Courier "
     "delivery to Belfast. Contact Sarah at sarah.m@designhive.com",
     dict(job_type="brochure", product="8-page A4 brochure folded to A5", quantity=1000,
          size="A4", paper_stock="silk", gsm=150, finish="soft touch lamination",
          colour_mode="CMYK", deadline="end of month", delivery="courier",
          contact="sarah.m@designhive.com")),

    ("b04",
     "Hiya, after a 3m x 1m PVC banner for an outdoor event, full colour, with eyelets. Need "
     "it by next Wednesday, will collect. John 07800 123456",
     dict(job_type="banner", product="PVC banner with eyelets", quantity=1, size="3m x 1m",
          paper_stock="PVC", gsm=None, finish="eyelets", colour_mode="CMYK",
          deadline="next Wednesday", delivery="collection", contact="John 07800 123456")),

    ("b05",
     "250 business cards, black and white, 300gsm uncoated. Asap. Mark",
     dict(job_type="business_cards", product="business cards", quantity=250, size=None,
          paper_stock="uncoated", gsm=300, finish=None, colour_mode="Black and White",
          deadline="asap", delivery=None, contact="Mark")),

    ("b06",
     "We'd like 5000 DL flyers, double sided, 130gsm gloss, printed in Pantone 485 C (our brand "
     "red) plus black. Spot UV on the front. Delivery to two addresses, split 50/50. By 3rd "
     "August. Email: print@redrocket.io",
     dict(job_type="flyers", product="DL flyers double sided", quantity=5000, size="DL",
          paper_stock="gloss", gsm=130, finish="spot UV", colour_mode="Pantone",
          deadline="3rd August", delivery="delivery to two addresses",
          contact="print@redrocket.io")),

    ("b07",
     "Quote needed: 250 copies, 16pp saddle stitched brochure, A4 portrait, 170gsm silk text, "
     "300gsm gloss cover, gloss lamination both sides of cover. CMYK. We need a proof first. "
     "Ready for collection by 18 July. Tom - tom@apexmarketing.com",
     dict(job_type="brochure", product="16-page saddle stitched A4 brochure", quantity=250,
          size="A4", paper_stock="silk", gsm=170, finish="gloss lamination", colour_mode="CMYK",
          deadline="18 July", delivery="collection", contact="tom@apexmarketing.com")),

    ("b08",
     "Need a roller banner / pull up banner, 850mm x 2m, full colour, premium cassette. One "
     "off. Collect tomorrow if possible. Lisa 02890 123456",
     dict(job_type="banner", product="roller banner / pull up banner", quantity=1,
          size="850mm x 2m", paper_stock=None, gsm=None, finish="premium cassette",
          colour_mode="CMYK", deadline="tomorrow", delivery="collection",
          contact="Lisa 02890 123456")),

    ("b09",
     "Hi there. 1000 business cards, double sided, 400gsm with rounded corners and matt "
     "lamination. Standard size. Full colour both sides. Need before our trade show on 5th "
     "September. Post to us. Regards, Aisha (aisha@nova-tech.co.uk)",
     dict(job_type="business_cards", product="double-sided business cards with rounded corners",
          quantity=1000, size="standard", paper_stock=None, gsm=400, finish="matt lamination",
          colour_mode="CMYK", deadline="5th September", delivery="post",
          contact="aisha@nova-tech.co.uk")),

    ("b10",
     "Order: 10,000 leaflets, A6, single sided, 250gsm silk, matt lam. CMYK. Standard delivery "
     "fine. Need by mid August. Contact Greg on greg@flyerfast.com",
     dict(job_type="flyers", product="A6 leaflets single sided", quantity=10000, size="A6",
          paper_stock="silk", gsm=250, finish="matt lamination", colour_mode="CMYK",
          deadline="mid August", delivery="standard delivery", contact="greg@flyerfast.com")),

    ("b11",
     "Can you print 500 tri-fold leaflets / brochures, A4 folded to DL, 170gsm gloss, full "
     "colour both sides, gloss lamination. Deliver to our Lisburn office by 22 July. Niamh "
     "07911 223344",
     dict(job_type="brochure", product="tri-fold A4 to DL brochure", quantity=500, size="A4",
          paper_stock="gloss", gsm=170, finish="gloss lamination", colour_mode="CMYK",
          deadline="22 July", delivery="delivery", contact="Niamh 07911 223344")),

    ("b12",
     "After a large mesh banner for scaffolding, 6m x 3m, full colour, hemmed edges and eyelets "
     "every 50cm. One needed. Courier to site. Deadline 30 July. Contact: site manager Paddy "
     "07000 111222",
     dict(job_type="banner", product="mesh banner", quantity=1, size="6m x 3m",
          paper_stock="mesh", gsm=None, finish="hemmed edges and eyelets", colour_mode="CMYK",
          deadline="30 July", delivery="courier", contact="Paddy 07000 111222")),

    ("b13",
     "500 lux business cards, 700gsm, double sided, spot UV on logo, soft touch matt lam. Full "
     "colour. Standard 85x55. Collection. By Friday. mike@luxprint.com",
     dict(job_type="business_cards", product="luxury double-sided business cards", quantity=500,
          size="85x55mm", paper_stock=None, gsm=700, finish="spot UV and soft touch lamination",
          colour_mode="CMYK", deadline="Friday", delivery="collection",
          contact="mike@luxprint.com")),

    ("b14",
     "Hi, need 1000 A5 flyers double sided 170gsm silk, full colour, no lamination. Standard "
     "delivery. By next Monday. Karen k.bell@events.org",
     dict(job_type="flyers", product="A5 flyers double sided", quantity=1000, size="A5",
          paper_stock="silk", gsm=170, finish="none", colour_mode="CMYK",
          deadline="next Monday", delivery="standard delivery", contact="k.bell@events.org")),

    ("b15",
     "Looking for 2000 perfect bound brochures, 48 pages, A5, 130gsm silk text, 350gsm silk "
     "cover with matt lamination and spot UV. Full colour. Need delivered to Dublin by 15 "
     "August. Eoin - eoin@premiumprint.ie",
     dict(job_type="brochure", product="48-page perfect bound A5 brochure", quantity=2000,
          size="A5", paper_stock="silk", gsm=130, finish="matt lamination and spot UV",
          colour_mode="CMYK", deadline="15 August", delivery="delivery",
          contact="eoin@premiumprint.ie")),

    ("b16",
     "Need a vinyl banner 2m x 0.8m for indoor exhibition stand, full colour, no eyelets just a "
     "pole pocket top and bottom. One. Collect Thursday. Rachel 07555 666777",
     dict(job_type="banner", product="vinyl banner with pole pockets", quantity=1,
          size="2m x 0.8m", paper_stock="vinyl", gsm=None, finish="pole pockets",
          colour_mode="CMYK", deadline="Thursday", delivery="collection",
          contact="Rachel 07555 666777")),

    ("b17",
     "Cheapest option for 100 business cards single sided, 350gsm, full colour. Standard size. "
     "Whenever. email tom@startup.co",
     dict(job_type="business_cards", product="single-sided business cards", quantity=100,
          size="standard", paper_stock=None, gsm=350, finish=None, colour_mode="CMYK",
          deadline="whenever", delivery=None, contact="tom@startup.co")),

    ("b18",
     "Order 750 A4 flyers single sided 120gsm uncoated, mono (black only). For internal "
     "notices. Standard delivery. By end of week. Contact reception@firm.com",
     dict(job_type="flyers", product="A4 flyers single sided", quantity=750, size="A4",
          paper_stock="uncoated", gsm=120, finish=None, colour_mode="Black and White",
          deadline="end of week", delivery="standard delivery", contact="reception@firm.com")),

    ("b19",
     "We need a company prospectus, 24 page A4 brochure, saddle stitched, 150gsm silk "
     "throughout, full colour, matt lamination on cover. 300 copies. Proof required. Deliver to "
     "Belfast BT1 by 12 August. James j.doyle@corp.com",
     dict(job_type="brochure", product="24-page A4 prospectus brochure", quantity=300,
          size="A4", paper_stock="silk", gsm=150, finish="matt lamination", colour_mode="CMYK",
          deadline="12 August", delivery="delivery", contact="j.doyle@corp.com")),

    ("b20",
     "PVC banner 4m wide by 1.5m tall, full colour, eyelets all round, reinforced edges. 2 off "
     "(identical). Need by 28 July, courier delivery. Contact events@bigshow.com",
     dict(job_type="banner", product="PVC banner with reinforced edges", quantity=2,
          size="4m x 1.5m", paper_stock="PVC", gsm=None, finish="eyelets and reinforced edges",
          colour_mode="CMYK", deadline="28 July", delivery="courier",
          contact="events@bigshow.com")),

    ("b21",
     "Hi, need 2 sets of business cards, 250 each for two staff. 350gsm silk, double sided, "
     "matt lam, full colour, standard size. By Wed. Collect. hr@company.com",
     dict(job_type="business_cards", product="business cards, two sets", quantity=500,
          size="standard", paper_stock="silk", gsm=350, finish="matt lamination",
          colour_mode="CMYK", deadline="Wed", delivery="collection", contact="hr@company.com")),

    ("b22",
     "Quote: 3000 DL flyers, double sided, 150gsm gloss, full colour, gloss lamination both "
     "sides. Delivery next-day courier. Deadline 8 July. paul@quickprint.com",
     dict(job_type="flyers", product="DL flyers double sided", quantity=3000, size="DL",
          paper_stock="gloss", gsm=150, finish="gloss lamination", colour_mode="CMYK",
          deadline="8 July", delivery="next-day courier", contact="paul@quickprint.com")),

    ("b23",
     "Need 50 A2 posters for a gig, full colour, 200gsm gloss, single sided. By Friday, "
     "collection. gig@venue.com",
     dict(job_type="other", product="A2 posters", quantity=50, size="A2", paper_stock="gloss",
          gsm=200, finish=None, colour_mode="CMYK", deadline="Friday", delivery="collection",
          contact="gig@venue.com")),

    ("b24",
     "Can you do 1000 round stickers, 50mm diameter, full colour, gloss vinyl, kiss cut on "
     "sheets. By 20 July, delivery. orders@brandco.com",
     dict(job_type="other", product="round stickers", quantity=1000, size="50mm diameter",
          paper_stock="vinyl", gsm=None, finish="kiss cut", colour_mode="CMYK",
          deadline="20 July", delivery="delivery", contact="orders@brandco.com")),

    ("b25",
     "FW: print order ---- Morning, hope you're well. Could we get business cards sorted for the "
     "new starters? 350 cards, double sided, 400gsm, soft touch lamination, full colour both "
     "sides, standard 85x55mm. We'd like them by the 14th of July if possible, and we'll arrange "
     "a courier to pick them up. Many thanks, Bernadette | Office Manager | "
     "bernie@oldtownlaw.co.uk | 028 9012 3456",
     dict(job_type="business_cards", product="double-sided business cards", quantity=350,
          size="85x55mm", paper_stock=None, gsm=400, finish="soft touch lamination",
          colour_mode="CMYK", deadline="14th of July", delivery="courier",
          contact="bernie@oldtownlaw.co.uk")),

    ("b26",
     "After a fabric / textile banner, 3m x 2m, full colour dye sublimation, hemmed with pole "
     "pockets. One. Need by 25 July. Deliver to studio. design@makers.co",
     dict(job_type="banner", product="fabric banner", quantity=1, size="3m x 2m",
          paper_stock="fabric", gsm=None, finish="hemmed with pole pockets", colour_mode="CMYK",
          deadline="25 July", delivery="delivery", contact="design@makers.co")),
]


def main() -> None:
    BRIEFS_DIR.mkdir(parents=True, exist_ok=True)
    ground_truth = []
    for brief_id, text, fields in SEED:
        brief_file = f"{brief_id}.txt"
        (BRIEFS_DIR / brief_file).write_text(text, encoding="utf-8")
        ground_truth.append({"id": brief_id, "brief_file": brief_file, "fields": fields})

    (DATA_DIR / "ground_truth.json").write_text(
        json.dumps(ground_truth, indent=2), encoding="utf-8"
    )
    print(f"Wrote {len(SEED)} briefs to {BRIEFS_DIR} and ground truth to {DATA_DIR/'ground_truth.json'}")


if __name__ == "__main__":
    main()
