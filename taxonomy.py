"""Shared label list (taxonomy) for the Discovery Engine (step 5), the golden set (step 4) and later the MVP.

Everything imports from here so one golden set can check the engine. Each reason maps to a part of the metric
tree in step2_metric_breakdown.md:  N = a need comes up, C = UC comes to mind, W = UC wins over alternatives,
F = the booking completes and qualifies, + = a reason people DO come back, X = not mapped.
"""

# ---------------------------------------------------------------- service category (one)
CATEGORIES = {
    "salon_beauty_women": "Salon at home for women: waxing, facial, threading, hair, makeup, mani/pedi",
    "spa_massage": "Spa / massage at home (women or men)",
    "men_grooming": "Men's haircut, shave, grooming at home",
    "home_cleaning": "Deep clean, bathroom/kitchen/sofa/carpet cleaning (NOT InstaHelp house help)",
    "pest_control": "Cockroach, termite, bed bugs, general pest control",
    "ac_appliances": "AC service/repair/install and appliance repair: fridge, washing machine, TV, geyser, chimney",
    "handyman": "Plumber, electrician, carpenter, small home repairs",
    "painting_waterproofing": "Painting, waterproofing, wall panels",
    "native_products": "UC's own products: water purifier (RO), smart lock, their servicing/filters",
    "instahelp_house_help": "InstaHelp / quick house help / maid in minutes",
    "multiple": "Talks about two or more categories",
    "app_general": "About the app or company in general, no service named",
    "unknown": "Can't tell",
}

# ---------------------------------------------------------------- where in the journey (one)
STAGES = {
    "before_booking": "Deciding, searching, comparing, trying to book",
    "during_service": "The visit itself: arrival, work, behaviour, payment",
    "after_completion": "After the job: results over days/weeks, warranty, redo, refund, follow-up",
    "next_need": "A LATER need: whether/how they booked again or used someone else",
    "unknown": "Can't tell",
}

# ---------------------------------------------------------------- did they come back? (one; only if stated)
RETURN_SIGNALS = {
    "returned_or_regular": "Says they booked UC again, or uses it regularly",
    "will_return": "Says they will use UC again (not yet done)",
    "wont_return": "Says they will not use UC again / uninstalled",
    "switched_away": "Says they now use someone/something else instead of UC",
    "first_time_only": "First (or only) booking, no statement about coming back",
    "unknown": "Nothing said about using UC again",
}

# ---------------------------------------------------------------- how the need came up (one; only if stated)
NEED_TRIGGERS = {
    "planned_routine": "Regular upkeep they plan: monthly salon, periodic cleaning, scheduled service",
    "seasonal_event": "Season or occasion: summer AC, monsoon, festival (Diwali), wedding, guests",
    "reactive_breakdown": "Something broke or became urgent: leak, AC not cooling, power issue, pests appeared",
    "life_event": "Moving in/out, new baby, parents visiting, renovation, house help left",
    "unknown": "Not stated",
}

# ---------------------------------------------------------------- what else they use (one; only if stated)
ALTERNATIVES = {
    "same_pro_direct": "Calls/books the same professional directly, outside the app",
    "local_provider": "A local person/shop: building handyman, nearby parlour, 'my AC guy'",
    "referral_network": "Neighbour, family, friends, society or WhatsApp group recommendation",
    "house_help_landlord": "House help, landlord, society maintenance staff handles it",
    "diy": "Does it themselves",
    "other_app": "Another app or company (Snabbit, NoBroker, Justdial, Yes Madam, brand service centre...)",
    "postponed_avoided": "Puts it off or decides not to get it done",
    "none": "No alternative mentioned",
}

