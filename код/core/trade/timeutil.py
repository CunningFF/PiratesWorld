from datetime import datetime, timezone, timedelta
import zoneinfo

MSK = zoneinfo.ZoneInfo("Europe/Moscow")


def now_utc_ts() -> int:
    return int(datetime.now(tz=timezone.utc).timestamp())


def is_new_msk_day(last_ts: int) -> bool:
    if last_ts == 0:
        return True
    last = datetime.fromtimestamp(last_ts, tz=timezone.utc).astimezone(MSK).date()
    cur = datetime.now(tz=timezone.utc).astimezone(MSK).date()
    return cur > last


def next_reset_passed(last_ts: int, reset_hour: int) -> bool:
    """Возвращает True, если прошла граница обновления (сегодня в reset_hour по МСК)
    и с момента last_ts ещё не было обновления после этой границы.
    """
    now_utc = datetime.now(tz=timezone.utc)
    now_msk = now_utc.astimezone(MSK)
    today_reset_msk = now_msk.replace(hour=reset_hour, minute=0, second=0, microsecond=0)
    if now_msk < today_reset_msk:
        # Ещё не настало сегодняшнее окно — используем границу вчерашнего дня
        boundary_msk = today_reset_msk - timedelta(days=1)
    else:
        boundary_msk = today_reset_msk
    boundary_utc = boundary_msk.astimezone(timezone.utc)
    return last_ts < int(boundary_utc.timestamp())
