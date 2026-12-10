#!/usr/bin/env python3
"""Audit catalog integrity without changing historical place identifications."""
import json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent.parent
manifest=json.loads((ROOT/"catalog/sulale_source_manifest.json").read_text(encoding="utf-8"))
paths=manifest.get("paths",[])
report={"source_count":len(paths),"missing":[],"invalid_json":[],"records":0,"with_families":0,"with_registers":0,"missing_location":[],"family_without_register":[],"register_without_family":[],"duplicate_ids":[]}
report["register_quality"]={"placeholder_number":0,"explicit_boa_number":0,"register_without_number":0,"audit_ledger_rows":0}
report["location_triage"]={"audit_ledger":0,"district_level_family_index":0,"historical_place_index":0,"other_missing_location":0}
report["location_quality"]={"placeholder_place_value":0,"unverified_with_place_fields":0,"placeholder_by_source":{},"unverified_by_source":{}}
PLACEHOLDER_NAMES={"TESPİT EDİLEMEMİŞ","BELİRLENEMEDİ","BELİRSİZ","BİLİNMİYOR","ARAŞTIRMA BEKLİYOR","KONTROL BEKLİYOR","EŞLEŞME BEKLİYOR","BELİRTİLMEMİŞ","YOK"}
seen=set()
for rel in paths:
    p=ROOT/rel
    if not p.is_file():
        report["missing"].append(rel);continue
    with p.open(encoding="utf-8") as stream:
        for number,line in enumerate(stream,1):
            if not line.strip():continue
            try:obj=json.loads(line)
            except json.JSONDecodeError:
                report["invalid_json"].append({"path":rel,"line":number});continue
            if not isinstance(obj,dict):continue
            report["records"]+=1
            fam=obj.get("sulaleler") or obj.get("sulale_kayitlari") or obj.get("sulale") or obj.get("SÜLALE ADI (STANDART)")
            reg=obj.get("defterler") or obj.get("DEFTER NO") or obj.get("defter") or obj.get("fon_defter")
            if fam:report["with_families"]+=1
            if reg:report["with_registers"]+=1
            # Separate an actual archive register number from a placeholder.
            # This classification does not change the legacy counters.
            register_text = " ".join(
                str(x) for x in (obj.get("fon_defter"),obj.get("DEFTER NO"),obj.get("defter"))
                if x is not None
            )
            if isinstance(obj.get("defterler"),list):
                register_text += " " + " ".join(
                    str(x.get("defter","")) for x in obj["defterler"]
                    if isinstance(x,dict)
                )
            if "KÜNYE NUMARASI" in register_text.upper() or "TEYİT" in register_text.upper():
                report["register_quality"]["placeholder_number"]+=1
            elif reg and __import__("re").search(r"(?:NFS|TMT|ML\.VRD\.TMT|EV)\.?(?:d\.)?\s*\d+",register_text,__import__("re").IGNORECASE):
                report["register_quality"]["explicit_boa_number"]+=1
            elif reg:
                report["register_quality"]["register_without_number"]+=1
            if rel.endswith("_eksik_yerlesim_kayit_bazli_denetim.ndjson"):
                report["register_quality"]["audit_ledger_rows"]+=1
            # Support both lower-case and upper-case catalog schemas.
            # Do not infer a present-day settlement from a historical kaza.
            has_place = all(
                next((obj.get(key) for key in keys if obj.get(key)), None)
                for keys in (("il","İL"),("ilce","İLÇE"),("koy","KÖY"))
            )
            place_values=[next((obj.get(key) for key in keys if obj.get(key)),None)
                          for keys in (("il","İL"),("ilce","İLÇE"),("koy","KÖY"))]
            if any(str(value or "").strip().upper() in PLACEHOLDER_NAMES for value in place_values):
                report["location_quality"]["placeholder_place_value"]+=1
                bucket=report["location_quality"]["placeholder_by_source"]
                bucket[rel]=bucket.get(rel,0)+1
            if has_place and obj.get("eslesme_kesin") is False:
                report["location_quality"]["unverified_with_place_fields"]+=1
                bucket=report["location_quality"]["unverified_by_source"]
                bucket[rel]=bucket.get(rel,0)+1
            if not has_place and (fam or reg):
                report["missing_location"].append({"path":rel,"line":number})
                if rel.endswith("_eksik_yerlesim_kayit_bazli_denetim.ndjson"):
                    group="audit_ledger"
                elif (not (obj.get("koy") or obj.get("KÖY"))
                      and ("kaza_geneli" in rel.lower() or "kaza geneli" in str(obj.get("aciklama") or "").lower())):
                    group="district_level_family_index"
                elif obj.get("tarihi_karye") or obj.get("tarihi_koy") or obj.get("BELGEDE KARYE"):
                    group="historical_place_index"
                else:
                    group="other_missing_location"
                report["location_triage"][group]+=1
            if fam and not reg:report["family_without_register"].append({"path":rel,"line":number})
            if reg and not fam:report["register_without_family"].append({"path":rel,"line":number})
            uid=obj.get("id")
            if uid:
                key=(rel,str(uid))
                if key in seen:report["duplicate_ids"].append({"path":rel,"id":uid})
                seen.add(key)
# Separate derivative audit-ledger rows from source catalog gaps, without
# dropping them from the legacy all-record counters.
ledger_suffix="_eksik_yerlesim_kayit_bazli_denetim.ndjson"
report["gap_breakdown"]={
    "missing_location_all":len(report["missing_location"]),
    "missing_location_audit_ledger":sum(
        item["path"].endswith(ledger_suffix) for item in report["missing_location"]
    ),
    "missing_location_excluding_audit_ledger":sum(
        not item["path"].endswith(ledger_suffix) for item in report["missing_location"]
    ),
    "family_without_register_excluding_audit_ledger":sum(
        not item["path"].endswith(ledger_suffix) for item in report["family_without_register"]
    ),
    "register_without_family_excluding_audit_ledger":sum(
        not item["path"].endswith(ledger_suffix) for item in report["register_without_family"]
    )
}
out=ROOT/"catalog/catalog_integrity_report.json"
# Compact JSON preserves all audit fields and rows while avoiding repeated whitespace.
out.write_text(json.dumps(report,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
print("Audited",report["source_count"],"sources and",report["records"],"records")
for k in ("missing","invalid_json","missing_location","family_without_register","register_without_family","duplicate_ids"):
    print(k,len(report[k]))
if report["missing"] or report["invalid_json"]:
    raise SystemExit("Catalog integrity failed: missing source or malformed JSON")
