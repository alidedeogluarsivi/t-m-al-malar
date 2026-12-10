#!/usr/bin/env python3
"""Compile all checked-in NFS/TMT family names to a single, source-grounded search feed.
Do not invent locality for any row. Distinct conflicting locality records remain distinct.
"""
import json
import gzip
from family_stats import family_totals
from collections import Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "catalog/sulale_source_manifest.json"
# Full rebuild: catalog includes the unresolved archival family import as well.
OUT = ROOT / "catalog/sulale_tum_arsiv.ndjson"
REPORT = ROOT / "catalog/sulale_tum_arsiv_rapor.json"
EMPTY = {"", "-", "BELİRSİZ", "BİLİNMİYOR", "NULL", "YOK", "NONE"}
def txt(x):
    return " ".join(str(x or "").split()).strip() if not isinstance(x, (list,dict)) else ""
def get(o, keys):
    for k in keys:
        val=txt(o.get(k))
        if val:return val
    return ""
def name_ok(n):
    return bool(n) and n.upper() not in EMPTY and len(n)<130
def families(o):
    names=[]
    for x in o.get("sulaleler",[]) if isinstance(o.get("sulaleler"),list) else []:
        n=txt(x) if isinstance(x,str) else get(x,["sulale","ad","name"]) if isinstance(x,dict) else ""
        if name_ok(n): names.append(n)
    n=get(o,["SÜLALE ADI (STANDART)","STANDART SÜLALE ADI","sulale","sulale_adi","SÜLALE","sülale"])
    if name_ok(n): names.append(n)
    for h in o.get("haneler",[]) if isinstance(o.get("haneler"),list) else []:
        if isinstance(h,dict):
            # A nickname-only label is retained as evidence but must never
            # re-enter the confirmed surname feed through the household field.
            if h.get("okuma_turu") == "LAKAP_DERIVED" or h.get("sulale_kanit_durumu","").startswith("LAKAPTAN"):
                continue
            n=get(h,["sulale","sülale","sulale_adi","sulale_adi_standart"])
            if name_ok(n): names.append(n)
    # Preserve archival nicknames that are not explicit patronymics; do not
    # invent an OĞULLARI suffix without an original OĞLU/OĞULLAR reading.
    import re
    standard=[]
    for name in names:
        value=" ".join(name.upper().split())
        value=re.sub(r"\s*OĞLU$", " OĞULLARI", value)
        value=re.sub(r"\s*OĞULLAR$", " OĞULLARI", value)
        value=re.sub(r"\s*OĞULLARI$", " OĞULLARI", value)
        if value:standard.append(value)
    return list(dict.fromkeys(standard))
def first_defter(o):
    defs=o.get("defterler")
    if isinstance(defs,list):
        references = dict.fromkeys(txt(d.get("defter")) for d in defs if isinstance(d, dict) and txt(d.get("defter")))
        if references:
            return ", ".join(references)
    return get(o,["DEFTER NO","DEFTER NUMARASI","defter","fon_defter","fon_defter_no","nfs_defter","tmt_defter","arsiv_defter_no"])
def first_year(o):
    defs=o.get("defterler")
    if isinstance(defs,list):
        for d in defs:
            if isinstance(d,dict) and txt(d.get("yil")):return txt(d["yil"])
    return get(o,["DEFTER YILI","YIL","yil"])
def first_hane(o):
    return get(o,["HANE NO","hane_no"])
def corrupt_place(value):
    x=txt(value).upper().replace(" ","")
    return x in {"YL","DYL","YDL","YLL","YLI","YIL","Y"} or (len(x)<=3 and x.isalpha() and x not in {"ADA","ÇAM","LÖK","OVA","TUT"})
