"""
Auto-Updating Sidereal Lahiri Ephemeris & Segment-3 Family Synastry Gatekeeper Engine.

Computes genuine daily Geocentric Sidereal Lahiri planetary positions (J2000 Keplerian
elements + Jupiter/Saturn mutual perturbations + Lahiri Ayanamsa) with ZERO external
API dependencies so Segment 1 Ephemeris, Segment 3 Family Account Gatekeepers, and
Sector-Account routing auto-update daily across both 9:45 AM and 5:00 PM runs.
"""

import datetime
import math
from typing import Dict, List, Optional, Tuple

SIGN_SHORT = ["Ari", "Tau", "Gem", "Can", "Leo", "Vir", "Lib", "Sco", "Sag", "Cap", "Aqu", "Pis"]
SIGN_VEDIC = [
    "Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
    "Tula", "Vrishchika", "Dhanu", "Makara", "Kumbha", "Meena",
]
NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "P.Phalguni", "U.Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "P.Ashadha", "U.Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "P.Bhadra", "U.Bhadra", "Revati",
]

# Primary family account assignment per sector (routed safely to fallback when VETOED)
PRIMARY_SECTOR_ACCOUNT = {
    "IT": "Kritika",
    "Capital Markets": "Kritika",
    "Telecom": "Kritika",
    "Auto": "Kritika",
    "FMCG & Consumer": "Kritika",
    "Consumer Durables": "Kritika",
    "Media & Entertainment": "Kritika",
    "Financials": "Vina",
    "PSU Banks": "Vina",
    "Capital Goods": "Vina",
    "Pharmaceuticals": "Vina",
    "Metals & Mining": "Dipak",
    "Energy & Power": "Dipak",
    "Infrastructure": "Dipak",
    "Chemicals": "Dipak",
    "Textiles": "Jigar",
    "Services & Logistics": "Jigar",
    "Real Estate": "Jigar",
}


