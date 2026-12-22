"""Hijri (Umm al-Qura) dates for prints, Desk forms and reminders.

The table below lists, for every Hijri year from 1356 to 1500, which months have 30 days ("1") and which 29 ("0");
it was produced from the Umm al-Qura calendar data and is exact within that range.
"""

import datetime

MONTHS = ["محرم", "صفر", "ربيع الأول", "ربيع الآخر", "جمادى الأولى", "جمادى الآخرة", "رجب", "شعبان", "رمضان", "شوال", "ذو القعدة", "ذو الحجة"]
FIRST_YEAR = 1356
FIRST_DAY = datetime.date.fromisoformat("1937-03-14")  # 1 Muharram 1356
LENGTHS = [
	"010101010111",
	"001010010111",
	"010101001011",
	"011010100011",
	"011101010010",
	"101101100101",
	"010101101010",
	"101010101011",
	"010100101011",
	"110010010101",
	"110101001010",
	"110110100101",
	"010111001010",
	"101011010110",
	"100101010111",
	"010010101011",
	"100101001011",
	"101010100101",
	"101101010010",
	"101101101010",
	"010101110101",
	"001001110110",
	"100010110111",
	"010001011011",
	"010101010101",
	"010110101001",
	"010110110100",
	"100111011010",
	"010011011101",
	"001001101110",
	"100100110110",
	"101010101010",
	"110101010100",
	"110110110010",
	"010111010101",
	"001011011010",
	"100101011011",
	"010010101011",
	"101001010101",
	"101101001001",
	"101101100100",
	"101101110001",
	"010110110100",
	"101010110101",
	"101001010101",
	"110100100101",
	"111010010010",
	"111011001001",
	"011011010100",
	"101011101001",
	"100101101011",
	"010010101011",
	"101010010011",
	"110101001001",
	"110110100100",
	"110110110010",
	"101010111001",
	"010010111010",
	"101001011011",
	"010100101011",
	"101010010101",
	"101100101010",
	"101101010101",
	"010101011100",
	"010010111101",
	"001000111101",
	"100100011101",
	"101010010101",
	"101101001010",
	"101101011010",
	"010101101101",
	"001010110110",
	"100100111011",
	"010010011011",
	"011001010101",
	"011010101001",
	"011101010100",
	"101101101010",
	"010101101100",
	"101010101101",
	"010101010101",
	"101100101001",
	"101110010010",
	"101110101001",
	"010111010100",
	"101011011010",
	"010101011010",
	"101010101011",
	"010110010101",
	"011101001001",
	"011101100100",
	"101110101010",
	"010110110101",
	"001010110110",
	"101001010110",
	"111001001101",
	"101100100101",
	"101101010010",
	"101101101010",
	"010110101101",
	"001010101110",
	"100100101111",
	"010010010111",
	"011001001011",
	"011010100101",
	"011010101100",
	"101011010110",
	"010101011101",
	"010010011101",
	"101001001101",
	"110100010110",
	"110110010101",
	"010110101010",
	"010110110101",
	"001011011010",
	"100101011011",
	"010010101101",
	"010110010101",
	"011011001010",
	"011011100100",
	"101011101010",
	"010011110101",
	"001010110110",
	"100101010110",
	"101010101010",
	"101101010100",
	"101111010010",
	"010111011001",
	"001011101010",
	"100101101101",
	"010010101101",
	"101010010101",
	"101101001010",
	"101110100101",
	"010110110010",
	"100110110101",
	"010011010110",
	"101010010111",
	"010101000111",
	"011010010011",
	"011101001001",
	"101101010101",
	"010101101010",
	"101001101011",
	"010100101011",
]


def _date(value):
	if not value:
		return None
	if isinstance(value, datetime.datetime):
		return value.date()
	if isinstance(value, datetime.date):
		return value
	try:
		return datetime.date.fromisoformat(str(value)[:10])
	except ValueError:
		return None


def to_hijri(value):
	"""(year, month, day) of a Gregorian date, or None outside 1356-1500 AH."""
	date = _date(value)
	if not date or date < FIRST_DAY:
		return None
	left = (date - FIRST_DAY).days
	for i, row in enumerate(LENGTHS):
		for month, flag in enumerate(row):
			size = 30 if flag == "1" else 29
			if left < size:
				return FIRST_YEAR + i, month + 1, left + 1
			left -= size
	return None


def to_gregorian(year, month, day):
	"""Gregorian date of a Hijri date, or None when it does not exist."""
	year, month, day = int(year), int(month), int(day)
	i = year - FIRST_YEAR
	if not 0 <= i < len(LENGTHS) or not 1 <= month <= 12:
		return None
	row = LENGTHS[i]
	if not 1 <= day <= (30 if row[month - 1] == "1" else 29):
		return None
	days = sum(sum(30 if f == "1" else 29 for f in r) for r in LENGTHS[:i]) + sum(30 if f == "1" else 29 for f in row[: month - 1]) + day - 1
	return FIRST_DAY + datetime.timedelta(days=days)


def hijri_date(value, with_suffix=True):
	"""'21 جمادى الأولى 1448 هـ' for a date (or empty text)."""
	h = to_hijri(value)
	if not h:
		return ""
	text = "%d %s %d" % (h[2], MONTHS[h[1] - 1], h[0])
	return text + " هـ" if with_suffix else text


def both_dates(value):
	"""'2026-11-01 الموافق 21 جمادى الأولى 1448 هـ' (used in prints and e-mails)."""
	date = _date(value)
	if not date:
		return ""
	hijri = hijri_date(date)
	return "%s الموافق %s" % (date.isoformat(), hijri) if hijri else date.isoformat()