def is_candidate(o, il, ilce, koy):
    # A historical locality without a confirmed modern match must not be
    # promoted to a verified present-day village simply because names exist.
    if o.get("eslesme_kesin") is False or o.get("tarihi_yerlesim_kaydi") is True:return True
    if not all([il,ilce,koy]) or any(s.upper() in EMPTY for s in [il,ilce,koy]):return True
    if corrupt_place(koy) or corrupt_place(ilce):return True
    check=get(o,["EŞLEŞME DURUMU","DOĞRULAMA","yerlesim_eslesme_durumu","eslesme_durumu"])
    if any(x in check.upper() for x in ["ADAY","BELİRSİZ","KONTROL","ŞÜPHE","BEKLİYOR","DOĞRULANMADI"]):return True
    if any(any(t in txt(x).upper() for t in ["EŞLEŞMESİ KONTROL EDİLECEK","GÜNCEL ADRES DOĞRULAMASI","GÜNCEL YERLEŞİM EŞLEŞMESİ DOĞRULANMADI","AİDİYETİ DOĞRULANMADI","KONTROL BEKLİYOR","EŞLEŞME BEKLİYOR"]) for x in (o.get("durumlar") or []) if isinstance(x,str)):return True
    if "TARİHÎ KAYIT" in koy.upper() and "BEKLİYOR" in koy.upper():return True
    return False
# A source may preserve historic kaza/karye while omitting modern address fields.
# Only reuse an actual, explicitly confirmed modern crosswalk from other catalog rows.
import unicodedata
def name_key(value):
    x=unicodedata.normalize("NFD",txt(value).casefold().replace("ı","i"))
    return "".join(c for c in x if unicodedata.category(c)!="Mn" and c.isalnum())
# Historical kaza spellings recorded with the same administration name.
# Apply this ONLY to the kaza part of a kaza+karye pair, never to village
# names themselves and never to a current province or district.
_KAZA_SPELLINGS = {
    "iskilib": "iskilip",
    "mecidozu": "mecitozu",
    "kengiri": "cankiri",
}
def kaza_key(value):
    key=name_key(value)
    return _KAZA_SPELLINGS.get(key,key)
def existing_modern_match(o):
    if o.get("eslesme_kesin") is False or o.get("tarihi_yerlesim_kaydi") is True:return False
    status=get(o,["EŞLEŞME DURUMU","yerlesim_eslesme_durumu","eslesme_durumu","DOĞRULAMA"])
    return not any(t in status.upper() for t in ["ADAY","BEKLİYOR","BELİRSİZ","DOĞRULANMADI","ŞÜPHE"])
def location(o):
    return (get(o,["İL","il","bugunku_il","guncel_il","guncel_il_adi"]),
            get(o,["İLÇE","ilce","bugunku_ilce","guncel_ilce","guncel_ilce_adi"]),
            get(o,["KÖY","KÖY/KARYE/MAHALLE","koy","bugunku_koy","guncel_koy","guncel_yerlesim"]))
def historic(o):
    # Historical identifiers can be in the root row, a legacy dictionary,
    # or nested NFS/TMT register metadata. Use nested values only where all
    # explicit registers agree on one value, to avoid mixing distinct villages.
    kaza=get(o,["tarihi_kaza","TARİHÎ KAZA","BELGEDE KAZA","kaza"])
    karye=get(o,["tarihi_karye","tarihi_ad","TARİHÎ KARYE","BELGEDE KARYE","TARİHÎ KÖY","TARİHİ KÖY","TARİHÎ KÖY/KARYE","TARİHÎ KÖY ADI","eski_ad","eski_koy_adi"])
    defs=o.get("defterler")
    if isinstance(defs,list):
        pairs=[d for d in defs if isinstance(d,dict)]
        if not kaza:
            kazas={get(d,["tarihi_kaza","TARİHÎ KAZA","kaza"]) for d in pairs}
            kazas.discard("")
            if len({kaza_key(x) for x in kazas})==1 and kazas:kaza=sorted(kazas)[0]
        if not karye:
            karyeler={get(d,["tarihi_karye","tarihi_ad","kayit_adi","TARİHÎ KARYE"]) for d in pairs}
            karyeler.discard("")
            if len({name_key(x) for x in karyeler})==1 and karyeler:karye=sorted(karyeler)[0]
    if not karye and (
        o.get("tarihi_yerlesim_kaydi") is True
        or name_key(get(o,["İLÇE","ilce"])).startswith("tarihi")
    ):
        # The source has explicitly labelled its settlement location as
        # historical. Only in this case may KÖY be treated as old karye.
        karye=get(o,["KÖY","koy","KÖY/KARYE/MAHALLE"])
    return (kaza,karye)
