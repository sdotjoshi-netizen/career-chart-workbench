# 06_ENGINE_v7: self-sufficient engine for 10_RULES_v9 (working copy rev 125): all sections audited against the text; Section 9 scoring per planet (M and J count FTS, E1 adds the FTW count); GOV-12 (four Sun-aspect items); Gaja Kesari needs an aspect BY a benefic; CLS gate ODD greater than 0; the Section 16 libraries (C-1 houses, C-2 43 entries) embedded with the splitting rule and Section 15 exclusions; professions of sets A to E, keyword recurrence (CNV-02) and report() included.\n# 06_ENGINE_v6: v5 plus ODD-36 (Mars exalted or in own sign, -0.5; 10_RULES_v9 working copy rev 124).
# 06_ENGINE_v5: v4 with the 35-item ODD method (ODD-01 to ODD-35) and the CLS gate ODD greater than 5 (10_RULES_v9 Sections 8 and 10, working copy rev 123). Everything else is as in v4.
# 06_ENGINE_v4: calculation engine for the Career-Chart rulebook, 10_RULES_v9 rules. Changes from v3 are listed in 01_CHANGE_LOG_v6 (entries 031 onward): Moon FTS at 120 deg or more; sambandha narrowed and scored (component 8); Gaja Kesari, Budha-Aditya cap and own-house lord rule in house strength; EDU-17 asked from the user (edu17 input); EDU-11 retired; SP-07/GOV-11 penalties; Pravrajya routes e-g and +1 CLS; involvement list; W-F1 gate retired and W-F2 to W-F8 rescored; profession sets A to E (no ranking).
# 06_ENGINE_v3: calculation engine for the Career-Chart rulebook. Changes from v1: parivartana is no longer a generic planet-planet link (it counts only where a test names it); the yogakaraka house point applies to any planet ruling a kendra and a different trikona.
# Encodes 04_RULEBOOK_CHART_FACTS v2 (chart facts) and 10_RULES_v8 working copy rev 2526 (scores and profession selection).
# Not covered (judgement steps done by the model): splitting source entries, composites, 2/1/0 fit scoring, final profession prediction.
# Use: analyze(inp, declinations=None, edu17=None) where edu17 is the user's EDU-17 answer, 'Y' or 'N' (None counts as N) where inp = dict(birth=datetime, pos={point:(sign_no, degrees)}, retro={planet:"Y"/"N"}).
# Self-test: run this file; it checks the TRIAL chart against its expected values.
import math
from datetime import datetime, timedelta

SIGNS = ["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"]
LORD = {1:"Mars",2:"Venus",3:"Mercury",4:"Moon",5:"Sun",6:"Mercury",7:"Venus",8:"Mars",9:"Jupiter",10:"Saturn",11:"Saturn",12:"Jupiter"}
OWN = {"Sun":[5],"Moon":[4],"Mars":[1,8],"Mercury":[3,6],"Jupiter":[9,12],"Venus":[2,7],"Saturn":[10,11]}
EXALT = {"Sun":1,"Moon":2,"Mars":10,"Mercury":6,"Jupiter":4,"Venus":12,"Saturn":7}
DEBIL = {"Sun":7,"Moon":8,"Mars":4,"Mercury":12,"Jupiter":10,"Venus":6,"Saturn":1}
NAK = ["Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Moola","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada","Uttara Bhadrapada","Revati"]
DASHA_SEQ = ["Ketu","Venus","Sun","Moon","Mars","Rahu","Jupiter","Saturn","Mercury"]
DASHA_YRS = {"Ketu":7,"Venus":20,"Sun":6,"Moon":10,"Mars":7,"Rahu":18,"Jupiter":16,"Saturn":19,"Mercury":17}
MOVABLE=[1,4,7,10]; FIXED=[2,5,8,11]; DUAL=[3,6,9,12]

def dms(s):
    p=[float(x) for x in s.split(":")]
    while len(p)<3: p.append(0)
    return p[0]+p[1]/60+p[2]/3600
def fmt_dms(d):
    t=round(d*3600); return f"{t//3600}°{(t%3600)//60:02d}'{t%60:02d}\""