# ---------------------------------------------------------------- the MAIN reason (one) -> metric-tree part
REASONS = {
    # why people might NOT come back even when nothing went wrong (our hypotheses H1-H9)
    "category_unaware":     ("Doesn't know / doesn't think of UC for a service UC DOES offer (H1)", "C"),
    "service_not_offered":  ("Wants a service, option or feature UC does NOT offer (assortment gap)", "C"),
    "off_platform_same_pro": ("Prefers to deal with the same pro directly, off the app (H2)", "W"),
    "local_faster_urgent":  ("Urgent need; a local option was faster or easier (H3)", "W"),
    "too_small_job":        ("Job feels too small for an app / minimum charge (H4)", "W"),
    "someone_else_decides": ("Landlord, family, house help or society decides or handles it (H5)", "N"),
    "no_followup_or_cycle": ("Nothing after the job: no sense of when it's due again or what's next (H8)", "C"),
    "pro_inconsistency":    ("Different pro each time; wants the same trusted person (H7)", "W"),
    "price_vs_alternative": ("Feels UC costs more than local/other options", "W"),
    # experience failures (we measure them, but the brief bans 'bad experience' as the problem framing)
    "quality_issue":        ("Work done badly or not as expected", "F"),
    "no_show_cancel_delay": ("Pro didn't come, cancelled, came late, slot not available", "F"),
    "upsell_hidden_charges": ("Extra charges, pushy upselling, price changed at the door", "F"),
    "refund_support_issue": ("Refund, warranty claim or customer support problem", "F"),
    "damage_safety":        ("Damage to the home or a safety/behaviour concern", "F"),
    "app_booking_friction": ("App or booking flow problems (payment, address, slots in app)", "F"),
    # why people DO come back
    "trust_quality_convenience": ("Praise: trusted, good quality, convenient, on time - a reason to come back", "+"),
    "other":                ("A clear reason that fits none of the above", "X"),
    "none":                 ("No reason given", "X"),
}

# ---------------------------------------------------------------- segment signals (one each; only if EXPLICIT)
HOUSEHOLDS = {
    "family_kids": "Family with children", "elderly_parents": "Booking for or living with elderly parents",
    "single_or_bachelor": "Lives alone / bachelor / PG", "couple": "Couple, no kids mentioned",
    "renter": "Says they rent", "owner": "Says they own the home", "unknown": "Not stated",
}
CITY_TIERS = {
    "metro": "Top metros: Delhi NCR, Mumbai, Bengaluru, Hyderabad, Chennai, Pune, Kolkata, Ahmedabad",
    "tier2": "Other Indian cities", "international": "UAE, Singapore or other non-India",
    "unknown": "Not stated",
}
ACQUISITION = {
    "referral_wom": "Friend/family told them about UC", "ad_offer": "Ad, coupon or first-booking offer",
    "urgent_search": "Searched online during an urgent need", "instahelp_first": "Came for InstaHelp first",
    "unknown": "Not stated",
}

LABEL_FIELDS = {   # field -> allowed values, in the order the golden-set sheet shows them
    "is_relevant": {"yes": "About a customer's home-service experience or decision", "no": "Anything else"},
    "category": CATEGORIES, "stage": STAGES, "return_signal": RETURN_SIGNALS, "need_trigger": NEED_TRIGGERS,
    "alternative": ALTERNATIVES, "main_reason": REASONS, "household": HOUSEHOLDS, "city_tier": CITY_TIERS,
    "acquisition": ACQUISITION,
}


def node_for(reason: str) -> str:
    """Metric-tree part (N/C/W/F/+/X) for a main_reason code."""
    return REASONS.get(reason, ("", "X"))[1]


def describe(v):
    return v[0] if isinstance(v, tuple) else v


def validate(record: dict) -> list:
    """Problems with one tagged record (empty list = valid)."""
    errs = []
    for field, allowed in LABEL_FIELDS.items():
        if field in record and record[field] not in allowed:
            errs.append(f"bad {field}: {record[field]}")
    return errs


def prompt_block() -> str:
    """Taxonomy as text for LLM prompts."""
    out = []
    for field, allowed in LABEL_FIELDS.items():
        out.append(f"{field} (pick one):\n" + "\n".join(f"  - {k}: {describe(v)}" for k, v in allowed.items()))
    out.append("Rules: fill return_signal, need_trigger, alternative, household, city_tier and acquisition ONLY "
               "from what the text says, else 'unknown'/'none'. main_reason = the single most important reason "
               "the text gives about using or not using UC; praise with no complaint is trust_quality_convenience.")
    return "\n\n".join(out)


if __name__ == "__main__":
    print({k: len(v) for k, v in LABEL_FIELDS.items()})
    print(validate({"category": "home_cleaning", "main_reason": "off_platform_same_pro"}), node_for("too_small_job"))