# Strict BOA register identity for linking a historical village when its kaza
# is missing in one source. Never join rows by year or village name alone.
import re
def register_keys(o):
    # Read ALL explicit BOA register references, not just one convenient
    # header. Legacy inventories use NFS.d.. and varied dot/space spelling.
    # Bare numbers are deliberately ignored without a fund code.
    sources=[first_defter(o)]
    defs=o.get("defterler")
    if isinstance(defs,list):
        sources.extend(get(d,["defter","fon_defter","defter_no","defter_numarasi"]) for d in defs if isinstance(d,dict))
    sources.append(get(o,["DEFTER NO","DEFTER NUMARASI","fon_defter","fon_defter_no","nfs_defter","tmt_defter"]))
    keys=set()
    for raw in sources:
        for kind,number in re.findall(r"(NFS\s*\.?\s*d|ML\s*\.?\s*VRD\s*\.?\s*TMT\s*\.?\s*d|D\s*\.?\s*CRD\s*\.?\s*d)\s*\.*\s*(\d+)",raw,flags=re.I):
            fund=name_key(kind)
            if fund in {"nfsd","mlvrdtmtd","dcrdd"}:
                keys.add((fund,number))
    return keys
paths=json.loads(MANIFEST.read_text(encoding="utf-8")).get("paths",[])
# Read the checked-in 2026 present-day muhtarlik hierarchy. It is a
# geographic index, NOT proof that every same-name historic village survived.
# Require an explicitly known present-day province and district, an exact
# unique village/quarter label, and unambiguous administrative context.
official_provinces={}
official_places={}
official_by_name={}
official_root=ROOT/"official-addresses"
official_manifest=official_root/"manifest.json"
if official_manifest.is_file():
    province_names=json.loads(official_manifest.read_text(encoding="utf-8")).get("provinces",{})
    for plate,province in province_names.items():
        p=official_root/(str(plate)+".json")
        if not p.is_file():continue
        try: provincial=json.loads(p.read_text(encoding="utf-8"))
        except (OSError,ValueError):continue
        province_key=name_key(province)
        districts=provincial.get("districts",{})
        official_provinces[province_key]=province
        for district,entry in districts.items():
            dkey=name_key(district)
            for label in (entry.get("muhtarliklar") or {}):
                base=label
                for suffix in (" MAHALLESİ"," KÖYÜ"):
                    if base.upper().endswith(suffix):
                        base=base[:-len(suffix)]
                        break
                value=(province,district,base,"")
                official_places.setdefault((province_key,dkey,name_key(base)),set()).add(value)
                official_by_name.setdefault(name_key(base),set()).add(value)
            for parent,children in (entry.get("baglilar") or {}).items():
                main=parent
                for suffix in (" MAHALLESİ"," KÖYÜ"):
                    if main.upper().endswith(suffix):
                        main=main[:-len(suffix)]
                        break
                for child in children:
                    name=child if isinstance(child,str) else get(child,["name"]) if isinstance(child,dict) else ""
                    if not name:continue
                    base=name
                    for suffix in (" MEVKİİ"," MAHALLESİ"," MEZRASI"," YAYLASI"," OBASI"," KÖYÜ"):
                        if base.upper().endswith(suffix):
                            base=base[:-len(suffix)]
                            break
                    value=(province,district,main,name)
                    official_places.setdefault((province_key,dkey,name_key(base)),set()).add(value)
                    official_by_name.setdefault(name_key(base),set()).add(value)