def lon(sign,deg): return (sign-1)*30+deg
def sign_of(l): return int(l//30)%12+1
def deg_in(l): return l%30
def dignity(pl,sign):
    if pl not in OWN: return ""
    out=[]
    if sign==EXALT[pl]: out.append("Exalted")
    if sign in OWN[pl]: out.append("Own Sign")
    if sign==DEBIL[pl]: out.append("Debilitated")
    return ", ".join(out)
def nak(l):
    w=360/27; n=int(l//w); pada=int((l-n*w)//(w/4))+1
    return n+1,NAK[n],pada
def d9(l):
    s=sign_of(l); d=deg_in(l); w=30/9; part=int(d//w)+1
    start = s if s in MOVABLE else ((s+8-1)%12+1 if s in FIXED else (s+4-1)%12+1)
    ns=(start-1+part-1)%12+1
    return part,ns,(d%w)/w*30
def d24(l):
    s=sign_of(l); d=deg_in(l); w=1.25; part=int(d//w)+1
    start = 5 if s%2==1 else 4
    ns=(start-1+part-1)%12+1
    return part,ns,(d%w)/w*30
def elong(a,b):
    x=abs(a-b)%360; return 360-x if x>180 else x

def run(inp):
    pts={}
    for k in ["Ascendant","Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn"]:
        s,dg=inp["pos"][k]; pts[k]=lon(s,dg)
    if "Rahu" in inp["pos"]:
        s,dg=inp["pos"]["Rahu"]; pts["Rahu"]=lon(s,dg); pts["Ketu"]=(pts["Rahu"]+180)%360
    else:
        s,dg=inp["pos"]["Ketu"]; pts["Ketu"]=lon(s,dg); pts["Rahu"]=(pts["Ketu"]+180)%360
    order=["Ascendant","Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"]
    asc=sign_of(pts["Ascendant"])
    house=lambda l:(sign_of(l)-asc)%12+1
    t1=[]
    for k in order:
        l=pts[k]; n,nm,pd=nak(l)
        el=elong(l,pts["Sun"]) if k in ["Moon","Mars","Mercury","Jupiter","Venus","Saturn"] else None
        comb = ""
        if k in ["Mars","Mercury","Jupiter","Venus","Saturn"]: comb = "Yes" if el<=6.5 else "No"
        t1.append(dict(pt=k,sign_no=sign_of(l),sign=SIGNS[sign_of(l)-1],deg=fmt_dms(deg_in(l)),lon=round(l,2),house=house(l),nak=f"{nm}",pada=pd,retro=inp["retro"].get(k,"") if k not in ("Ascendant","Sun","Moon") else "",elong=None if el is None else round(el,2),combust=comb,dig=dignity(k,sign_of(l)) if k!="Ascendant" else ""))
    # war
    five=["Mars","Mercury","Jupiter","Venus","Saturn"]; war=[]
    for i in range(5):
        for j in range(i+1,5):
            if elong(pts[five[i]],pts[five[j]])<=1.0: war.append((five[i],five[j]))
    houses=[(i,SIGNS[(asc+i-2)%12],LORD[(asc+i-2)%12+1]) for i in range(1,13)]
    asp={}
    for k in order[1:]:
        h=house(pts[k]); f=lambda n:(h+n-2)%12+1
        if k in("Rahu","Ketu"): hs=[f(5),f(9)]
        else:
            hs=[f(7)]
            if k=="Mars": hs+= [f(4),f(8)]
            if k=="Jupiter": hs+=[f(5),f(9)]
            if k=="Saturn": hs+=[f(3),f(10)]
        asp[k]=sorted(hs)
    # D9, D24
    t2=[];t3=[]
    lag24=d24(pts["Ascendant"])[1]
    for k in order:
        l=pts[k]; p,ns,dg=d9(l)
        t2.append(dict(pt=k,d1=sign_of(l),d1deg=fmt_dms(deg_in(l)),part=p,d9no=ns,d9=SIGNS[ns-1],d9deg=round(dg,1),dig=dignity(k,ns) if k!="Ascendant" else ""))
        p,ns,dg=d24(l)
        t3.append(dict(pt=k,d1=sign_of(l),d1deg=fmt_dms(deg_in(l)),part=p,d24no=ns,d24=SIGNS[ns-1],d24deg=round(dg,1),house=(ns-lag24)%12+1,dig=dignity(k,ns) if k!="Ascendant" else ""))
    # dasha
    birth=inp["birth"]; ml=pts["Moon"]; n,_,_=nak(ml); w=360/27
    frac=(ml-(n-1)*w)/w
    first=DASHA_SEQ[(n-1)%9]; yr=365.25
    dur=DASHA_YRS[first]; elapsed=dur*frac; bal=dur-elapsed
    rows=[]; start=birth-timedelta(days=elapsed*yr); end=birth+timedelta(days=bal*yr)
    rows.append((first,start,end,dur,round(bal,4)))
    idx=(DASHA_SEQ.index(first)+1)%9; limit=birth+timedelta(days=120*yr)
    cur=end
    while cur<limit:
        lord=DASHA_SEQ[idx]; d=DASHA_YRS[lord]; e=cur+timedelta(days=d*yr)
        if e>limit: e=limit
        rows.append((lord,cur,e,round((e-cur).days/yr,2),None)); cur=e; idx=(idx+1)%9
    return dict(pts=pts,t1=t1,war=war,houses=houses,asp=asp,t2=t2,t3=t3,dasha=rows,moon_n=n,frac=frac,balance=bal,first=first)

# 06_ENGINE stage A: links, dignity (FTS/FTW/PW/NS), yogas, house strength.  Encodes 10_RULES_v8 Sections 2 to 6.
from datetime import timedelta
PL=["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"]
REAL=PL[:7]; NODES=["Rahu","Ketu"]
KENDRA=[1,4,7,10]; TRIKONA=[1,5,9]; DUSTHANA=[6,8,12]
BENEFICS=["Venus","Jupiter","Mercury","Moon"]
MALEFICS=["Sun","Mars","Saturn","Rahu","Ketu"]
FIVE=["Mars","Mercury","Jupiter","Venus","Saturn"]
DIGBALA={"Sun":10,"Mars":10,"Moon":4,"Venus":4,"Mercury":1,"Jupiter":1,"Saturn":7}

class Ctx: pass

def build(inp, declinations=None):
    f=run(inp); c=Ctx(); c.f=f; c.inp=inp
    c.asc=sign_of(f["pts"]["Ascendant"])
    c.sign={p:sign_of(f["pts"][p]) for p in PL}
    c.house={p:(c.sign[p]-c.asc)%12+1 for p in PL}
    c.lordh={h:LORD[(c.asc+h-2)%12+1] for h in range(1,13)}
    c.owned={p:[h for h in range(1,13) if c.lordh[h]==p] for p in PL}
    c.asp={p:set(f["asp"][p]) for p in PL}
    c.retro={p:inp["retro"].get(p,"N") for p in PL}
    c.elong={x["pt"]:x["elong"] for x in f["t1"] if x["elong"] is not None}
    c.combust={x["pt"]:x["combust"] for x in f["t1"]}
    c.d9={x["pt"]:x["d9no"] for x in f["t2"]}
    c.d24={x["pt"]:x["d24no"] for x in f["t3"]}
    c.d24house={x["pt"]:x["house"] for x in f["t3"]}
    c.d24lag=c.d24["Ascendant"]
    c.d24nodes_ignored = (c.d24["Rahu"]==c.d24["Ketu"])
    c.war_pairs=f["war"]; c.war_losers=set()
    if c.war_pairs:
        if not declinations: raise ValueError("planetary war flagged: declinations needed for "+str(c.war_pairs))
        for a,b in c.war_pairs:
            c.war_losers.add(a if abs(declinations[a])>abs(declinations[b]) else b)
    c.dasha=f["dasha"]
    return c

def occupants(c,h): return [p for p in PL if c.house[p]==h]
def influences_house(c,p,h): return c.house[p]==h or h in c.asp[p]
def assoc(c,a,b): return a!=b and c.house[a]==c.house[b]
def mutual_aspect(c,a,b): return a!=b and c.house[b] in c.asp[a] and c.house[a] in c.asp[b]
def parivartana_pair(c,a,b):
    return a!=b and a in REAL and b in REAL and c.sign[a] in OWN[b] and c.sign[b] in OWN[a]
def sambandha_causer(c,p):
    """returns dispositor q if p forms a sambandha with the lord of its sign, else None"""
    if p in NODES: return None
    q=LORD[c.sign[p]]
    if q==p: return None
    if assoc(c,p,q) or c.house[q] in c.asp[p]: return q
    return None
def sambandha_pair(c,a,b):
    return (sambandha_causer(c,a)==b) or (sambandha_causer(c,b)==a)
def planet_link(c,a,b):
    return a!=b and (assoc(c,a,b) or mutual_aspect(c,a,b) or sambandha_pair(c,a,b))   # parivartana is a house link (LNK-01); tests that name it call parivartana_pair
def planet_house_link(c,p,h):
    return influences_house(c,p,h) or c.lordh[h]==p          # LNK-06 default
def house_link(c,ha,hb,sambandha=True):
    if ha==hb: return False
    l1,l2=c.lordh[ha],c.lordh[hb]
    if l1!=l2:
        if parivartana_pair(c,l1,l2) and {c.house[l1],c.house[l2]}=={ha,hb}: return True
        if assoc(c,l1,l2) or mutual_aspect(c,l1,l2): return True
    if sambandha:
        for p in REAL:
            q=sambandha_causer(c,p)
            if q is not None:
                for h in c.owned[p]:
                    if {c.house[p],h}=={ha,hb}: return True
    return False
def linked_HL(c,x,y):
    """x,y = house numbers; tests 'xH/xL is linked with yH/yL' (any combination)"""
    lx,ly=c.lordh[x],c.lordh[y]
    if house_link(c,x,y): return True
    if lx!=ly and planet_link(c,lx,ly): return True
    if lx!=ly and (influences_house(c,lx,y) or influences_house(c,ly,x)): return True
    return False

# ---- dignity
def dig_bala(c,p): return p in DIGBALA and c.house[p]==DIGBALA[p]
def eclipsed_sun(c):
    return any(c.house[n]==c.house["Sun"] and c.house["Moon"]==c.house["Sun"] for n in NODES)
def eclipsed_moon(c):
    opp=(c.house["Moon"]+6-1)%12+1
    return any(c.house[n]==c.house["Moon"] for n in NODES) and c.house["Sun"]==opp
def fts_list(c,p):
    out=[]
    if p in NODES: return out
    s=c.sign[p]
    if s==EXALT[p]: out.append("exalted")
    if s in OWN[p]: out.append("own")
    if c.retro[p]=="Y": out.append("retro")
    if dig_bala(c,p): out.append("dig")
    if p=="Moon" and c.elong["Moon"]>=120: out.append("moon>=120")
    return out
def ftw_list(c,p):
    out=[]
    if p in NODES: return out
    if c.sign[p]==DEBIL[p]: out.append("debilitated")
    if p in FIVE and p!="Mercury" and c.combust[p]=="Yes": out.append("combust")
    if p in c.war_losers: out.append("lost war")
    if p=="Moon":
        if c.elong["Moon"]<=45: out.append("moon<=45")
        if eclipsed_moon(c): out.append("eclipsed")
    if p=="Sun" and eclipsed_sun(c): out.append("eclipsed")
    return out
def pw(c,p):
    if p=="Mercury" and c.combust["Mercury"]=="Yes": return False
    h=c.house[p]
    return h in (8,12) if p in NODES else h in DUSTHANA
def strong(c,p): return len(fts_list(c,p))>=1 and len(ftw_list(c,p))==0
def kendra_from(c,p_house): 
    return p_house in KENDRA or ((p_house-c.house["Moon"])%12+1) in KENDRA
def debil_cancelled(c,p):
    if c.sign[p]!=DEBIL[p]: return False
    disp=LORD[c.sign[p]]; exl=LORD[EXALT[p]]
    return (kendra_from(c,c.house[p]) or kendra_from(c,c.house[disp]) or kendra_from(c,c.house[exl])
            or assoc(c,p,exl) or parivartana_pair(c,p,disp) or c.d9[p]==EXALT[p] or c.house[p] in c.asp[disp])
# ---- D24 dignity (divisional rule: only own-sign dignity, plus D1 combustion)
def d24_fts(c,p): 
    if p in NODES: return 0
    s=c.d24[p]; return int(s==EXALT[p])+int(s in OWN[p])
def d24_ftw(c,p):
    if p in NODES: return 0
    n=int(c.d24[p]==DEBIL[p])
    if p in FIVE and p!="Mercury" and c.combust[p]=="Yes": n+=1
    return n
def d24_pw(c,p):
    if p in NODES and c.d24nodes_ignored: return False
    h=c.d24house[p]
    return h in (8,12) if p in NODES else h in (3,6,8,12)

# ---- Adhi yoga
def adhi_house(c,h):
    hs=[(h+5-1)%12+1,(h+6-1)%12+1,(h+7-1)%12+1]
    ben=lambda x:[p for p in BENEFICS if c.house[p]==x]
    if all(len(ben(x))>=1 for x in hs): return True
    # all benefics in one house: only the house that has them in its 7th
    for x in range(1,13):
        if len(ben(x))>=3 and hs[1]==x: return True
    return False
def adhi_planet(c,p): return adhi_house(c,c.house[p])

def ns(c,p):
    fl=ftw_list(c,p); n=len(fts_list(c,p))-len(fl)-(1 if pw(c,p) else 0)
    if "debilitated" in fl and debil_cancelled(c,p): n+=1
    if p in REAL and adhi_planet(c,p): n+=1
    return n

# ---- yogas
def yogas(c):
    Y=[]; L=c.lordh; H=c.house
    # Raja
    seen=set()
    for K in KENDRA:
        for T in TRIKONA:
            if K==T: continue
            X,Yp=L[K],L[T]
            if X==Yp: continue
            ok = assoc(c,X,Yp) or mutual_aspect(c,X,Yp) or (H[X]==T and H[Yp]==K)
            if ok and frozenset((X,Yp)) not in seen:
                seen.add(frozenset((X,Yp)))
                credit=set(h for h in c.owned[X]+c.owned[Yp] if h in KENDRA+TRIKONA)
                eff = all(len(ftw_list(c,q))==0 and not pw(c,q) for q in (X,Yp))
                Y.append(dict(id="YOG-01",name="Raja",planets=[X,Yp],formed=True,effective=eff,credit=credit,
                              ftw=any(len(ftw_list(c,q))>0 for q in (X,Yp))))
    # Yogakaraka
    for p in REAL:
        ks=[h for h in c.owned[p] if h in KENDRA]; ts=[h for h in c.owned[p] if h in TRIKONA]
        if any(k!=t for k in ks for t in ts):
            lag=L[1]
            formed = H[p]==1 or (p!=lag and (parivartana_pair(c,p,lag) or mutual_aspect(c,p,lag) or assoc(c,p,lag)))
            if formed:
                eff = len(ftw_list(c,p))==0 and not pw(c,p) and len(ftw_list(c,lag))==0 and not pw(c,lag)
                Y.append(dict(id="YOG-03",name="Yogakaraka",planets=[p,lag],formed=True,effective=eff))
    # Viparita
    for R in DUSTHANA:
        lord=L[R]
        if H[lord] in DUSTHANA:
            Y.append(dict(id="YOG-06",name="Viparita",planets=[lord],formed=True,effective=True,R=R,S=H[lord]))
    # Dhana
    D=[L[h] for h in (2,5,9,11)]; lag=L[1]; pairs=set()
    for i,a in enumerate(D):
        for b in D[i+1:]:
            if a!=b and (planet_link(c,a,b) or parivartana_pair(c,a,b)): pairs.add(frozenset((a,b)))
        if a!=lag and (planet_link(c,a,lag) or parivartana_pair(c,a,lag)): pairs.add(frozenset((a,lag)))
    for pr in pairs:
        eff=all(len(ftw_list(c,q))==0 and not pw(c,q) for q in pr)
        Y.append(dict(id="YOG-08",name="Dhana",planets=list(pr),formed=True,effective=eff))
    # Saraswati
    if all(H[p] in KENDRA+TRIKONA+[2] for p in ("Jupiter","Venus","Mercury")):
        Y.append(dict(id="YOG-09",name="Saraswati",planets=["Jupiter","Venus","Mercury"],formed=True,effective=True))
    if assoc(c,"Moon","Mars") or mutual_aspect(c,"Moon","Mars"):
        Y.append(dict(id="YOG-10",name="Chandra-Mangala",planets=["Moon","Mars"],formed=True,effective=True))
    # Laxmi
    nl=L[9]
    if H[nl] in KENDRA+TRIKONA:
        r1 = len(fts_list(c,"Venus"))>=1 and H["Venus"] in KENDRA+TRIKONA
        r2 = len(fts_list(c,L[1]))>=1
        if r1 or r2:
            eff = True if r1 else (len(ftw_list(c,L[1]))==0)
            Y.append(dict(id="YOG-11",name="Laxmi",planets=[nl,"Venus" if r1 else L[1]],formed=True,effective=eff))
    if all(H[p] in KENDRA+TRIKONA for p in (L[1],"Sun","Moon")):
        Y.append(dict(id="YOG-12",name="Srikantha",planets=list(dict.fromkeys([L[1],"Sun","Moon"])),formed=True,effective=True))
    if all(H[p] in KENDRA+TRIKONA for p in ("Venus",L[9],"Mercury")):
        Y.append(dict(id="YOG-13",name="Srinath",planets=["Venus",L[9],"Mercury"],formed=True,effective=True))
    if all(H[p] in KENDRA+TRIKONA for p in ("Jupiter",L[5],"Saturn")):
        Y.append(dict(id="YOG-14",name="Vrinchi",planets=["Jupiter",L[5],"Saturn"],formed=True,effective=True))
    if assoc(c,"Sun","Mercury"):
        Y.append(dict(id="YOG-16",name="Budha-Aditya",planets=["Sun","Mercury"],formed=True,effective=True))
    # Gaja Kesari
    j=H["Jupiter"]
    if (j in KENDRA or kendra_from(c,j)) and c.sign["Jupiter"]!=DEBIL["Jupiter"] and c.combust["Jupiter"]!="Yes":
        if any(assoc(c,"Jupiter",b) or c.house["Jupiter"] in c.asp[b] for b in ("Venus","Mercury","Moon")):   # conjoined with, or aspected by, a benefic
            eff=all(len(ftw_list(c,q))==0 and not pw(c,q) for q in ("Jupiter","Moon"))
            Y.append(dict(id="YOG-17",name="Gaja Kesari",planets=["Jupiter","Moon"],formed=True,effective=eff))
    for p,nm in (("Mars","Ruchaka"),("Mercury","Bhadra"),("Jupiter","Hamsa"),("Venus","Malavya"),("Saturn","Shasha")):
        if H[p] in KENDRA and (c.sign[p] in OWN[p] or c.sign[p]==EXALT[p]):
            Y.append(dict(id="YOG-19",name=nm,planets=[p],formed=True,effective=len(ftw_list(c,p))==0))
    # Pravrajya
    disp=LORD[c.sign["Moon"]]
    a=any(len([p for p in PL if H[p]==h and p!="Rahu"])>=4 for h in range(1,13))
    unasp=all(H[disp] not in c.asp[p] for p in PL if p!=disp)
    b=(disp!="Moon") and unasp and ("Saturn" in PL and H["Saturn"] in c.asp[disp])
    cc=(disp!="Moon") and len(ftw_list(c,disp))>0 and H[disp] in c.asp["Saturn"]
    d=(c.d9["Moon"] in OWN["Saturn"]+OWN["Mars"]) and H["Moon"] in c.asp["Saturn"]
    l1=L[1]
    unasp1=all(H[l1] not in c.asp[p] for p in PL if p!=l1)
    e=(l1!="Saturn") and (len(ftw_list(c,l1))>0 or unasp1) and (H[l1] in c.asp["Saturn"])
    f=(H["Jupiter"]==9) and all(h in c.asp["Saturn"] for h in (1,H["Moon"],9))
    g=(l1!="Moon") and len(ftw_list(c,"Moon"))>0 and H["Moon"]==H[l1]
    if a or b or cc or d or e or f or g: Y.append(dict(id="YOG-21",name="Pravrajya",planets=["Moon"],formed=True,effective=True,routes=[k for k,v in zip("abcdefg",(a,b,cc,d,e,f,g)) if v]))
    # Neecha Bhanga (never effective)
    for p in REAL:
        if c.sign[p]==DEBIL[p] and debil_cancelled(c,p) and H[p] in KENDRA+TRIKONA:
            Y.append(dict(id="YOG-22",name="Neecha Bhanga Raja",planets=[p],formed=True,effective=False))
    # Parivartana
    for i,a in enumerate(REAL):
        for b in REAL[i+1:]:
            if parivartana_pair(c,a,b):
                Y.append(dict(id="YOG-24",name="Parivartana",planets=[a,b],formed=True,effective=True,houses=(H[a],H[b])))
    # Kalanidhi
    if H["Jupiter"] in (2,5,9):
        if planet_link(c,"Jupiter","Venus") or planet_link(c,"Jupiter","Mercury") or c.sign["Jupiter"] in OWN["Venus"]+OWN["Mercury"]:
            Y.append(dict(id="YOG-25",name="Kalanidhi",planets=["Jupiter"],formed=True,effective=True))
    # Jaladhi
    l4=L[4]
    if H[l4] in KENDRA+TRIKONA:
        infl=False
        for m in MALEFICS:
            if m==l4 and m in ("Mars","Saturn"): continue          # a lord's own aspect on its house is not a malefic influence
            if influences_house(c,m,4): infl=True
        if not infl:
            Y.append(dict(id="YOG-26",name="Jaladhi",planets=[l4],formed=True,effective=len(ftw_list(c,l4))==0))
    return Y
NOT_INVOLVED={"YOG-06","YOG-21","YOG-22","YOG-25","YOG-26"}   # 6.1: these yogas do not count for involvement
def involved(c,Y,p):
    return any(y["formed"] and y["effective"] and y["id"] not in NOT_INVOLVED and p in y["planets"] for y in Y)

# ---- house strength (Section 3), v9
def house_strength(c,Y):
    L=c.lordh; H=c.house; comp={h:dict(c1=0,c2=0,c3=0,c4=0,c5=0,c6=0,c7=0,c8=0,yk=0) for h in range(1,13)}
    rajas=[y for y in Y if y["id"]=="YOG-01"]; vips=[y for y in Y if y["id"]=="YOG-06"]
    ba=[y for y in Y if y["id"]=="YOG-16"]; pari=[y for y in Y if y["id"]=="YOG-24"]
    gk=[y for y in Y if y["id"]=="YOG-17" and y["effective"]]
    for h in range(1,13):
        occ=occupants(c,h)
        for p in occ:
            for r in rajas:
                if p in r["planets"] and not r["ftw"]: comp[h]["c1"]+=1
            for g in gk:
                if p in g["planets"]: comp[h]["c1"]+=1
            for v in vips:
                if v["planets"][0]==p and v["S"]==h: comp[h]["c1"]+=1
            if p not in NODES:
                comp[h]["c2"]+=len(fts_list(c,p))-len(ftw_list(c,p))
        lord=L[h]
        ba_done=False
        if any(p in b["planets"] for b in ba for p in occ):     # Budha-Aditya: +1 once per house across components 1 and 4
            comp[h]["c1"]+=1; ba_done=True
        c3=len(fts_list(c,lord))-len(ftw_list(c,lord))
        c4=0
        for r in rajas:
            if h in r["credit"] and not r["ftw"]: c4+=1
        if (not ba_done) and any(lord in b["planets"] for b in ba): c4+=1
        for g in gk:
            if lord in g["planets"]: c4+=1
        for v in vips:
            if v["R"]==h: c4+=1
        c5=-1 if (lord not in NODES and pw(c,lord)) else 0
        c6=1 if (H[lord]==h or h in c.asp[lord]) else 0
        if H[lord]==h: c3=c4=c5=c6=0                              # own-house lord rule
        comp[h]["c3"]=c3; comp[h]["c4"]=c4; comp[h]["c5"]=c5; comp[h]["c6"]=c6
        if adhi_house(c,h): comp[h]["c7"]+=1
        if H[lord]!=h and adhi_planet(c,lord): comp[h]["c7"]+=1
    # N4: Viparita lord: component 5 is 0 for the house it rules (R) and the house it sits in (S)
    for v in vips:
        comp[v["R"]]["c5"]=0; comp[v["S"]]["c5"]=0
    # parivartana: +1 once per exchanged house
    ph=set()
    for y in pari: ph.update(y["houses"])
    for h in ph: comp[h]["c1"]+=1
    # yogakaraka point
    for p in REAL:
        ks=[h for h in c.owned[p] if h in KENDRA]; ts=[h for h in c.owned[p] if h in TRIKONA]
        if any(k!=t for k in ks for t in ts):
            hh=H[p]
            if hh in KENDRA+TRIKONA and len(ftw_list(c,p))==0 and not any(planet_link(c,p,m) for m in MALEFICS if m!=p):
                comp[hh]["yk"]+=1
    # component 8: sambandha, +0.5 to the house the planet occupies and to each house it owns (once per planet, once per house)
    for p in REAL:
        if sambandha_causer(c,p):
            for hh in {H[p]}|set(c.owned[p]): comp[hh]["c8"]+=0.5
    tot={h:sum(comp[h].values()) for h in comp}
    return tot,comp

# 06_ENGINE stage B: score variables (Sections 7, 9, 10, 11, 12) and profession selection (Section 17 steps).
import itertools

def lord(c,h): return c.lordh[h]
def no_ftw_in_house(c,h): return all(len(ftw_list(c,p))==0 for p in occupants(c,h))
def lord_clean(c,h): 
    l=lord(c,h); return len(ftw_list(c,l))==0 and not pw(c,l)
def lord_fts(c,p): return len(fts_list(c,p))>=1

# ----- Section 7
def edu_disrupt_saturn(c,H):
    L=lord(c,H); lag=lord(c,1)
    if H==9 and L=="Saturn": return False
    linked = planet_house_link(c,"Saturn",H) or (L!="Saturn" and planet_link(c,"Saturn",L))
    if not linked: return False
    L_ok = lord_fts(c,L) and len(ftw_list(c,L))==0 and not pw(c,L)
    sat_in=(c.house["Saturn"]==H and lord_fts(c,"Saturn") and len(ftw_list(c,"Saturn"))==0)
    a = (sat_in and L_ok) or (planet_link(c,"Saturn",lag))
    b = any(planet_link(c,"Saturn",q) and lord_fts(c,q) and len(ftw_list(c,q))==0 for q in occupants(c,H) if q!="Saturn") and L_ok
    return not (a or b)
def edu_disrupt_nodes(c,H):
    L=lord(c,H)
    return any(planet_house_link(c,n,H) or (L!=n and planet_link(c,n,L)) for n in NODES)
def d24_ok_planet(c,p):  # EDU-11 style
    return d24_fts(c,p)>=1 and d24_ftw(c,p)==0 and not d24_pw(c,p)
def edu_elevators(c,Y):
    e={}
    # EDU-07
    lag_planets=[p for p in PL if c.d24house[p]==1 and not (p in NODES and c.d24nodes_ignored)]
    d24lord=LORD[c.d24lag]
    e["EDU-07"]= all(d24_ftw(c,p)==0 for p in lag_planets) and d24_ftw(c,d24lord)==0 and not d24_pw(c,d24lord)
    def e12():
        for p in ("Jupiter","Mercury"):
            if lord_fts(c,p) and len(ftw_list(c,p))==0 and not pw(c,p) and any(planet_house_link(c,p,h) for h in (1,4,5,9)): return True
        return False
    e["EDU-12"]=e12()
    e["EDU-13"]=house_link(c,4,9,sambandha=False)
    names={"YOG-09":"EDU-19","YOG-16":"EDU-20","YOG-25":"EDU-21","YOG-26":"EDU-22"}
    for k,v in names.items():
        e[v]=any(y["id"]==k and y["formed"] and y["effective"] for y in Y)
    return e
# EDU-17 is asked from the user (edu17 input); DSH-01 and EDU-11 are retired in v9
def education(c,Y,hs,edu17=None):
    r={}
    el=edu_elevators(c,Y); n_el=sum(el.values())
    edu01=no_ftw_in_house(c,4); edu02=lord_clean(c,4)
    edu03=linked_HL(c,4,1) and lord_clean(c,4) and hs[1]>=0
    base=edu01 or edu02 or edu03
    dis=int(edu_disrupt_saturn(c,4))+int(edu_disrupt_nodes(c,4))
    UES0 = (n_el+10-dis) if base else -10
    rule0 = (edu17=="Y") and UES0>0          # EDU-17: only when UES is positive
    UES = -10 if rule0 else UES0
    he01=no_ftw_in_house(c,9); he02=lord_clean(c,9)
    he03=linked_HL(c,9,1) and lord_clean(c,9) and hs[1]>=0
    hbase=he01 or he02 or he03
    hdis=int(edu_disrupt_saturn(c,9))+int(edu_disrupt_nodes(c,9))
    HES = n_el+10-hdis if (hbase and UES>=10) else -10
    r.update(UES=UES,HES=HES,elevators=el,disruptors_ues=dis,disruptors_hes=hdis,rule0=rule0,base=base,hbase=hbase)
    return r
def jupiter_links(c):
    n=0; det=[]
    for h in (2,4,8):
        if planet_house_link(c,"Jupiter",h): n+=1; det.append(f"{h}H")
    for h in (2,4,8):
        l=lord(c,h)
        if l!="Jupiter" and planet_link(c,"Jupiter",l): n+=1; det.append(f"{h}L")
    for nd in NODES:
        if planet_link(c,"Jupiter",nd): n+=1; det.append(nd)
    return n,det
# ----- Section 10 (v9, 35 items ODD-01 to ODD-35)
def oddball(c,hs):
    pts=0; items={}
    def add(k,v,cond):
        nonlocal pts
        if cond: pts+=v; items[k]=v
    L1,L8=lord(c,1),lord(c,8)
    owned_set={5,9,10,11,12}     # Leo, Sagittarius, Capricorn, Aquarius, Pisces
    jup8 = (L8!="Jupiter")
    ftw=lambda p: len(ftw_list(c,p))>=1
    add("ODD-01",-0.5,strong(c,"Sun")); add("ODD-02",-1,planet_house_link(c,"Sun",1)); add("ODD-03",-1,planet_link(c,"Sun",L1))
    add("ODD-04",-0.5,strong(c,"Saturn")); add("ODD-05",-1,planet_house_link(c,"Saturn",1)); add("ODD-06",-1,planet_link(c,"Saturn",L1))
    add("ODD-07",-0.5,strong(c,"Jupiter")); add("ODD-08",-1,planet_house_link(c,"Jupiter",1)); add("ODD-09",-1,planet_link(c,"Jupiter",L1))
    add("ODD-10",-1,c.asc in owned_set); add("ODD-11",-1,c.sign[L1] in owned_set)
    add("ODD-12",1,any(influences_house(c,n,1) for n in NODES)); add("ODD-13",1,any(planet_link(c,n,L1) for n in NODES))
    add("ODD-14",1,jup8 and influences_house(c,L8,1)); add("ODD-15",1,jup8 and planet_link(c,L8,L1))
    add("ODD-16",0.5,influences_house(c,"Moon",1)); add("ODD-17",0.5,planet_link(c,"Moon",L1))
    add("ODD-18",0.5,ftw("Moon")); add("ODD-19",-0.5,strong(c,"Moon"))
    add("ODD-20",0.5,influences_house(c,"Mars",1)); add("ODD-21",0.5,planet_link(c,"Mars",L1)); add("ODD-22",0.5,c.retro["Mars"]=="Y")
    add("ODD-23",0.5,jup8 and any(planet_house_link(c,n,8) for n in NODES)); add("ODD-24",0.5,jup8 and any(planet_link(c,n,L8) for n in NODES))
    add("ODD-25",0.5,jup8 and hs[8]<=0 and ftw(L8) and len(fts_list(c,L8))==0)
    add("ODD-26",1,c.house[L1]==8)
    add("ODD-27",0.5,jup8 and influences_house(c,"Moon",8)); add("ODD-28",0.5,jup8 and planet_link(c,"Moon",L8))
    add("ODD-29",0.5,jup8 and influences_house(c,"Mars",8)); add("ODD-30",0.5,jup8 and planet_link(c,"Mars",L8))
    add("ODD-31",0.5,any(planet_link(c,"Moon",n) for n in NODES)); add("ODD-32",0.5,any(planet_link(c,"Mars",n) for n in NODES))
    add("ODD-33",-1,any(c.house[n] in c.asp["Jupiter"] or c.house[n]==c.house["Jupiter"] for n in NODES))
    deb=[p for p in REAL if c.sign[p]==DEBIL[p]]
    add("ODD-34",0.5,any(planet_house_link(c,d,1) for d in deb)); add("ODD-35",0.5,any(planet_link(c,d,L1) for d in deb))
    add("ODD-36",-0.5,c.sign["Mars"]==EXALT["Mars"] or c.sign["Mars"] in OWN["Mars"])
    return pts,items
# ----- Section 9 (v9): IND, DEP, HCD. A items count per planet; M and J count the planet's FTS; E1 adds the FTW count and the PW.
def parivartana_planets(c): return set(sum([[y[0],y[1]] for y in [(a,b) for i,a in enumerate(REAL) for b in REAL[i+1:] if parivartana_pair(c,a,b)]],[]))
def independence(c,hs):
    IND_G=["Sun","Moon","Mars"]; DEP_G=["Saturn","Venus"]; HCD_G=["Jupiter","Mercury"]
    l10,l1,l7=lord(c,10),lord(c,1),lord(c,7)
    par=parivartana_planets(c)
    def A(G):
        a1=sum(int(influences_house(c,p,10)) for p in G); a2=sum(int(planet_link(c,p,l10)) for p in G)
        a3=sum(int(influences_house(c,p,1)) for p in G);  a4=sum(int(planet_link(c,p,l1)) for p in G)
        return a1,a2,a3,a4
    b1 = hs[7]>0 and hs[7]>hs[10]
    b2 = strong(c,l7) or (l7 in par)
    def lh(a,b):
        la,lb=lord(c,a),lord(c,b)
        if la==lb and (a,b) in ((1,10),(10,1),(7,10),(10,7)): return True
        return house_link(c,a,b)
    cl=int(lh(7,1))+int(lh(1,10))+int(lh(7,10))
    merc_ok = len(ftw_list(c,"Mercury"))==0 and not pw(c,"Mercury")
    M_ind = len(fts_list(c,"Mercury")) if merc_ok else 0
    a=A(IND_G); ind=sum(a)+int(b1)+int(b2)+cl+M_ind
    h=A(HCD_G); hcd=min(h[0],1)+h[1]+h[2]+h[3]+int(not b1)+int(not b2)+len(fts_list(c,"Jupiter"))+len(fts_list(c,"Mercury"))
    d=A(DEP_G)
    e1 = (len(ftw_list(c,l1))+int(pw(c,l1))) if (len(ftw_list(c,l1))>0 or pw(c,l1)) else 0
    dep=sum(d)+int(not b1)+int(not b2)+e1+int(hs[1]<0)
    dep+=0.5*(int(len(ftw_list(c,l7))>0 or pw(c,l7))+int(len(ftw_list(c,l10))>0 or pw(c,l10))+int(hs[7]<0)+int(hs[10]<0))
    return ind,dep,hcd
# ----- Section 11, 12
def employment(c,Y,hs,UES):
    l10,l9,l5,l1=lord(c,10),lord(c,9),lord(c,5),lord(c,1); par=parivartana_planets(c)
    sp=int(hs[10]>0)+int(lord_clean(c,10))+int(no_ftw_in_house(c,4))+int(lord_clean(c,4))+int(no_ftw_in_house(c,9))+int(lord_clean(c,9))+(-10 if UES<0 else 0)
    g=0
    # GOV-01
    gov01=False
    if l10 in par:
        partners=[q for q in REAL if parivartana_pair(c,l10,q)]
        for q in partners:
            if q==lord(c,7): gov01 = gov01 or ns(c,l10)>ns(c,q)
            else: gov01=True
    g+=int(gov01)
    pos=lambda h:hs[h]>0
    g+=int((pos(9) and pos(10)) or (pos(9) and lord_fts(c,l10)) or (lord_fts(c,l9) and pos(10)) or (lord_fts(c,l9) and lord_fts(c,l10)))
    g3a=(c.house[l10]==9 and lord_fts(c,l10) and len(ftw_list(c,l10))==0 and lord_fts(c,l9) and len(ftw_list(c,l9))==0 and not pw(c,l9))
    g3b=(c.house[l9]==10 and lord_fts(c,l9) and len(ftw_list(c,l9))==0)
    g+=int(g3a or g3b)
    g+=int(l10!=l9 and (assoc(c,l10,l9) or mutual_aspect(c,l10,l9)))
    g+=int(9 in c.asp[l10] and 10 in c.asp[l9])
    g+=int(influences_house(c,l10,5) or influences_house(c,l5,10))
    g+=int(c.house[l10]==11 and l10!="Saturn" and (assoc(c,l10,"Saturn") or c.house[l10] in c.asp["Saturn"]) or (c.house[l10]==11 and l10=="Saturn" and False))
    g+=int(l10!=l5 and (mutual_aspect(c,l10,l5) or assoc(c,l10,l5) or parivartana_pair(c,l10,l5)))
    g+=(-20 if UES<0 else 0)
    g+=int(1 in c.asp["Sun"])+int(c.house[l1] in c.asp["Sun"])+int(10 in c.asp["Sun"])+int(c.house[l10] in c.asp["Sun"])   # GOV-12: the Sun aspects 1H, 1L, 10H, 10L
    mal=MALEFICS
    st=int(pos(3))+int(any(planet_house_link(c,m,3) for m in mal))+int(any(planet_link(c,lord(c,3),m) for m in mal))
    st+=int(len(fts_list(c,l1))==0)+int(not involved(c,Y,l1))+int(all(len(fts_list(c,p))==0 for p in occupants(c,1)))
    st+=int(not adhi_house(c,1))+int(any(planet_house_link(c,m,1) for m in mal))+int(any(planet_link(c,l1,m) for m in mal))
    pv=int(hs[10]<=0)+int(hs[7]<=0)+int(hs[1]<0)+int(len(ftw_list(c,l1))>0)
    pv+=int(influences_house(c,"Saturn",1))+int(planet_link(c,"Saturn",l1))+int(influences_house(c,"Venus",1))+int(planet_link(c,"Venus",l1))
    pv+=int(any(influences_house(c,n,1) for n in NODES))+int(any(planet_link(c,n,l1) for n in NODES))
    return sp,g,st,pv
def w6_links(c):
    """W-F6 (v9): each link between two of houses 2, 7, 11 is scored separately.
    any link +0.5; plus +0.5 if mutual aspect / association / sambandha; plus +1 if parivartana (the one additional amount that applies).
    Links: parivartana, mutual aspect, association, sambandha, lord placement (lord of one house occupies the other), same-planet rule."""
    out=[]
    for a,b in ((2,7),(2,11),(7,11)):
        la,lb=lord(c,a),lord(c,b)
        types=[]
        if la==lb: types.append("same-planet")
        else:
            if parivartana_pair(c,la,lb) and {c.house[la],c.house[lb]}=={a,b}: types.append("parivartana")
            if mutual_aspect(c,la,lb): types.append("mutual aspect")
            if assoc(c,la,lb): types.append("association")
        for p in REAL:
            q=sambandha_causer(c,p)
            if q is not None:
                for h in c.owned[p]:
                    if {c.house[p],h}=={a,b}: types.append("sambandha"); break
        if c.house[la]==b or c.house[lb]==a: types.append("lord placement")
        if not types: continue
        types=list(dict.fromkeys(types))
        pts=0.5
        if "parivartana" in types: pts+=1
        elif any(t in types for t in ("mutual aspect","association","sambandha")): pts+=0.5
        out.append(((a,b),types,pts))
    return out
def business(c,Y,hs):
    """v9: BUS = W-F1 (IND/10, added in analyze) + W-F2 to W-F8. No independence gate. Returns the W-F2..W-F8 sum and detail."""
    det={}; bus=0
    def vip(p): return any(y["id"]=="YOG-06" and y["planets"][0]==p for y in Y)
    def factor(name,lp,H):
        nonlocal bus
        if len(ftw_list(c,lp))>0: det[name]=0; return
        if pw(c,lp) and not vip(lp): det[name]=0; return
        pts=0.5*(int(hs[H]>0)+int(lord_fts(c,lp))+int(involved(c,Y,lp))+int(adhi_planet(c,lp)))
        det[name]=pts; bus+=pts
    factor("W-F2",lord(c,7),7); factor("W-F3",lord(c,11),11); factor("W-F4",lord(c,2),2)
    # W-F5: +0.2 per Strong line
    if (c.house["Saturn"] in c.asp["Jupiter"] or assoc(c,"Jupiter","Saturn")):
        pts=0.2*sum(int(x) for x in (lord_fts(c,"Saturn"),lord_fts(c,"Jupiter"),involved(c,Y,"Saturn"),adhi_planet(c,"Saturn"),involved(c,Y,"Jupiter"),adhi_planet(c,"Jupiter")))
        det["W-F5"]=round(pts,2); bus+=pts
    else: det["W-F5"]=0
    lk=w6_links(c); pts=sum(x[2] for x in lk); det["W-F6"]=pts; det["W-F6_links"]=lk; bus+=pts
    # W-F7 Mercury: +1 per Strong line (FTS, involved, Adhi); not met with FTW or PW
    if len(ftw_list(c,"Mercury"))>0 or pw(c,"Mercury"): det["W-F7"]=0
    else:
        pts=int(lord_fts(c,"Mercury"))+int(involved(c,Y,"Mercury"))+int(adhi_planet(c,"Mercury")); det["W-F7"]=pts; bus+=pts
    # W-F8 lagna lord
    l1=lord(c,1)
    if len(ftw_list(c,l1))>0 or (pw(c,l1) and not vip(l1)): det["W-F8"]=0
    else:
        pts=int(lord_fts(c,l1))+int(involved(c,Y,l1))+int(adhi_planet(c,l1)); det["W-F8"]=pts; bus+=pts
    return bus,det
# ----- Section 16: source libraries, embedded verbatim from 10_RULES_v9 (working copy rev 125). C-1 = house lists, C-2 = planet-combination lists.
C1_TEXT={
1:"""athletes, trainers; dancers; models, beauticians; healers; labourers; actors; politicians.""",
2:"""Math, Economics, Finance, Numbers, Programmers, cashiers, merchants, bankers, accounting, etc.; Actors, cosmetologists, singers, radio broadcasters, orators, linguists, language, writer; Chefs, cooks, caterers, restauranteurs, sommelier, food critic, gourmand, gourmet; Jewelers, perfume, cosmetics""",
3:"""Painters, architects, musicians, sculptors, dealers, literati, impresarios; Watchmakers, electricians, artisans, designers; Military, competition, sports, self-starters, sales; (Physics) Acoustics, optics, mechanics, thermodynamics, atomic, nuclear, solid state, particle, plasma""",
4:"""Psychology, sociology, homemakers; (Flora and Fauna) Agriculture, botany, zoology, dairy and livestock, plants, trees, flowers, vegetables, fruits; Architect, surveyors, realtors, geography, geology, mining, contractors, interior design, furniture; (transportation & Infrastructure/Logistics) Cars, ships, roadways, railways, bridges; (Fluids) Hydrology, oceanography, marine biology, sailors, oil mongers, dam builders, well diggers, irrigation; Fashion & Form & Archetype ("Ancient Form"); (Education) Undergraduate, community college""",
5:"""(Intelligence & Discernment) Educators, principals, deans, advisors, counselors, ministers, deep thinkers; (Creativity, Reproduction, & Children) entertainers, writers, film and play producers/directors, gynecologists, ultrasound techs, midwives, primary school teachers, daycare employees, games & amusement products (Playstation), fertility experts; Mantra, Yantra, and Tantra experts in sacred lore, including Jyotisha""",
6:"""Doctors, healers, dieticians, nurses, biologists, chemists, pharmacists, herbalists, hospital employees; lawyers, judges, employees of courts; police, soldiers, detectives; athletes, competitors; Mortgage, lending; menials, servants, employees, low-paid careers; Adoptees, refugees, aliens, migrants, drifters, expatriates""",
7:"""Commerce, people who manufacture, buy, and sell goods or services for profit, Independent & Entrepreneurial Endeavors, owners of private practices or businesses; Intermediaries, Agency Business, Brokers, negotiators, agents, go-betweens, win-win-win dealmakers; (Partnerships) business or marital partners co-involved in a career""",
8:"""(Death and the Past) morticians, taxidermists, chronic health care, historians, archeologists, geologists, antiques; (Trauma, Grief, Violence, and Addiction) bereavement, grief, and addiction counselors, rape and abuse care, abortionists, criminals, jailers, assassins, torturers; (Deep Secrets & Research) inventors, detectives, occultists, hypnotists, acupuncture, Jyotisha, yoga, curators, tax officials, bankruptcy trustees, gamblers, robbers, scam artists, defrauders, recipients, donors, inheritance and legacies; (Crisis Transformation) surgeons, adventurers, daredevils, critical care, chronic pain, depth psychology; (Sex, Scandal, Manipulation) conniving politicians, dictators, spies, informers, purveyors of scandal; (Hidden Activity) Illegal illicit activity""",
9:"""Academia, post-graduate degrees, professors, philosophers, university staff; (Religion) clergy, gurus, missionaries, experts in ancient religious or liturgical or classical languages; (Justice & Courts) judges, legal system employees; (Travel and Foreign Associations) travel agents, tour providers, foreign exchange, hotel operators; (Creators of Higher Institutions) founders of universities, research centers, monasteries, and ashrams""",
10:"""(Government and Administration) political scientists, mundane philosophers and visionaries, politicians, gov't employees, administrators, managers, supervisors, executives; (Classical Professions) formally qualified career professionals: doctors, lawyers, architects, engineers, accountants; (Sky, Atmosphere, and Outer Space) astronomers, aeronautical engineers, aircraft personnel, and meteorologists""",
11:"""(Large Commercial Ventures and Investments) industrialists, investors, speculators, capitalists; (Clubs, Groups, Societies & Networks) creators of membership-based clubs and societies, marketing, networking & sales; (Entertainment Themes) providers of amusement and theme parks, nightclub personnel, concert and theater""",
12:"""(Prolonged Foreign Contact) immigrants, speakers of foreign languages, import/export; (Isolation and Insulation) Hospital workers, correctional staff, ashrams, monasteries; (Loss, Expenses, Excesses) hedonists, sensualists, bhogis, addicts, spendthrifts; (Donors and Self-Quester) charities, altruists, humanitarians, good Samaritans, seekers of enlightenment, ascetics, philanthropy, non-profits""",
}
# C-2: one line per entry, "KEY: text". RA in a key means Rahu or Ketu, either node counted as one planet (RA/KE is read as RA).
C2_TEXT="""SU: classical professions. Administrators, government
MO: A&E, hospitality, caregivers, farmers, mass service
ME: primary business karaka, computers, communication
MA: men, metal, machines, military, Sports
JU: spiritual, healing, wealth, education, children
SA: service, menial work, business, agriculture, science
VE: arts, luxury, romance
RA/KE: innovation, shady, AI, industry disruptors
SU-MA: surgery, Politicians, Military Officers and Commanders, Defence Professionals, Military Strategists, Police Officers, Mechanical Engineers, Civil Engineers, Electrical Engineers, Structural Engineers, Automobile Engineers, Mining Engineers, Surgeons, Trauma Surgeons, Professional Athletes, Competitive Sports Professionals.
SU-SA: High-Ranking Government Officials, Municipal Corporation Heads, Prison Administrators, Public Works Department Officials, Institutional Administrators, Judges, Magistrates and Chief Justices. Civil Engineers, Structural Engineers, Mining Engineers, Metallurgists, Industrial Operations Managers, Labour Management Professionals, Construction Executives, Infrastructure Developers. Corporate Executive Leaders, Corporate Compliance Directors, Pension and Provident Fund Managers, Back-Office Strategic Operations Managers.
SU-JU: healing, religion, spirituality, Education and Academia, Consulting, and Strategy, High-Ranking Government Service, Political Leaders and Ministers, Judges, Magistrates
SU-VE: Actors, Directors, Luxury Real Estate, High-end jewelry, Cosmetics, perfumery, premium lifestyle brands, Diplomacy, Public Relations, Cosmetic and Plastic Surgeons, Dermatologists and anti-aging specialists, Luxury wellness
SU-ME: Government Policy Analysts, Government Spokespersons, Senior Administrative Officers, Public Information Officers, Political Communication Officer, Chartered Accountants, Financial Analysts, Commercial Executives, Journalists, Chief Editors, Political Journalists, University Professors, Professional Writers, Analytical and Educational Authors, Data Analysts, Business Intelligence Analysts, Information Technology Managers, Statistical Analysts, Mathematical Modelers, Systems Analysts.
SU-RA/KE: Politicians and diplomats, Government research, Government administration, Strategic political advisory, Political research, Independent leadership, Spin doctors Highly classified state or military secrets
SU-MA-JU: politics, law, (medicine)
SU-MA-SA: medicine
MO-SA: Entertainment business. Self sacrifice. Social workers, NGO and public-service professionals, rehabilitation and addiction counsellors, mental health counsellors, clinical psychologists, municipal corporation heads, public works department officials, cold-storage and food-preservation professionals, mass-catering and public-feeding professionals, labour-management professionals, hospitality professionals.
MO-MA: (Chandra-Mangala yoga) doing what you love (hobby) as a career (could have a seedy element), Property flippers, brokers, Food processing plants, commercial kitchens, and beverage industries. residential property developers, food-processing plant professionals.
MO-VE: arts and artisans, crafts, aesthetics, fashion, food and beverage, Hospitality professionals, interior designers, fashion designers, cosmetics and skincare professionals, luxury retail professionals, fine-dining professionals.
MO-JU: travel, communication, marketing, Executive coaches, career mentors, and corporate trainers, human rights advocates, corporate compliance directors, social welfare, Social education, or Social wealth, Spiritual Guides, Astrologers, and Philosophers
MO-RA/KE: deep insight, underworld (oddball combo), Mental health professionals, Subconscious therapy, Psychiatry, Behavioural research, Neuroscience, Rehabilitation specialists, Spiritual healing, Deep healing practitioners, Acupuncturists, Speech therapists
MO-ME: Journalism, Writing, and Mass Communication, Clinical Psychologists, Human Resource (HR) managers, Speech therapists and child psychologists, translators, and linguists, Data storytellers.
MO-VE-SA: entertainment industry
MO-MA-SA: sports, horses?
MA-SA: sports, competition, military, police, tech, science, tools, machinery, building, trades, hard work, Mechanical, Structural, Civil Engineering, Automobile engineers, factory automation specialists, Orthopedic Surgeons, Mining, Oil, and Geology, Labor Management
MA-ME: computers, debate anchors, business, martial arts, Tech Operations, cloud infrastructure, DevOps, Investigative Journalists, war correspondents, Satellite and telecommunications engineers, Aviation Electronics (Avionics) Engineers, Mechanical engineers, electrical engineers, automobile engineers
MA-SA-ME: engineering, sports business, machinery, metal, electrical
MA-JU: law, Corporate Executive Leadership, VC Backed Entrepreneurship, Military Strategy, National Security Advisor, Gastrointestinal and Hepatic Surgeons, political and strategic advisors, management strategy.
MA-SA-RA: science,
MA-VE: sex, scandal, primal charisma, Architecture, Interior Design, Choreographers, professional dancers, martial arts performers, VFX engineers, Fine-Dining Chefs, Cosmetic and Plastic Surgeons
MA-RA/KE: Intelligence agents, Espionage, Counter-terrorism specialists, Unconventional warfare, Shadow operations, Advanced weaponry, Critical trauma healthcare, Criminal investigators, Microsurgeons, Neurosurgeons, Autopsy specialists, Handling classified military operations
ME-RA/KE: photography, graphics, AI, advanced robotics, Data miners, Predictive statistical analysts, Research mathematicians, Theoretical physicists, Genetic engineering, Complex neural network researchers, Handwriting analysts, Graphologists, Linguists, Philologists, Speech and language specialists NLP specialists, Professional astrologers, Viral marketing strategists, Mystery and thriller writers, Sci-fi writers, Creative writing and poetry, Back-office strategy, Hidden operations and information management
ME-JU-VE: education
ME-JU: communication, media, acting, writing, advising, humanity, Management consultants, university professors, chief economic advisors, corporate lawyers, judges, magistrates, public policy examiners, actuaries, biostatisticians, mathematical modellers, philosophical book authors, Sanskrit scholars, classical language scholars, translators, linguists, Vedic astrology scholars, executive coaches, career mentors, wealth advisors, corporate trainers.
ME-VE: Advertising strategists, marketing professionals, public relations professionals, fashion designers, creative designers, UI/UX designers, graphic designers, luxury brand consultants, premium boutique owners, luxury retail executives, jewellery designers, perfumery professionals, cosmetics professionals, actors, performers, creative authors, entertainment business professionals, fine artists, artisans, product designers, fashion and lifestyle brand entrepreneurs, data storytellers.
ME-SA: business skills, tax compliance professionals, corporate compliance directors, corporate lawyers, auditors, actuaries, data analysts, statistical analysts, systems engineers, industrial engineers, quality and compliance engineers, reliability engineers, Trading Industry, pension and provident fund managers, research mathematicians, government and institutional researchers.
JU-VE: counselor, advisor, stage acting, arts, live theater, actor, Wealth Advisors, Luxury Brand Consultants, religious scholars, university professors in arts and humanities, fine artists, actors, film and theatre directors, fashion designers, luxury wellness advisors, music and performing arts professionals.
JU-SA: Judges, Magistrates, and Chief Justices, chief economic advisors, Top Bureaucrats, Institutional Administration, Pension and Provident Fund Managers
JU-SA-RA: occult
JU-RA/KE: Archaeologists, Historians, Paleontologists, Epigraphists, Sanskrit scholars, Classical language scholars, Esoteric scholars, Spiritual leadership, Philosophers, Occult science researchers, Vedic astrology scholars, Alternative medicine researchers, Pharmaceutical research, Drug development, Virology, Immunology
SA-RA/KE: Back-office strategic operations, Behind-the-scenes legal strategy and advisory, Deep investigative research, Archaeological field research, Government and institutional research, Historical documentation and preservation, Industrial engineering, quality, compliance, forensic research, reliability engineering, technical consulting
SA-VE: fashion industry professionals, jewellery manufacturers, cosmetics and skincare manufacturing professionals, architects, interior designers, luxury product development professionals, industrial designers, product designers, artisans, specialized craftspeople, premium boutique executives, luxury real estate developers, fine-dining professionals, hospitality professionals, textile manufacturing professionals, garment manufacturing professionals, beauty and wellness industry professionals, quality managers in luxury goods industries, production managers in luxury goods industries.
VE-RA/KE: Abstract and experimental fine artists, avant-garde fashion designers, experimental creative designers, minimalist interior designers, unconventional jewellery designers, niche perfumery specialists, experimental film directors, art-house actors and performers, experimental choreographers, contemporary and unconventional dancers, specialised traditional artisans and craftspeople, VFX and visual illusion specialists, alternative beauty and skincare specialists, spiritual and alternative healing practitioners."""

CODE={"Sun":"SU","Moon":"MO","Mars":"MA","Mercury":"ME","Jupiter":"JU","Venus":"VE","Saturn":"SA","Rahu":"RA","Ketu":"RA"}

# ----- Section 15 (exclusions) and Section 16 (splitting rule), applied to the embedded libraries.
import re
EXCLUDED_KEYWORDS={"public","fire and gold","sudden developments","scandal","a life shaped by relationships","men","etc"}   # Section 15: non-professions and gender-based entries (exact keyword match); "etc" is filler
NAKSHATRA_NAMES={n.lower() for n in NAK}                                                                           # Section 15: nakshatras
def split_entry(text,c2=False):
    """Section 16: text between two semicolons is one set; in C-2 a full stop also separates sets; text in parentheses is a theme.
    Returns a list of sets: dict(keywords=[...], themes=[...], excluded=[...]). Grouping of a set into groups is left to the model (common knowledge)."""
    parts=[]
    for chunk in text.split(";"):
        for p in (re.split(r"\.\s+",chunk.strip()) if c2 else [chunk]):
            p=p.strip().rstrip(".").strip()
            if p: parts.append(p)
    out=[]
    for p in parts:
        themes=[t.strip().strip('"').strip() for t in re.findall(r"\(([^)]*)\)",p)]
        clean=re.sub(r"\s*\([^)]*\)","",p)
        kws=[]; exc=[]
        for k in clean.split(","):
            k=re.sub(r"^(and|or)\s+","",k.strip(),flags=re.I).strip().rstrip(".").strip()
            if not k: continue
            (exc if (k.lower() in EXCLUDED_KEYWORDS or k.lower() in NAKSHATRA_NAMES) else kws).append(k)
        if kws or themes or exc: out.append(dict(keywords=kws,themes=themes,excluded=exc))
    return out
LIB_C1={h:split_entry(t) for h,t in C1_TEXT.items()}
LIB_C2={}
for _ln in C2_TEXT.split("\n"):
    if not _ln.strip(): continue
    _k,_t=_ln.split(":",1); _k=_k.strip().replace("RA/KE","RA")
    LIB_C2[_k]=split_entry(_t.strip(),c2=True)
C2KEY={frozenset(k.split("-")):(k,LIB_C2[k]) for k in LIB_C2}
def combos(c,pool):
    """all three-, two- and single-planet combinations of the pool that appear in the C-2 library (no ranking, v9)"""
    out=[]
    for n in (3,2,1):
        for cmb in itertools.combinations(pool,n):
            if "Rahu" in cmb and "Ketu" in cmb: continue
            key=frozenset(CODE[p] for p in cmb)
            if key in C2KEY: out.append((n,cmb,C2KEY[key][0]))
    return out
def _occ(c,houses): return sorted(set(sum([occupants(c,h) for h in houses],[])),key=PL.index)
def pathway_sets(c,hs):
    """PTH-01 to PTH-06: sets A (houses), B, C (sub-sets), D, E. Each set is independent. Professions come from Section 16 (model step)."""
    top=max(hs.values()); houses=[h for h in range(1,13) if hs[h]==top]
    S={"A":dict(houses=houses)}
    pool=_occ(c,houses); S["B"]=dict(houses=houses,pool=pool,matches=combos(c,pool))
    subs=[]
    def add(pl,src):
        for sb in subs:
            if set(sb["pool"])==set(pl): sb["sources"].append(src); return
        subs.append(dict(pool=sorted(pl,key=PL.index),sources=[src]))
    for i_,a in enumerate(REAL):
        for b in REAL[i_+1:]:
            if parivartana_pair(c,a,b):
                hh={c.house[a],c.house[b]}; add(_occ(c,hh),"parivartana %s-%s houses %s"%(a,b,sorted(hh)))
    for p in REAL:
        if sambandha_causer(c,p):
            hh={c.house[p]}|set(c.owned[p]); add(_occ(c,hh),"sambandha %s houses %s"%(p,sorted(hh)))
    for k,sb in enumerate(subs,1): sb["label"]="C%d"%k; sb["matches"]=combos(c,sb["pool"])
    S["C"]=subs
    poolD=_occ(c,KENDRA); S["D"]=dict(pool=poolD,matches=combos(c,poolD))
    empty = not S["B"]["matches"] and not S["D"]["matches"] and not any(sb["matches"] for sb in subs)
    S["E"]=None
    if empty:
        conj=[occupants(c,h) for h in range(1,13) if h not in KENDRA and len(occupants(c,h))>=2]
        pools=[(pl,combos(c,pl)) for pl in conj]
        if any(m for _,m in pools): S["E"]=dict(step=2,pools=[p for p in pools if p[1]])
        else:
            asp=sorted([p for p in PL if (1 in c.asp[p] or 10 in c.asp[p])],key=PL.index)
            S["E"]=dict(step=3,pools=[(asp,combos(c,asp))]) if combos(c,asp) else dict(step=3,pools=[])
    return S

# ----- Sections 15 to 18: professions of each set (from the embedded libraries), keyword recurrence (CNV-02), and the text report
def _entry_items(sets_list):
    return [dict(keywords=x["keywords"],themes=x["themes"],excluded=x["excluded"]) for x in sets_list]
def profession_sets(c,S):
    """PTH-01 to PTH-06: the professions of every set, each with the combination or house it came from. Empty sets are recorded as None (No matching profession found)."""
    P={}
    P["A"]=[dict(source="house %d"%h,items=_entry_items(LIB_C1[h])) for h in S["A"]["houses"]]
    def from_matches(ms): return [dict(source="-".join(CODE[p] for p in cmb),planets=list(cmb),items=_entry_items(LIB_C2[key])) for n,cmb,key in ms]
    P["B"]=from_matches(S["B"]["matches"])
    P["C"]=[dict(label=sb["label"],sources=sb["sources"],pool=sb["pool"],entries=from_matches(sb["matches"])) for sb in S["C"]]
    P["D"]=from_matches(S["D"]["matches"])
    P["E"]=None if S["E"] is None else dict(step=S["E"]["step"],entries=[e for pl,ms in S["E"]["pools"] for e in from_matches(ms)])
    return P
def _norm(k):
    k=re.sub(r"[^a-z0-9 ]","",k.lower()).strip()
    return k[:-1] if len(k)>4 and k.endswith("s") else k
def recurrence(P):
    """CNV-02, keyword level: segments are set A, set B, each C sub-set and set D (set E is not a segment). A keyword counts once per segment.
    The grouping of keywords into profession themes (CNV-01) is a judgement step done by the model; this table is its input."""
    seg={}
    def addseg(name,entries):
        ks=set()
        for e in entries:
            for it in e["items"]:
                for k in it["keywords"]: ks.add(k)
        seg[name]=ks
    addseg("A",P["A"]); addseg("B",P["B"]); addseg("D",P["D"])
    for sb in P["C"]:
        addseg(sb["label"],sb["entries"])
    table={}
    for name,ks in seg.items():
        for k in ks:
            t=table.setdefault(_norm(k),dict(keywords=set(),segments=set()))
            t["keywords"].add(k); t["segments"].add(name)
    cls=lambda n:"Very strong recurrence" if n>=4 else "Strong recurrence" if n==3 else "Moderate recurrence" if n==2 else "Unique indication"
    rows=[dict(keywords=sorted(t["keywords"]),segments=sorted(t["segments"]),count=len(t["segments"]),classification=cls(len(t["segments"]))) for t in table.values()]
    rows.sort(key=lambda r:(-r["count"],r["keywords"][0].lower()))
    return dict(segments={k:sorted(v) for k,v in seg.items()},rows=rows)
RULE_MAP={"Section 1":"build/run (04 chart facts)","Section 2 links":"planet_link, house_link, sambandha_causer, parivartana_pair","Section 3":"house_strength (HSE-01 components 1-8, own-house lord rule)",
 "Section 4":"fts_list, ftw_list, pw, ns","Section 5":"debil_cancelled","Section 6":"yogas, involved","Section 7":"education (UES, HES, CLS gate in analyze; EDU-17 = edu17 input)",
 "Section 9":"independence (IND, DEP, HCD)","Section 10":"oddball (ODD-01 to ODD-36)","Section 11":"employment (SP, GOV, ST, PVT)","Section 12":"business, w6_links (BUS)",
 "Section 14":"run (dasha, DSH-02)","Sections 15-16":"C1_TEXT, C2_TEXT, split_entry, EXCLUDED_KEYWORDS","Section 17":"pathway_sets, profession_sets (sets A-E, no ranking)","Section 18":"recurrence (CNV-02 keyword level); CNV-01 themes, CNV-03, CNV-04 are model steps"}
def report(inp,declinations=None,edu17=None):
    r=analyze(inp,declinations,edu17); L=[]
    L.append("SCORES  "+"  ".join("%s %s"%(k,r[k]) for k in ("UES","HES","CLS","IND","DEP","HCD","ODD","SP","GOV","ST","PVT","BUS"))+"  (EDU-17: %s)"%(edu17 or "not given, counted as No"))
    L.append("HOUSE SCORES  "+"  ".join("%d:%s"%(h,r["houses"][h]) for h in range(1,13)))
    L.append("YOGAS  "+"; ".join("%s %s %s%s"%(y["id"],y["name"],"+".join(y["planets"]),"" if y["effective"] else " (not effective)") for y in r["yogas"]))
    P=r["professions"]
    L.append("SET A (houses %s):"%r["sets"]["A"]["houses"])
    for e in P["A"]: L.append("  %s: %s"%(e["source"]," | ".join("; ".join(it["keywords"])+(" ["+", ".join(it["themes"])+"]" if it["themes"] else "") for it in e["items"])))
    def show(tag,entries):
        if not entries: L.append("%s: No matching profession found"%tag); return
        L.append("%s:"%tag)
        for e in entries: L.append("  %s: %s"%(e["source"]," | ".join("; ".join(it["keywords"])+(" ["+", ".join(it["themes"])+"]" if it["themes"] else "") for it in e["items"])))
    show("SET B (pool %s)"%r["sets"]["B"]["pool"],P["B"])
    if not P["C"]: L.append("SET C: No matching profession found (no parivartana or sambandha)")
    for sb in P["C"]: show("SET %s (%s; pool %s)"%(sb["label"],"; ".join(sb["sources"]),sb["pool"]),sb["entries"])
    show("SET D (pool %s)"%r["sets"]["D"]["pool"],P["D"])
    if P["E"] is not None: show("SET E fallback (step %d)"%P["E"]["step"],P["E"]["entries"])
    L.append("RECURRENCE (keyword level; the model groups keywords into themes):")
    for row in r["recurrence"]["rows"]:
        if row["count"]>=2: L.append("  %d %s: %s in %s"%(row["count"],row["classification"]," / ".join(row["keywords"]),",".join(row["segments"])))
    L.append("  single-segment keywords: %d (kept, not discarded)"%sum(1 for x in r["recurrence"]["rows"] if x["count"]==1))
    return "\n".join(L)

def analyze(inp,declinations=None,edu17=None):
    c=build(inp,declinations); Y=yogas(c); hs,comp=house_strength(c,Y)
    ed=education(c,Y,hs,edu17); odd,oitems=oddball(c,hs)
    jl,jdet=jupiter_links(c)
    n_edu_yoga=sum(ed["elevators"][k] for k in ("EDU-19","EDU-20","EDU-21","EDU-22"))
    pravr=int(any(y["id"]=="YOG-21" for y in Y))
    CLS = odd+jl+n_edu_yoga+pravr if odd>0 else 0
    ind,dep,hcd=independence(c,hs)
    sp,gov,st,pvt=employment(c,Y,hs,ed["UES"])
    bus_f28,bdet=business(c,Y,hs)
    BUS=ind/10+bus_f28
    sets=pathway_sets(c,hs)
    profs=profession_sets(c,sets); rec=recurrence(profs)
    return dict(houses=hs,comp=comp,yogas=Y,UES=ed["UES"],HES=ed["HES"],CLS=CLS,IND=ind,DEP=dep,HCD=hcd,ODD=odd,SP=sp,GOV=gov,ST=st,PVT=pvt,BUS=BUS,
                detail=dict(edu=ed,odd=oitems,jupiter=jdet,bus=bdet,bus_f1=ind/10),sets=sets,professions=profs,recurrence=rec)


def _selftest():
    from datetime import datetime
    inp=dict(birth=datetime(1984,1,15,12,57),
     pos={"Ascendant":(2,dms("2:56:39")),"Sun":(10,dms("1:16:36")),"Moon":(2,dms("24:41:39")),"Mars":(7,dms("8:47:33")),
          "Mercury":(9,dms("8:15:25")),"Jupiter":(9,dms("5:34:15")),"Venus":(8,dms("24:16:46")),"Saturn":(7,dms("21:25:41")),"Rahu":(2,dms("21:44:32"))},
     retro={"Mars":"N","Mercury":"N","Jupiter":"N","Venus":"N","Saturn":"N"})
    # v9 expected values for the TRIAL chart (edu17 not given = No), re-based for 06_ENGINE_v7 (10_RULES_v9 working copy rev 125).
    exp=dict(UES=11,HES=10,CLS=7.5,IND=6,DEP=3,HCD=2,ODD=2.5,SP=4,GOV=1,ST=7,PVT=3,BUS=4.1)
    r=analyze(inp)
    bad=[k for k in exp if abs(r[k]-exp[k])>1e-9]
    hs_exp={1:3.5,2:0.5,3:2.5,4:0,5:-0.5,6:5,7:1,8:2.5,9:1,10:1,11:0,12:2}
    ok = (not bad) and r["houses"]==hs_exp and r["sets"]["A"]["houses"]==[6]
    ok = ok and analyze(inp,edu17="Y")["UES"]==-10 and analyze(inp,edu17="Y")["HES"]==-10
    # source libraries (Section 16): 12 house lists, 43 planet-combination lists, splitting rule, exclusions
    ok = ok and len(LIB_C1)==12 and len(LIB_C2)==43
    ok = ok and LIB_C2["MA-SA-RA"][0]["keywords"]==["science"] and LIB_C2["MO-MA"][0]["themes"][0]=="Chandra-Mangala yoga"
    ok = ok and "men" in LIB_C2["MA"][0]["excluded"] and "scandal" in LIB_C2["MA-VE"][0]["excluded"] and "etc" in LIB_C1[2][0]["excluded"]
    ok = ok and [m[2] for m in r["sets"]["B"]["matches"]]==["MA-SA","MA","SA"] and r["recurrence"]["rows"]
    print("SELFTEST", "PASS" if ok else "FAIL", bad)
    return ok
if __name__=="__main__":
    _selftest()