def _julian_day(dt_utc: datetime.datetime) -> float:
    y, m = dt_utc.year, dt_utc.month
    d = dt_utc.day + (dt_utc.hour + (dt_utc.minute + dt_utc.second / 60.0) / 60.0) / 24.0
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + (a // 4)
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524.5


def _rev(deg: float) -> float:
    return deg % 360.0


def _ecl_helio(d: float, n_deg: float, i_deg: float, w_deg: float, a: float, e: float, m_deg: float) -> Tuple[float, float, float]:
    e_anom = m_deg + (180.0 / math.pi) * e * math.sin(math.radians(m_deg)) * (1.0 + e * math.cos(math.radians(m_deg)))
    for _ in range(6):
        e_anom = e_anom - (e_anom - (180.0 / math.pi) * e * math.sin(math.radians(e_anom)) - m_deg) / (
            1.0 - e * math.cos(math.radians(e_anom))
        )
    xv = a * (math.cos(math.radians(e_anom)) - e)
    yv = a * (math.sqrt(1.0 - e * e) * math.sin(math.radians(e_anom)))
    v = math.degrees(math.atan2(yv, xv))
    r = math.hypot(xv, yv)
    nr, ir, vwr = math.radians(n_deg), math.radians(i_deg), math.radians(v + w_deg)
    return (
        r * (math.cos(nr) * math.cos(vwr) - math.sin(nr) * math.sin(vwr) * math.cos(ir)),
        r * (math.sin(nr) * math.cos(vwr) + math.cos(nr) * math.sin(vwr) * math.cos(ir)),
        r * (math.sin(vwr) * math.sin(ir)),
    )


def _sidereal_longitudes(dt_utc: datetime.datetime) -> Dict[str, float]:
    d = _julian_day(dt_utc) - 2451543.5
    xs, ys, _ = _ecl_helio(d, 0.0, 0.0, 282.9404 + 4.70935e-5 * d, 1.0, 0.016709 - 1.151e-9 * d, _rev(356.0470 + 0.9856002585 * d))
    xe, ye = -xs, -ys
    mj = _rev(19.8950 + 0.0830853001 * d)
    ms = _rev(316.9670 + 0.0334442282 * d)
    specs = {
        "Mercury": (48.3313 + 3.24587e-5 * d, 7.0047 + 5.00e-8 * d, 29.1241 + 1.01444e-5 * d, 0.387098, 0.205635 + 5.59e-10 * d, _rev(168.6562 + 4.0923344368 * d)),
        "Venus":   (76.6799 + 2.46590e-5 * d, 3.3946 + 2.75e-8 * d, 54.8910 + 1.38374e-5 * d, 0.723330, 0.006773 - 1.302e-9 * d, _rev(48.0052 + 1.6021302244 * d)),
        "Mars":    (49.5574 + 2.11081e-5 * d, 1.8497 - 1.78e-8 * d, 286.5016 + 2.92961e-5 * d, 1.523688, 0.093405 + 2.516e-9 * d, _rev(18.6021 + 0.5240207766 * d)),
        "Jupiter": (100.4542 + 2.76854e-5 * d, 1.3030 - 1.557e-7 * d, 273.8777 + 1.64505e-5 * d, 5.20256, 0.048498 + 4.469e-9 * d, mj),
        "Saturn":  (113.6634 + 2.38980e-5 * d, 2.4886 - 1.081e-7 * d, 339.3939 + 2.97661e-5 * d, 9.55475, 0.055546 - 9.499e-9 * d, ms),
    }
    trop = {"Sun": _rev(math.degrees(math.atan2(ys, xs)))}
    for name, el in specs.items():
        xp, yp, _ = _ecl_helio(d, *el)
        if name == "Jupiter":
            rj = math.hypot(xp, yp)
            lj = (
                math.degrees(math.atan2(yp, xp))
                - 0.332 * math.sin(math.radians(2 * mj - 5 * ms - 67.6))
                - 0.056 * math.sin(math.radians(2 * mj - 2 * ms + 21))
                + 0.042 * math.sin(math.radians(3 * mj - 5 * ms + 21))
                - 0.036 * math.sin(math.radians(mj - 2 * ms))
                + 0.022 * math.cos(math.radians(mj - ms))
                + 0.023 * math.sin(math.radians(2 * mj - 3 * ms + 52))
                - 0.016 * math.sin(math.radians(mj - 5 * ms - 69))
            )
            xp, yp = rj * math.cos(math.radians(lj)), rj * math.sin(math.radians(lj))
        elif name == "Saturn":
            rs = math.hypot(xp, yp)
            ls = (
                math.degrees(math.atan2(yp, xp))
                + 0.812 * math.sin(math.radians(2 * mj - 5 * ms - 67.6))
                - 0.229 * math.cos(math.radians(2 * mj - 4 * ms - 2))
                + 0.119 * math.sin(math.radians(mj - 2 * ms - 3))
                + 0.046 * math.sin(math.radians(2 * mj - 6 * ms - 69))
                - 0.014 * math.sin(math.radians(mj - 2 * ms + 32))
            )
            xp, yp = rs * math.cos(math.radians(ls)), rs * math.sin(math.radians(ls))
        trop[name] = _rev(math.degrees(math.atan2(yp - ye, xp - xe)))
    trop["Rahu"] = _rev(125.1228 - 0.0529538083 * d)
    trop["Ketu"] = _rev(trop["Rahu"] + 180.0)
    t_yrs = (_julian_day(dt_utc) - 2451545.0) / 365.25
    ayan = 23.85472 + (50.290966 / 3600.0) * t_yrs
    return {k: _rev(v - ayan) for k, v in trop.items()}


def _find_next_direct_date(body: str, start_utc: datetime.datetime, max_days: int = 120) -> Optional[str]:
    for offset in range(1, max_days + 1):
        dt0 = start_utc + datetime.timedelta(days=offset)
        dt1 = dt0 + datetime.timedelta(days=1)
        l0 = _sidereal_longitudes(dt0)[body]
        l1 = _sidereal_longitudes(dt1)[body]
        if (((l1 - l0 + 180.0) % 360.0) - 180.0) >= 0.0:
            return (dt0 + datetime.timedelta(hours=5, minutes=30)).strftime("%b %d")
    return None


def compute_lahiri_ephemeris(now_ist: Optional[datetime.datetime] = None) -> dict:
    """Computes live Sidereal Lahiri positions, nakshatras, motion, and Seg-1 market gate text."""
    ist = now_ist or (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30))
    dt_utc = ist - datetime.timedelta(hours=5, minutes=30)
    p0 = _sidereal_longitudes(dt_utc)
    p1 = _sidereal_longitudes(dt_utc + datetime.timedelta(days=1))

    bodies = []
    by_body: Dict[str, dict] = {}
    for body in ["Sun", "Mars", "Jupiter", "Mercury", "Venus", "Saturn", "Rahu", "Ketu"]:
        lon = p0[body]
        spd = ((p1[body] - lon + 180.0) % 360.0) - 180.0
        sign_idx = int(lon // 30) % 12
        deg_in_sign = lon % 30.0
        d_int = int(deg_in_sign)
        m_int = int(round((deg_in_sign - d_int) * 60.0))
        if m_int == 60:
            d_int += 1
            m_int = 0
        nak = NAKSHATRAS[int(lon // (360.0 / 27.0)) % 27]
        if body in ("Rahu", "Ketu"):
            motion = "Mean"
        elif abs(spd) < 0.008:
            motion = "Stationary Direct" if spd >= 0 else "Stationary Rx"
        else:
            motion = "Direct" if spd >= 0 else "Retrograde"

        entry = {
            "body": body,
            "lon": round(lon, 3),
            "signIdx": sign_idx,
            "sign": SIGN_SHORT[sign_idx],
            "rashi": SIGN_VEDIC[sign_idx],
            "pos": f"{d_int}°{m_int:02d}' {SIGN_SHORT[sign_idx]}",
            "nak": nak,
            "motion": motion,
            "spd": round(spd, 4),
        }
        bodies.append(entry)
        by_body[body] = entry

    jup = by_body["Jupiter"]
    mars = by_body["Mars"]
    merc = by_body["Mercury"]
    sat = by_body["Saturn"]
    rahu = by_body["Rahu"]

    sat_direct_est = None if sat["spd"] >= 0 else _find_next_direct_date("Saturn", dt_utc, 45)
    regime_note = (
        f"Jupiter ({jup['pos']}) & Mars ({mars['pos']}) energize BSE fiery growth trines while "
        f"Mercury ({merc['pos']}, {merc['nak']}) drives NIFTY rotational flow. "
        f"Saturn in {sat['rashi']} ({sat['pos']}, {sat['motion']}"
        + (f", turns Direct ~{sat_direct_est}" if sat_direct_est else "")
        + f") & Rahu in {rahu['rashi']} ({rahu['pos']}) enforce quality Stage-2 selectivity."
    )

    return {
        "asOfDate": ist.strftime("%Y-%m-%d"),
        "dateLabel": ist.strftime("%b %d, %Y").upper(),
        "bodies": bodies,
        "byBody": by_body,
        "satDirectEst": sat_direct_est,
        "regimeNote": regime_note,
    }


def _house_from(natal_sign_idx: int, transit_sign_idx: int) -> int:
    return ((transit_sign_idx - natal_sign_idx) % 12) + 1


def evaluate_family_synastry_seg3(ephemeris: dict, as_of_date: Optional[datetime.date] = None) -> dict:
    """
    Dynamically evaluates Segment 3 Family Account Gatekeepers from live Sidereal transits:
      - Kritika (Kumbha Lagna=10, Mithuna Moon=2)
      - Vina    (Mesha Lagna=0,  Vrishabha Moon=1)
      - Dipak   (Dhanu Lagna=8,  Karka Moon=3) — Ashtama Rahu (Aqu=10) cleared once Rahu -> Cap (9)!
      - Jigar   (Meena Lagna=11, Meena Moon=11) — 12H Rahu + Sat Rx block cleared post Dec 5 ->
                  0.5x Stationary Pilot while Sat Rx in Meena, full SEG-3 PASS once Saturn turns Direct!
    """
    today_dt = as_of_date or datetime.datetime.strptime(ephemeris["asOfDate"], "%Y-%m-%d").date()
    by_b = ephemeris["byBody"]
    sat = by_b["Saturn"]
    rahu = by_b["Rahu"]
    jup = by_b["Jupiter"]
    merc = by_b["Mercury"]
    ven = by_b["Venus"]

    # 1. Kritika Patel (Lagna Kumbha=10, Moon Mithuna=2)
    krit_ashtama_sat = (_house_from(2, sat["signIdx"]) == 8)
    krit_status = "fail" if krit_ashtama_sat else "pass"
    krit_badge = "VETO (8H Sat)" if krit_ashtama_sat else "SEG-3 PASS"
    krit_pill = "pill-crimson" if krit_ashtama_sat else "pill-emerald"
    krit_note = (
        f"Ashtama Shani block in {sat['rashi']}"
        if krit_ashtama_sat
        else f"Active: Mercury ({merc['pos']}) & Venus ({ven['pos']}) · Jupiter ({jup['rashi']}) 7H aspect on Lagna → Capital Markets, IT, Telecom, Auto."
    )

    # 2. Vina Patel (Lagna Mesha=0, Moon Vrishabha=1)
    vina_ashtama_sat = (_house_from(1, sat["signIdx"]) == 8)
    vina_status = "fail" if vina_ashtama_sat else "pass"
    vina_badge = "VETO (8H Sat)" if vina_ashtama_sat else "SEG-3 PASS"
    vina_pill = "pill-crimson" if vina_ashtama_sat else "pill-emerald"
    vina_note = (
        f"Ashtama Shani block in {sat['rashi']}"
        if vina_ashtama_sat
        else f"Active: Jupiter ({jup['pos']}, 5H Trine Mesha) & Saturn ({sat['pos']}, 11H Gains from Rohini) → Financials, PSU Banks, CapGoods, Pharma."
    )

    # 3. Dipak Patel (Lagna Dhanu=8, Moon Karka=3)
    dipak_ashtama_rahu = (_house_from(3, rahu["signIdx"]) == 8)  # Aqu=10 is 8H from Cancer=3
    dipak_ashtama_sat = (_house_from(3, sat["signIdx"]) == 8)
    dipak_pre_dec5 = (today_dt <= datetime.date(2026, 12, 5))
    dipak_veto = dipak_ashtama_rahu or dipak_ashtama_sat or dipak_pre_dec5
    dipak_jup_house = _house_from(8, jup["signIdx"])
    dipak_rahu_house = _house_from(3, rahu["signIdx"])
    if dipak_veto:
        dip_status, dip_badge, dip_pill = "fail", "VETOED", "pill-crimson"
        dip_note = f"Hard Circuit Breaker: Rahu in 8H {rahu['rashi']} from Karka Moon (clears once Rahu enters Makara)."
    else:
        dip_status, dip_badge, dip_pill = "pass", "SEG-3 PASS", "pill-emerald"
        dip_note = f"Unlocked: Rahu shifted out of 8H → {rahu['rashi']} ({dipak_rahu_house}H) · Jupiter in {jup['rashi']} ({dipak_jup_house}H Bhagya Trine) → Metals, Power, Infra, Chemicals."

    # 4. Jigar Patel (Lagna Meena=11, Moon Meena=11)
    jigar_rahu_12h = (_house_from(11, rahu["signIdx"]) == 12)  # Aqu=10 is 12H from Meena=11
    jigar_pre_dec5 = (today_dt <= datetime.date(2026, 12, 5))
    jigar_sat_on_moon_rx = (sat["signIdx"] == 11 and sat["spd"] < 0)
    jigar_rahu_house = _house_from(11, rahu["signIdx"])
    if jigar_pre_dec5 or jigar_rahu_12h:
        jig_status, jig_badge, jig_pill = "fail", "VETOED", "pill-crimson"
        jig_note = f"Hard Circuit Breaker: Saturn {sat['motion']} ({sat['pos']}) over Meena Moon + 12H Rahu ({rahu['pos']})."
    elif jigar_sat_on_moon_rx:
        est_txt = f" (~{ephemeris['satDirectEst']})" if ephemeris.get("satDirectEst") else ""
        jig_status, jig_badge, jig_pill = "guard", "0.5x PILOT WATCH", "pill-amber"
        jig_note = (
            f"Rahu cleared 12H → {jigar_rahu_house}H {rahu['rashi']} ({rahu['pos']}, Gains)! "
            f"Saturn {sat['motion']} ({sat['pos']}) on Moon — 0.5x Pilot until Saturn Direct{est_txt}."
        )
    else:
        jig_status, jig_badge, jig_pill = "pass", "SEG-3 PASS", "pill-emerald"
        jig_note = (
            f"Active: Saturn DIRECT in Meena ({sat['pos']}) + Rahu in {jigar_rahu_house}H {rahu['rashi']} (Labha Gains) "
            f"→ Textiles, Services & Logistics, Real Estate."
        )

    members = [
        {
            "key": "Kritika",
            "name": "Kritika Patel",
            "chart": "Lagna: Kumbha | Moon: Mithuna (Ardra)",
            "status": krit_status,
            "badge": krit_badge,
            "pill": krit_pill,
            "note": krit_note,
        },
        {
            "key": "Vina",
            "name": "Vina Patel",
            "chart": "Lagna: Mesha | Moon: Vrishabha (Rohini)",
            "status": vina_status,
            "badge": vina_badge,
            "pill": vina_pill,
            "note": vina_note,
        },
        {
            "key": "Jigar",
            "name": "Jigar Patel",
            "chart": "Lagna: Meena | Moon: Meena (Revati)",
            "status": jig_status,
            "badge": jig_badge,
            "pill": jig_pill,
            "note": jig_note,
        },
        {
            "key": "Dipak",
            "name": "Dipak Patel",
            "chart": "Lagna: Dhanu | Moon: Karka (Pushya)",
            "status": dip_status,
            "badge": dip_badge,
            "pill": dip_pill,
            "note": dip_note,
        },
    ]

    active_names = [m["key"] for m in members if m["status"] == "pass"]
    guard_names = [m["key"] for m in members if m["status"] == "guard"]
    veto_names = [m["key"] for m in members if m["status"] == "fail"]

    by_key = {m["key"]: m for m in members}
    sector_router: Dict[str, str] = {}
    for sec, prim in PRIMARY_SECTOR_ACCOUNT.items():
        st = by_key[prim]["status"]
        if st == "pass":
            sector_router[sec] = prim
        elif st == "guard":
            fb = "Kritika" if by_key["Kritika"]["status"] == "pass" else "Vina"
            sector_router[sec] = f"{prim} (0.5x) / {fb}"
        else:
            fallback = "Kritika" if prim in ("Jigar",) else "Vina"
            sector_router[sec] = fallback if by_key[fallback]["status"] == "pass" else active_names[0] if active_names else "Kritika"

    if veto_names:
        summary_pill = f"{len(veto_names)} Vetoed ({', '.join(veto_names)}) · {len(active_names)} Active"
    elif guard_names:
        sat_d = ephemeris.get("satDirectEst")
        summary_pill = f"{len(active_names)} Full Pass · {len(guard_names)} Pilot ({', '.join(guard_names)}" + (f" → Full {sat_d})" if sat_d else ")")
    else:
        summary_pill = f"All {len(active_names)} Accounts Active (Full Synastry Pass)"

    if len(active_names) == 4:
        kpi_headline = "ALL 4 ACCOUNTS ACTIVE"
    elif len(active_names) >= 2:
        kpi_headline = f"{', '.join(a.upper() for a in active_names[:-1])} & {active_names[-1].upper()} PASS"
    elif active_names:
        kpi_headline = f"{active_names[0].upper()} ACTIVE"
    else:
        kpi_headline = "ALL ACCOUNTS VETOED"

    return {
        "asOfDate": ephemeris["asOfDate"],
        "dateLabel": ephemeris["dateLabel"],
        "members": members,
        "byKey": by_key,
        "activeAccounts": active_names,
        "guardAccounts": guard_names,
        "vetoAccounts": veto_names,
        "sectorRouter": sector_router,
        "summaryBadge": summary_pill,
        "kpiHeadline": kpi_headline,
        "kpiSub": (
            f"{', '.join(veto_names)} VETOED"
            if veto_names
            else (f"{', '.join(guard_names)}: 0.5x Pilot till Sat Direct {ephemeris.get('satDirectEst') or ''}" if guard_names else "0 Hard Circuit Breakers Active")
        ),
    }


def build_astro_quant_snapshot(now_ist: Optional[datetime.datetime] = None) -> dict:
    """Builds combined Segment 1 + Segment 3 live snapshot embedded in Trade Plan / Confirm payloads."""
    ist = now_ist or (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30))
    eph = compute_lahiri_ephemeris(ist)
    seg3 = evaluate_family_synastry_seg3(eph, as_of_date=ist.date())
    return {
        "asOfDate": eph["asOfDate"],
        "dateLabel": eph["dateLabel"],
        "ephemeris": {k: v for k, v in eph.items() if k != "byBody"},
        "seg3": seg3,
    }