crosswalk={}
register_crosswalk={}
kaza_modern_areas={}
for rel in paths:
    p=ROOT/rel
    if not p.is_file():continue
    with p.open(encoding="utf-8-sig") as reader:
        for line in reader:
            try:o=json.loads(line)
            except (ValueError,TypeError):continue
            if not isinstance(o,dict) or not existing_modern_match(o):continue
            il,ilce,koy=location(o)
            kaza,karye=historic(o)
            if not (il and ilce and koy and karye):continue
            # The strict kaza+karye crosswalk requires both historic labels.
            if kaza:
                crosswalk.setdefault((kaza_key(kaza),name_key(karye)),set()).add((il,ilce,koy))
                pk=name_key(il)
                if pk in official_provinces and (pk,name_key(ilce),name_key(koy)) in official_places:
                    kaza_modern_areas.setdefault(kaza_key(kaza),set()).add((pk,name_key(ilce)))
            # A verified modern location with exact BOA register and historical
            # karye remains useful when the source omitted its kaza. Conflicting
            # kaza identifiers are still filtered during candidate lookup.
            for register in register_keys(o):
                register_crosswalk.setdefault((register,name_key(karye)),set()).add((il,ilce,koy,kaza_key(kaza)))
seen={}
records=[]
report={"files":{},"source_rows":0,"family_mentions":0,"export_rows":0,"candidate":0,"source_missing":[],"recovered_current_matches":0,"historic_provenance_rows":0}
for rel in paths:
    p=ROOT/rel
    if not p.is_file():
        report["source_missing"].append(rel)
        continue
    file_count=0
    for lineno,line in enumerate(p.read_text(encoding="utf-8-sig").splitlines(),1):
        if not line.strip():continue
        try:o=json.loads(line)
        except json.JSONDecodeError:continue
        if not isinstance(o,dict) or "_summary" in o:continue
        report["source_rows"]+=1
        names=families(o)
        if not names:continue
        il,ilce,koy=location(o)
        tarih_kaza,tarih_karye=historic(o)
        recovered=False
        # Some source catalogues explicitly store an OLD province or district.
        # Replace these only with a uniquely verified historic kaza+karye match.
        historic_address = bool(
            o.get("tarihi_yerlesim_kaydi") is True
            or name_key(ilce).startswith("tarihi")
            or (il and name_key(il) in {"bozok","hudavendigar","kengiri"})
        )
        def compatible_modern(mi,md,mv):
            if historic_address:
                return bool(tarih_kaza and tarih_karye)
            return ((not il or name_key(il)==name_key(mi))
                    and (not ilce or name_key(ilce)==name_key(md))
                    and (not koy or name_key(koy) in {name_key(tarih_karye),name_key(mv)}))
        if tarih_kaza and tarih_karye:
            # A single independently recorded modern equivalent of the SAME
            # historical kaza + karye can also settle candidate-only rows.
            # Never replace a contradictory modern address, or infer from a
            # village name without its historical administrative context.
            matches=crosswalk.get((kaza_key(tarih_kaza),name_key(tarih_karye)),set())
            if len(matches)==1:
                mi,md,mv=next(iter(matches))
                if compatible_modern(mi,md,mv):
                    if historic_address or (not (il and ilce and koy)) or is_candidate(o,il,ilce,koy):
                        il,ilce,koy=mi,md,mv
                        recovered=True
        if not recovered and tarih_karye:
            # Reuse a modern address only when exactly one is evidenced by
            # the same BOA register AND the same historical village name.
            register_matches=set()
            for register in register_keys(o):
                register_matches.update(register_crosswalk.get((register,name_key(tarih_karye)),set()))
            if tarih_kaza:
                # Unknown historical kaza in confirmed row is not proof of a
                # conflict when the BOA register and karye are identical.
                register_matches={m for m in register_matches if not m[3] or m[3]==kaza_key(tarih_kaza)}
            modern_matches={(m[0],m[1],m[2]) for m in register_matches}
            if len(modern_matches)==1:
                mi,md,mv=next(iter(modern_matches))
                if compatible_modern(mi,md,mv):
                    if historic_address or (not (il and ilce and koy)) or is_candidate(o,il,ilce,koy):
                        il,ilce,koy=mi,md,mv
                        recovered=True
        # A conservative whole-country pass over current village/quarter
        # names. Never infer a province or district from the village name.
        official_child=""
        if not recovered and is_candidate(o,il,ilce,koy) and tarih_karye and register_keys(o):
            province_key=name_key(il)
            possible_district=name_key(ilce)
            modern_province=official_provinces.get(province_key)
            # Historical-only district labels cannot be treated as current.
            if modern_province and not historic_address:
                options=official_places.get((province_key,possible_district,name_key(tarih_karye)),set())
                # A family may have the old KÖY label but a modern village
                # name should only be assumed if it is explicitly identical.
                if len(options)==1 and (
                    not koy or name_key(koy)==name_key(tarih_karye)
                    or any(name_key(koy)==name_key(x) for x in [next(iter(options))[2],next(iter(options))[3]])
                ):
                    mi,md,mv,child_place=next(iter(options))
                    il,ilce,koy=mi,md,mv
                    official_child=child_place
                    recovered=True
                    report["official_exact_recovered"]=report.get("official_exact_recovered",0)+len(names)
        if not recovered and historic_address and tarih_kaza and tarih_karye and register_keys(o):
            # A historic kaza can cover several CURRENT districts. Compare
            # only inside areas evidenced by other verified archival cards,
            # and only when precisely one present-day settlement matches.
            allowed_areas=kaza_modern_areas.get(kaza_key(tarih_kaza),set())
            choices={
                option for option in official_by_name.get(name_key(tarih_karye),set())
                if (name_key(option[0]),name_key(option[1])) in allowed_areas
                and (name_key(il) not in official_provinces or name_key(option[0])==name_key(il))
            }
            if len(choices)==1:
                mi,md,mv,child_place=next(iter(choices))
                il,ilce,koy=mi,md,mv
                official_child=child_place
                recovered=True
                report["official_historic_kaza_recovered"]=report.get("official_historic_kaza_recovered",0)+len(names)
        # A known historic kaza identifies the archival provenance, not a modern district.
        # Keep historical village visible in the dictionary without inventing today's location.
        if not koy and tarih_karye:koy=tarih_karye
        if not il and name_key(tarih_kaza)=="bafra":il="SAMSUN"
        child=get(o,["KÖY ALTI YERLEŞİMİ","KÖY ALTI","BAĞLI MAHALLE","koy_alti_yerlesimi","koy_alti","bagli_mahalle","mezra","ciftlik"]) or official_child
        sokak=get(o,["SOKAK","SOKAK ADI","sokak_adi","sokak"])
        cadde=get(o,["CADDE","CADDE ADI","cadde_adi","cadde"])
        defter=first_defter(o)
        year=first_year(o)
        hane=first_hane(o)
        candidate=(is_candidate(o,il,ilce,koy) and not recovered) or (bool(tarih_kaza and tarih_karye) and not recovered and not all(location(o)))
        source=get(o,["KAYNAK PDF","ARŞİV PDF NO"])
        explicit_candidates=set(txt(x).casefold() for x in o.get("overlayCandidates",[]) if isinstance(x,str))
        for name in names:
            # Reused historical indexes retain this plural source spelling.
            if il.upper().replace("İ","I")=="SIVAS" and name.upper()=="KÖSEMAHMUDLAR":
                name="KÖSEMAHMUD OĞULLARI"
            family_candidate=candidate or name.casefold() in explicit_candidates
            report["family_mentions"]+=1
            report["recovered_current_matches"]+=int(recovered)
            report["historic_provenance_rows"]+=int(bool(tarih_kaza or tarih_karye))
            key=(il.casefold(),ilce.casefold(),koy.casefold(),child.casefold(),name.casefold(),defter,hane)
            if key in seen:
                previous=records[seen[key]]
                if previous["EŞLEŞME DURUMU"].startswith("ADAY") and not family_candidate:
                    previous["EŞLEŞME DURUMU"]="KAYNAKTAKİ YERLEŞİM"
                    report["candidate"]-=1
                continue
            seen[key]=len(records)
            # Only archive-derived names and directly recorded location metadata.
            row={"SÜLALE ADI (STANDART)":name,"İL":il,"İLÇE":ilce,"KÖY":koy,
                 "KÖY ALTI":child,"SOKAK":sokak,"CADDE":cadde,
                 "DEFTER NO":defter,"DEFTER YILI":year,"HANE NO":hane,
                 "KAYNAK PDF":source,"KAYNAK DOSYA":rel,
                 "TARİHÎ KAZA":tarih_kaza,"TARİHÎ KARYE":tarih_karye,
                 "TARİHÎ SANCAK":get(o,["tarihi_sancak","TARİHÎ SANCAK","sancak"]),
                 "EŞLEŞME DURUMU":"ADAY — GÜNCEL YERLEŞİM DOĞRULANMADI" if family_candidate else "KAYNAKTAKİ YERLEŞİM"}
            records.append(row)
            file_count+=1
            report["candidate"]+=family_candidate
    report["files"][rel]=file_count
