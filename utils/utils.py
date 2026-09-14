
from datetime import date, datetime

def attention_icon(
    status,
    schedule_departure
):

    if status == "Complete":
        return "✅ COMPLETE"

    if status == "On-Site":
        return "🟡 ON-SITE"
    if schedule_departure is None:
        return ""

    # Handle string values
    if isinstance(schedule_departure, str):

        departure_date = (
            datetime.fromisoformat(
                schedule_departure
            ).date()
        )

    # Handle datetime values
    elif isinstance(schedule_departure, datetime):

        departure_date = (
            schedule_departure.date()
        )

    # Handle date values
    elif isinstance(schedule_departure, date):

        departure_date = (
            schedule_departure
        )

    else:
        raise TypeError(
            f"Unsupported type: "
            f"{type(schedule_departure)}"
        )

    days_until = (
        departure_date - datetime.today().date()
    ).days


    days_until = (departure_date - datetime.today().date()).days

    # 7+ days overdue

    if days_until <= -7:
        return "🚨 RISK OF CLOSURE"

    if days_until < 0:
        return "🔴 REPORTS PENDING"

    if days_until < 10:
        return "🟡 DISPATCH SOON"

    return "⚪ FUTURE"


def fmt_date(value):

    if not value:
        return ""

    try:
        return datetime.fromisoformat(value).strftime("%b %d, %Y")
    except Exception:
        return str(value)
    
def icon(value):
    return "✅" if value else "❌"
def calc_assignment_status(row):
    return attention_icon(
        row["RequestStatus"],
        row["scheduleDepature"]
    )
