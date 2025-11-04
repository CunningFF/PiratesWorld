from datetime import datetime, timezone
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
    # Базово: обновляем раз в новые календарные сутки по МСК
    return is_new_msk_day(last_ts)