# Reconcile legacy candidate entries with independently confirmed rows that
# already identify the exact same modern province/district/village AND family.
# This changes a confidence flag, not a historical name or a coordinate.
# Different family names, different localities, and conflicting historical
# kaza/karye remain separate candidates.
verified_family_places={}
for row in records:
    if row["EŞLEŞME DURUMU"].startswith("ADAY"):continue
    il,ilce,koy=(row["İL"],row["İLÇE"],row["KÖY"])
    if not all([il,ilce,koy]) or corrupt_place(ilce) or corrupt_place(koy):continue
    key=tuple(name_key(v) for v in (il,ilce,koy,row["SÜLALE ADI (STANDART)"]))
    verified_family_places.setdefault(key,[]).append(row)
promoted=0
for row in records:
    if not row["EŞLEŞME DURUMU"].startswith("ADAY"):continue
    il,ilce,koy=(row["İL"],row["İLÇE"],row["KÖY"])
    if not all([il,ilce,koy]) or corrupt_place(ilce) or corrupt_place(koy):continue
    key=tuple(name_key(v) for v in (il,ilce,koy,row["SÜLALE ADI (STANDART)"]))
    for confirmed in verified_family_places.get(key,[]):
        a=(kaza_key(row["TARİHÎ KAZA"]),name_key(row["TARİHÎ KARYE"]))
        b=(kaza_key(confirmed["TARİHÎ KAZA"]),name_key(confirmed["TARİHÎ KARYE"]))
        if any(x and y and x!=y for x,y in zip(a,b)):continue
        row["EŞLEŞME DURUMU"]="AYNI SÜLALE VE GÜNCEL KÖY BAĞIMSIZ KAYITLA EŞLEŞTİ"
        report["candidate"]-=1
        promoted+=1
        break
