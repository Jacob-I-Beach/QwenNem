from datetime import date,datetime,timezone,timedelta
from decimal import Decimal,InvalidOperation,localcontext
from fractions import Fraction
import re
from zoneinfo import ZoneInfo,ZoneInfoNotFoundError
from desk_files import literal

# Convert to each dimension's base unit using exact rational scale and offset.
UNITS={}
def units(kind,entries):
    for key,scale in entries.items():UNITS[key]=(kind,Fraction(scale),Fraction(0))
units("length",{"mm":"0.001","cm":"0.01","m":1,"km":1000,"in":"0.0254","ft":"0.3048","mi":"1609.344"})
units("mass",{"g":"0.001","kg":1,"lb":"0.45359237","oz":"0.028349523125"})
units("time",{"ms":"0.001","s":1,"min":60,"h":3600,"day":86400})
units("data",{"bit":1,"B":8,"kB":8000,"MB":8000000,"GB":8000000000,"KiB":8192,"MiB":8388608,"GiB":8589934592})
units("speed",{"m/s":1,"km/h":"5/18","mph":"0.44704"})
UNITS["C"]=("temperature",Fraction(1),Fraction("273.15"))
UNITS["K"]=("temperature",Fraction(1),Fraction(0))
UNITS["F"]=("temperature",Fraction(5,9),Fraction("273.15")-32*Fraction(5,9))

def convert(a):
    start,end=a["from_unit"],a["to_unit"]
    if start not in UNITS or end not in UNITS or UNITS[start][0]!=UNITS[end][0]:
        raise ValueError("Use two supported unit symbols from the same dimension.")
    try:num=Decimal(str(a["value"]))
    except (ValueError,InvalidOperation) as e:raise ValueError("Use a finite decimal value.") from e
    if not num.is_finite() or len(num.as_tuple().digits)>40 or abs(num.as_tuple().exponent)>100:raise ValueError("Use a bounded finite decimal value.")
    _,k,o=UNITS[start];_,m,p=UNITS[end];val=(Fraction(num)*k+o-p)/m
    with localcontext() as ctx:
        ctx.prec=24;decimal=format((Decimal(val.numerator)/Decimal(val.denominator)).normalize(),"f")
    return {"value":decimal,"unit":end,"exact_fraction":str(val),"dimension":UNITS[start][0]}

def instant(s):
    try:d=datetime.fromisoformat(literal(s,64).replace("Z","+00:00"))
    except ValueError as e:raise ValueError("Use an ISO 8601 timestamp with an explicit UTC offset.") from e
    if d.tzinfo is None or d.utcoffset() is None:raise ValueError("The timestamp needs an explicit UTC offset.")
    return d
def tz_convert(a):
    d=instant(a["timestamp"])
    try:z=ZoneInfo(literal(a["zone"],90))
    except (ValueError,ZoneInfoNotFoundError) as e:raise ValueError("Use an IANA zone name such as America/New_York.") from e
    dest=d.astimezone(z)
    return {"timestamp":dest.isoformat(),"zone":z.key,"fold":dest.fold,"utc":d.astimezone(timezone.utc).isoformat()}
def elapsed(a):
    delta=instant(a["end"]).astimezone(timezone.utc)-instant(a["start"]).astimezone(timezone.utc)
    us=(delta.days*86400+delta.seconds)*1_000_000+delta.microseconds
    return {"signed_seconds":str(Decimal(us)/1_000_000),"microseconds":us,"basis":"end minus start"}
def day(s):return date.fromisoformat(literal(s,10))
def working_days(a):
    lo,hi=day(a["start_date"]),day(a["end_date"])
    if hi<lo:raise ValueError("End date must be on or after the start.")
    holidays=a.get("holidays",[])
    if not isinstance(holidays,list) or len(holidays)>500:raise ValueError("Supply at most 500 holiday dates.")
    off={day(s) for s in holidays};total=(hi-lo).days;weeks,rest=divmod(total,7)
    business=weeks*5+sum((lo.weekday()+n)%7<5 for n in range(rest))
    observed=sum(lo<=d<hi and d.weekday()<5 for d in off)
    return {"calendar_days":total,"business_days":business-observed,"explicit_weekday_holidays":observed,
            "interval":"start inclusive, end exclusive; Monday through Friday"}

VERSION=re.compile(r"v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?",re.ASCII)
def version(s):
    m=VERSION.fullmatch(literal(s,160))
    if not m:raise ValueError("Use a semantic version with major.minor.patch and optional prerelease or build suffix.")
    pre=m[4].split(".") if m[4] else []
    if any(len(p)>1 and p.isdigit() and p.startswith("0") for p in pre):raise ValueError("A numeric prerelease component has a leading zero.")
    return tuple(map(int,m.groups()[:3])),not bool(pre),tuple((0,int(x)) if x.isdigit() else (1,x) for x in pre)
def semver(a):
    l,r=version(a["left"]),version(a["right"]);return {"left":a["left"],"right":a["right"],
        "relation":"older" if l<r else "newer" if l>r else "equal precedence","basis":"semantic version precedence; build metadata ignored"}
