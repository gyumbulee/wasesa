"""Role workspaces and the panels each one shows."""

WORKSPACES = [
    {"key": "president", "label": "President", "icon": "bi-star", "ready": True,
     "blurb": "Overall view, approvals queue and activity across the association.",
     "panels": ["stats", "breakdown", "pending_members", "upcoming_events", "recent_announcements", "activity"]},
    {"key": "vice-president", "label": "Vice President", "icon": "bi-star-half", "ready": True,
     "blurb": "Deputises for the President: approvals, events and activity.",
     "panels": ["stats", "pending_members", "upcoming_events", "activity"]},
    {"key": "general-secretary", "label": "General Secretary", "icon": "bi-journal-text", "ready": True,
     "blurb": "Membership records, correspondence and meetings.",
     "panels": ["stats", "pending_members", "messages", "upcoming_events", "activity"]},
    {"key": "assistant-secretary", "label": "Assistant Secretary", "icon": "bi-journal-bookmark", "ready": True,
     "blurb": "Supports records and correspondence.",
     "panels": ["pending_members", "messages", "upcoming_events"]},
    {"key": "treasurer", "label": "Treasurer", "icon": "bi-wallet2", "ready": True,
     "blurb": "Sample income and expenditure reports. Bookkeeping only; no payments are processed.",
     "panels": ["ledger_summary", "ledger_categories", "recent_ledger"]},
    {"key": "financial-secretary", "label": "Financial Secretary", "icon": "bi-receipt", "ready": True,
     "blurb": "Sample dues and levy records. Bookkeeping only; no payments are processed.",
     "panels": ["levy_summary", "levy_outstanding", "ledger_summary"]},
    {"key": "pro", "label": "PRO", "icon": "bi-megaphone", "ready": True,
     "blurb": "News and announcements, and incoming messages.",
     "panels": ["recent_announcements", "messages", "activity"]},
    {"key": "welfare-director", "label": "Welfare Director", "icon": "bi-heart", "ready": True,
     "blurb": "Track welfare support items. Keep entries free of personal details.",
     "panels": ["welfare_summary", "welfare_items"]},
    {"key": "social-director", "label": "Social Director", "icon": "bi-balloon", "ready": True,
     "blurb": "Plan and track social programmes and engagement activities.",
     "panels": ["social_summary", "social_items", "upcoming_events"]},
    {"key": "elcom", "label": "ELCOM", "icon": "bi-check2-square", "ready": True,
     "blurb": "Electoral committee: screening, timetable and results. Information only; no voting.",
     "panels": ["elcom_overview", "elcom_screening", "elcom_timetable"]},
    {"key": "other-officers", "label": "Other appointed officers", "icon": "bi-person-gear", "ready": True,
     "blurb": "A general task and follow-up tracker for other appointed officers.",
     "panels": ["other_summary", "other_items", "upcoming_events"]},
]


def get_workspace(key):
    for w in WORKSPACES:
        if w["key"] == key and w["ready"]:
            return w
    return None