report["promoted_by_verified_family_place"]=promoted
# A distinct confirmed family can independently establish that the historical
# source's proposed present-day address is a real, already-linked village.
# This pass does not assert a kinship relationship; it validates only location.
# Require the candidate's current province/district/village to be identical,
# plus agreement of every supplied historical administrative name.
verified_places={}
for row in records:
    if row["EŞLEŞME DURUMU"].startswith("ADAY"):continue
    il,ilce,koy=(row["İL"],row["İLÇE"],row["KÖY"])
    if not all([il,ilce,koy]) or corrupt_place(ilce) or corrupt_place(koy):continue
    key=tuple(name_key(v) for v in (il,ilce,koy))
    verified_places.setdefault(key,[]).append(row)
promoted_place=0
for row in records:
    if not row["EŞLEŞME DURUMU"].startswith("ADAY"):continue
    il,ilce,koy=(row["İL"],row["İLÇE"],row["KÖY"])
    if not all([il,ilce,koy]) or corrupt_place(ilce) or corrupt_place(koy):continue
    key=tuple(name_key(v) for v in (il,ilce,koy))
    oldkaza=kaza_key(row["TARİHÎ KAZA"])
    oldkarye=name_key(row["TARİHÎ KARYE"])
    # Do not upgrade a record whose locality was only a historic gazetteer
    # without any modern administrative evidence.
    for confirmed in verified_places.get(key,[]):
        ckaza=kaza_key(confirmed["TARİHÎ KAZA"])
        ckarye=name_key(confirmed["TARİHÎ KARYE"])
        if oldkaza and not ckaza:continue
        if oldkarye and not ckarye:continue
        if oldkaza and oldkaza!=ckaza:continue
        if oldkarye and oldkarye!=ckarye:continue
        if not (oldkaza or oldkarye):continue
        row["EŞLEŞME DURUMU"]="AYNI TARİHÎ YERLEŞİM VE GÜNCEL KÖY BAĞIMSIZ KAYITLA EŞLEŞTİ"
        report["candidate"]-=1
        promoted_place+=1
        break
report["promoted_by_verified_historical_place"]=promoted_place
# The unresolved count covers candidate *family-place links*, not distinct
# villages. Publish a reproducible reason breakdown to guide future research.
unresolved_reasons=Counter()
unresolved_sources=Counter()
for row in records:
    if not row["EŞLEŞME DURUMU"].startswith("ADAY"):continue
    il,ilce,koy=(row["İL"],row["İLÇE"],row["KÖY"])
    if not il or not ilce or not koy:
        reason="GÜNCEL İL/İLÇE/KÖY ALANI EKSİK"
    elif corrupt_place(ilce) or corrupt_place(koy):
        reason="BOZUK VEYA EKSİK YER ADI"
    elif not row["TARİHÎ KAZA"] and not row["TARİHÎ KARYE"]:
        reason="TARİHÎ KAZA VE KARYE BİLGİSİ EKSİK"
    elif not row["DEFTER NO"]:
        reason="BOA DEFTER NUMARASI EKSİK"
    else:
        reason="KAYNAKTA ADAY/ÇELİŞKİLİ YERLEŞİM"
    unresolved_reasons[reason]+=1
    unresolved_sources[row["KAYNAK DOSYA"]]+=1
report["unresolved_reasons"]=dict(unresolved_reasons.most_common())
report["unresolved_top_sources"]=dict(unresolved_sources.most_common(25))
# Audit the unresolved *records*, with original historical evidence and
# provenance visible, so future passes can research each missing locality.
# Preserve this information in the report, not as invented modern map pins.
unresolved_localities={}
for row in records:
    if not row["EŞLEŞME DURUMU"].startswith("ADAY"):continue
    k=(row["KAYNAK DOSYA"],row["TARİHÎ KAZA"],row["TARİHÎ KARYE"],
       row["İL"],row["İLÇE"],row["KÖY"])
    unresolved_localities[k]=unresolved_localities.get(k,0)+1
report["unresolved_distinct_localities"]=len(unresolved_localities)
report["unresolved_top_localities"]=[
    {"source":k[0],"historic_kaza":k[1],"historic_karye":k[2],
     "recorded_il":k[3],"recorded_ilce":k[4],"recorded_koy":k[5],
     "family_place_links":n}
    for k,n in sorted(unresolved_localities.items(),key=lambda x:(-x[1],x[0]))[:50]
]
report["export_rows"]=len(records)
report["family_stats"]=family_totals(records)
records.sort(key=lambda r:tuple(str(r.get(k) or "") for k in ["İL","İLÇE","KÖY","SÜLALE ADI (STANDART)","DEFTER NO"]))
# Keep the compiled dataset as one deterministic compressed copy.
# Raw NFS/TMT source catalogues remain intact and can rebuild this output.
with (ROOT / "catalog/sulale_tum_arsiv.ndjson.gz").open("wb") as binary:
    with gzip.GzipFile(fileobj=binary, mode="wb", filename="", compresslevel=9, mtime=0) as compressed:
        for row in records:
            compressed.write((json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8"))
REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k!="files"},ensure_ascii=False))


# Country-wide province -> district -> village -> family directory.
# This is used by the actual village cards, not only by the surname dictionary.
import unicodedata
def norm_key(value):
    x=unicodedata.normalize("NFD",txt(value).casefold().replace("ı","i"))
    return "".join(c for c in x if unicodedata.category(c)!="Mn").upper()
PLATES=json.loads((ROOT/"official-addresses/manifest.json").read_text(encoding="utf-8"))["provinces"]
PLATE_BY_NAME={norm_key(name):plate for plate,name in PLATES.items()}
PROVINCIAL={}
missing_province=[]
for row in records:
    province,district,village=(txt(row.get(x)) for x in ("İL","İLÇE","KÖY"))
    if not province or not district or not village or corrupt_place(district) or corrupt_place(village):continue
    plate=PLATE_BY_NAME.get(norm_key(province))
    if not plate:
        missing_province.append((province,district,village))
        continue
    target=PROVINCIAL.setdefault(plate,{"province":PLATES[plate],"districts":{}})
    cell=target["districts"].setdefault(norm_key(district),{}).setdefault(norm_key(village),{
        "name":village,"families":[],"candidate_families":[],"defterler":[],"sources":[]})
    family=txt(row.get("SÜLALE ADI (STANDART)"))
    if row.get("EŞLEŞME DURUMU","").startswith("ADAY"):
        if family not in cell["candidate_families"] and family not in cell["families"]:cell["candidate_families"].append(family)
    else:
        if family not in cell["families"]:cell["families"].append(family)
        if family in cell["candidate_families"]:cell["candidate_families"].remove(family)
    d=txt(row.get("DEFTER NO"))
    if d and d not in cell["defterler"]:cell["defterler"].append(d)
    src=txt(row.get("KAYNAK DOSYA"))
    if src and src not in cell["sources"]:cell["sources"].append(src)
TARGET=ROOT/"catalog/il_koy_sulale"
TARGET.mkdir(parents=True,exist_ok=True)
province_summary={}
for plate,content in PROVINCIAL.items():
    for district,villages in content["districts"].items():
        for v in villages.values():
            v["families"].sort()
            v["candidate_families"].sort()
    province_summary[plate]={"il":content["province"],"ilce":len(content["districts"]),
                             "koy":sum(map(len,content["districts"].values())),
                             "confirmed_family_places":sum(len(v["families"]) for d in content["districts"].values() for v in d.values()),
                             "candidate_family_places":sum(len(v["candidate_families"]) for d in content["districts"].values() for v in d.values())}
    (TARGET/(plate+".json")).write_text(json.dumps(content,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
(TARGET/"manifest.json").write_text(json.dumps({"source_count":len(paths),"province_count":len(PROVINCIAL),"provinces":province_summary,"unmapped_province_count":len(missing_province),"unmapped_province_examples":sorted(set(missing_province))[:30]},ensure_ascii=False,indent=2),encoding="utf-8")
print("Village-to-family overlays:",len(PROVINCIAL),"provinces; unresolved province rows:",len(missing_province))
# Publish each province separately so villages open quickly.


# One lightweight confirmed village-family feed for map, search, and full inventory.
# Only the confirmed families from the province overlays enter sulaleler.
COMMON=ROOT/"catalog/sulale_koy_ortak.ndjson"
rows_common=[]
for plate,content in sorted(PROVINCIAL.items()):
    for district,villages in sorted(content["districts"].items()):
        for vkey,v in sorted(villages.items()):
            confirmed=list(dict.fromkeys(v.get("families",[])))
            candidates=list(dict.fromkeys(v.get("candidate_families",[])))
            if not confirmed and not candidates:
                continue
            rows_common.append({
                "id":"toplu-sulale|"+plate+"|"+district+"|"+vkey,
                "il":content["province"],
                "ilce":district,
                "koy":v["name"],
                "sulaleler":confirmed,
                "overlayCandidates":candidates,
                "defterler":[{"tur":"NÜFUS / TEMETTUAT KAYNAK DİZİNİ","defter":d} for d in v.get("defterler",[]) if d],
                "kaynak_dosyalari":v.get("sources",[]),
                "haneler":[],
                "durumlar":["KAYNAK DOSYALARINDAN KÖY BAZINDA DERLENDİ; DOĞRULANMAYAN EŞLEŞMELER AYRI TUTULDU."],
                "arsiv_karti":True
            })
COMMON.write_text("".join(json.dumps(o,ensure_ascii=False,separators=(",",":"))+"\n" for o in rows_common),encoding="utf-8")
print("Unified village-family feed:",len(rows_common),"villages",sum(len(r["sulaleler"]) for r in rows_common),"confirmed links")

