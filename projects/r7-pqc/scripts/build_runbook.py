#!/usr/bin/env python3
"""Build R7 PQC's 20-page interactive runbook. Requires reportlab.
Run: python scripts/build_runbook.py
Outputs: docs/R7_PQC_Runbook.pdf, docs/RUNBOOK.md, docs/runbook-fields.json.
No network, credentials, external services or private evidence are used.
"""
from __future__ import annotations
import argparse
import html
import json
import re
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
VERSION, AS_OF = "0.1.0", "2026-12-03"
PAGE_W, PAGE_H, MARGIN, WIDTH, BOTTOM = 612, 792, 42, 528, 49
NAVY, BLUE, CYAN, RED = [colors.HexColor(v) for v in ("#102239", "#126BA3", "#46C4E7", "#BE3348")]
INK, MUTED, LINE, PALE = [colors.HexColor(v) for v in ("#223649", "#506477", "#CCDCE7", "#F1F7FB")]
WHITE = colors.white

def markdown_text(text):
    """Keep visual line breaks separated when producing the text companion."""
    text = re.sub(r"<br\s*/?>", " - ", str(text), flags=re.IGNORECASE)
    return html.unescape(re.sub(r"<[^>]+>", "", text))

def register_fonts():
    base = Path("/usr/share/fonts/truetype/open-sans")
    if (base / "OpenSans-Regular.ttf").exists():
        for name, filename in (("R7", "OpenSans-Regular.ttf"), ("R7B", "OpenSans-Bold.ttf"), ("R7I", "OpenSans-Italic.ttf")):
            pdfmetrics.registerFont(TTFont(name, str(base / filename)))
        pdfmetrics.registerFontFamily("R7", normal="R7", bold="R7B", italic="R7I", boldItalic="R7B")
        return "R7", "R7B"
    return "Helvetica", "Helvetica-Bold"

class Runbook:
    def __init__(self, outdir):
        outdir.mkdir(parents=True, exist_ok=True)
        self.outdir, self.pdfpath = outdir, outdir / "R7_PQC_Runbook.pdf"
        self.font, self.bold = register_fonts()
        self.c = canvas.Canvas(str(self.pdfpath), pagesize=(612, 792), pageCompression=1, invariant=1)
        self.c.setTitle("R7 PQC - Operational Runbook")
        self.c.setAuthor("R7 PQC | Prepared for Chadwick Powell")
        self.c.setSubject("Cryptographic discovery, migration planning and verification; interactive operational records")
        self.c.setCreator("R7 PQC reproducible runbook generator " + VERSION)
        self.fields, self.names, self.page, self.y, self.title = [], set(), 0, 0, ""
        self.markdown = ["# R7 PQC - Operational Runbook\n",
            f"Version {VERSION} | Source review: {AS_OF} | Prepared for Chadwick Powell\n",
            "This is the complete text companion to the interactive 20-page PDF. Light blue PDF controls are real text fields, selectors and checkboxes.\n",
            "The operational method is broader than v0.1. The tool organizes and assesses evidence and performs bounded local discovery; it does not actively scan networks, change keys, re-encrypt data or provide live sensors.\n"]
    def p(self, text, width=WIDTH, size=9.3, leading=13.4, color=INK, bold=False):
        style=ParagraphStyle("r7", fontName=self.bold if bold else self.font, fontSize=size,
            leading=leading, textColor=color, splitLongWords=True, allowWidows=0, allowOrphans=0)
        return Paragraph(text,style)
    def fit(self, h):
        if self.y-h < BOTTOM:
            raise ValueError(f"Page {self.page} ({self.title}) overflow: y={self.y:.1f}, need={h:.1f}")
    def new(self,title,subtitle,tag="PROCEDURE"):
        if self.page:
            self.end_page()
            self.c.showPage()
        self.page+=1
        self.title,self.y=title,680
        c=self.c
        c.setFillColor(NAVY); c.rect(0,698,612,94,fill=1,stroke=0)
        c.setFillColor(RED); c.rect(0,786,612,6,fill=1,stroke=0)
        c.setFillColor(CYAN); c.rect(0,695,612,3,fill=1,stroke=0)
        c.setFont(self.bold,8.2); c.drawString(42,766,"R7 PQC / "+tag)
        p=self.p(html.escape(title),size=22.2,leading=25.2,color=WHITE,bold=True)
        _,h=p.wrap(WIDTH,55); p.drawOn(c,42,755-h)
        c.setFont(self.font,8.4); c.setFillColor(colors.HexColor("#D1E4EF")); c.drawString(42,708,subtitle)
        c.setFillColor(LINE); c.rect(42,36,528,.6,fill=1,stroke=0)
        c.setFont(self.font,7.3); c.setFillColor(MUTED)
        c.drawString(42,23,f"R7 PQC | Operational runbook {VERSION} | Source review {AS_OF}")
        c.setFont(self.bold,8); c.drawRightString(570,23,f"{self.page:02d} / 20")
        c.setFillColor(BLUE); c.rect(0,4,612,4,fill=1,stroke=0)
        c.setFillColor(RED); c.rect(0,0,612,4,fill=1,stroke=0)
        self.markdown += [f"\n## {self.page:02d}. {title}\n",subtitle+"\n"]
    def para(self,text,size=9.3,leading=13.4,gap=7,color=INK):
        p=self.p(text,size=size,leading=leading,color=color); _,h=p.wrap(WIDTH,800)
        self.fit(h+gap); p.drawOn(self.c,42,self.y-h); self.y-=h+gap
        self.markdown.append(markdown_text(text)+"\n")
    def section(self,title):
        self.fit(25); self.c.setFillColor(BLUE); self.c.setFont(self.bold,10.1)
        self.c.drawString(42,self.y-11,title.upper()); self.y-=23
        self.markdown.append("\n### "+title+"\n")
    def procedure(self,inputs,actions,outputs,exit_criteria,source=""):
        self.para("<b>INPUTS</b>  "+inputs,size=8.9,leading=12.3,gap=7)
        for i,action in enumerate(actions,1): self.para(f"<b>{i:02d}</b>  {action}",size=9.1,leading=12.8,gap=5)
        self.para("<b>OUTPUTS</b>  "+outputs,size=8.9,leading=12.3,gap=5)
        self.para("<b>EXIT CRITERIA</b>  "+exit_criteria,size=8.9,leading=12.3,gap=7)
        if source: self.para(source,size=7.7,leading=10.2,gap=7,color=MUTED)
    def note(self,title,text):
        p=self.p("<b>"+html.escape(title)+"</b>  "+text,size=8.7,leading=12.1)
        _,h=p.wrap(WIDTH-20,400); self.fit(h+22)
        self.c.setFillColor(PALE); self.c.roundRect(42,self.y-h-14,WIDTH,h+14,4,fill=1,stroke=0)
        self.c.setFillColor(RED); self.c.rect(42,self.y-h-14,3,h+14,fill=1,stroke=0)
        p.drawOn(self.c,52,self.y-h-7); self.y-=h+22
        self.markdown.append(f"> **{title}** "+markdown_text(text)+"\n")
    def table(self,headers,rows,widths=None,size=8.5):
        widths=widths or [WIDTH/len(headers)]*len(headers)
        self.markdown.append("| "+" | ".join(headers)+" |\n| "+" | ".join(["---"]*len(headers))+" |")
        for row in rows:
            self.markdown.append("| "+" | ".join(markdown_text(v).replace("|","/") for v in row)+" |")
        for i,row in enumerate([headers]+rows):
            ps=[self.p(str(t),size=size,leading=size+3.4,color=WHITE if i==0 else INK,bold=i==0) for t in row]
            hs=[p.wrap(w-14,700)[1] for p,w in zip(ps,widths)]; h=max(hs)+14
            self.fit(h+1); x=42
            self.c.setFillColor(NAVY if i==0 else (PALE if i%2 else WHITE)); self.c.rect(42,self.y-h,WIDTH,h,fill=1,stroke=0)
            for p,w,ph in zip(ps,widths,hs): p.drawOn(self.c,x+7,self.y-7-ph); x+=w
            self.c.setStrokeColor(LINE); self.c.setLineWidth(.5); self.c.line(42,self.y-h,570,self.y-h); self.y-=h
        self.y-=10; self.markdown.append("")
    def _name(self,key):
        name=f"p{self.page:02d}_{key}"
        if name in self.names: raise ValueError("Duplicate field: "+name)
        self.names.add(name); return name
    def _field(self,key,label,x,y,width,height,choices=None,default="",mapping=None):
        name=self._name(key)
        self.c.setFillColor(MUTED); self.c.setFont(self.bold,7.6); self.c.drawString(x,y-8,label)
        ry=y-15-height
        args=dict(name=name,tooltip=label,x=x,y=ry,width=width,height=height,borderStyle="solid",
            borderWidth=.65,borderColor=LINE,fillColor=PALE,textColor=NAVY,forceBorder=True,
            fontName="Helvetica",fontSize=9.5)
        if choices:
            default=default or choices[0]
            self.c.acroForm.choice(options=choices,value=default,fieldFlags="combo",**args); kind="choice"
        else:
            self.c.acroForm.textfield(value=default,fieldFlags="multiline" if height>25 else "",
                maxlen=1400 if height>40 else 240,**args); kind="text"
        self.fields.append(dict(name=name,page=self.page,label=label,type=kind,rect=[x,ry,x+width,ry+height],
            default=default,options=choices or [],schema_path=mapping))
        self.markdown.append(f"- **{label}:** "+(" / ".join(choices) if choices else "[entry]")+
            (f" (schema: {mapping})" if mapping else ""))
    def row(self,fields,height=22,gap=9):
        self.fit(height+15+gap); gutter=12; width=(WIDTH-gutter*(len(fields)-1))/len(fields)
        for i,f in enumerate(fields):
            key,label,choices,default,mapping=(list(f)+[None]*5)[:5]
            self._field(key,label,42+i*(width+gutter),self.y,width,height,choices,default or "",mapping)
        self.y-=height+15+gap; self.markdown.append("")
    def checkrow(self,fields,gap=7):
        self.fit(22+gap); width=WIDTH/len(fields)
        for i,(key,label) in enumerate(fields):
            name=self._name(key); x=42+i*width; y=self.y-14
            self.c.acroForm.checkbox(name=name,tooltip=label,x=x,y=y,size=11,checked=False,
                buttonStyle="check",borderWidth=.65,borderColor=LINE,fillColor=PALE,textColor=BLUE,forceBorder=True)
            p=self.p(html.escape(label),size=8.2,leading=11.1); _,h=p.wrap(width-22,60)
            if h>22.2: raise ValueError("Long checkbox label "+label)
            p.drawOn(self.c,x+17,self.y-2-h)
            self.fields.append(dict(name=name,page=self.page,label=label,type="checkbox",rect=[x,y,x+11,y+11],
                default="/Off",options=["/Off","/Yes"],schema_path=None))
            self.markdown.append("- [ ] "+label)
        self.y-=22+gap
    def operator(self):
        self.row([("review_owner","Operator / reviewer"),("review_date","Date (YYYY-MM-DD)"),
            ("review_status","Status",["not_started","in_progress","blocked","complete"],"not_started")])
    def end_page(self):
        if self.page in list(range(2,18))+[19]:
            self.row([("gate_status","Procedure status",["not_started","in_progress","blocked","complete"],"not_started"),
                ("gate_evidence","Reviewer / completion evidence reference")],height=22)
    def finish(self):
        if self.page!=20: raise ValueError("Runbook requires exactly 20 pages")
        self.end_page()
        self.c.save()
        (self.outdir/"RUNBOOK.md").write_text("\n".join(self.markdown)+"\n",encoding="utf-8")
        manifest=dict(document="R7_PQC_Runbook.pdf",version=VERSION,as_of=AS_OF,pages=self.page,
            field_count=len(self.fields),note="Independent page fields; not automatically synchronized with JSON workbench. No private keys, credentials or plaintext.",fields=self.fields)
        (self.outdir/"runbook-fields.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({"pdf":str(self.pdfpath),"pages":self.page,"fields":len(self.fields),"bytes":self.pdfpath.stat().st_size}))

def pages_01_05(b):
    b.new("Operational runbook","Cryptographic discovery, migration planning and evidence-based verification","FIELD EDITION / 0.1.0")
    b.para("<b>Prepared for Chadwick Powell</b>  |  Internal, contracted and volunteer engagements",size=10.3,leading=14.2)
    b.note("Purpose","Find cryptographic dependencies, establish their actual use, plan supported changes, and verify the resulting behavior. Maintain the distinction between observed evidence, vendor statements and unresolved questions.")
    b.section("Start a controlled record")
    b.row([("engagement_id","Engagement ID",None,"","engagement.id"),("organization","Organization",None,"","engagement.organization")])
    b.row([("owner","Accountable owner",None,"","engagement.owner"),("mode","Engagement mode",["internal","contracted","volunteer"],"internal","engagement.mode")])
    b.row([("date","Assessment date (YYYY-MM-DD)",None,"","engagement.assessment_date"),("profile","Applicable profile",["undetermined","general","nss"],"undetermined","engagement.profile")])
    b.section("Use the runbook")
    b.para("<b>1. Scope first.</b> Complete pages 2-3 before collection. <b>2. Establish coverage.</b> Use pages 4-6 to organize findings. <b>3. Follow each dependency.</b> Complete the technical worksheets on pages 7-11. <b>4. Plan and verify.</b> Use pages 12-16 before closing work. <b>5. Hand over.</b> Finish pages 17-20 and attach the evidence register.")
    b.table(["Pages","Use"],[["2-4","Authority, applicability and the six NSA actions"],["5-11","Discovery, evidence and technical dependency worksheets"],["12-16","Priority waves, change control, testing and residual risk"],["17-20","Closeout, reusable records, tool workflow and sources"]],[65,463],size=8.6)
    b.para("The light blue areas are fillable. Use short entries and evidence references; attach longer records using stable IDs. Save a new copy for each engagement. Copy reusable record pages as separate files with distinct record IDs. PDF fields are not automatically synchronized with the workbench.",size=8.7,leading=12.3)
    b.para("<b>Capability boundary:</b> v0.1 organizes evidence and performs bounded local discovery. Active network testing, production changes, key operations, re-encryption and live sensors require separately authorized tools and workflows. This operating method is not a certification or agency endorsement.",size=8.7,leading=12.3)

    b.new("Engagement and scope","Complete before discovery. Authority follows the asset and the agreed activity.")
    b.procedure("Sponsor, asset owners, proposed targets, requested activities and evidence-handling rules.",
        ["Identify who can authorize each asset. For internal work, use the sponsor and system-owner process. For contracted work, bind scope to the engagement agreement. For volunteer work, obtain an accountable organization's authorization; goodwill does not extend technical scope.",
         "Record targets, exclusions, methods, windows, contacts and stop conditions. Treat new domains, certificate names, connected tenants and supplier systems as leads until separately scoped.",
         "Agree who may view evidence, where completed records are stored, when they expire, and how incidents or accidental sensitive-data exposure are escalated."],
        "An approved scope record and a collection plan tied to named owners.",
        "Authority is documented, methods are bounded, and an emergency contact is reachable.")
    b.row([("authority","Authorization / agreement reference",None,"","engagement.authorization_ref"),("approver","Authorizing person and role")])
    b.row([("scope","Explicit targets, tenants, paths and allowed methods",None,"","engagement.scope")],height=37)
    b.row([("excluded","Exclusions and third-party boundaries")],height=30)
    b.row([("window","Approved window and timezone"),("contact","Stop / incident contact and channel")])
    b.row([("stop","Stop conditions and escalation procedure")],height=30)
    b.row([("handling","Evidence location, access, retention and deletion owner")],height=30)
    b.checkrow([("approved","Scope approved"),("contact_checked","Contact confirmed"),("methods_agreed","Methods agreed")])

    b.new("Applicability and baseline","Record the governing policy before translating an observation into a finding.")
    b.procedure("System designation, contractual requirements, organizational standards and authoritative guidance.",
        ["Choose general, NSS or undetermined. CUI handling or defense-sector work alone does not establish NSS status. Obtain the responsible authority's determination and record its basis.",
         "Select the policy version and distinguish requirements from advisory planning goals. Keep NIST-standardized algorithms separate from the narrower CNSA-approved set and applicable product/profile validation.",
         "Recheck source versions at kickoff and before a change. Record qualifications, exceptions and the person who resolves ambiguous requirements."],
        "A cited baseline with applicable milestones and unresolved applicability questions.",
        "The owner accepts the baseline, or uncertain applicability remains visibly unresolved.",
        "Sources: [S01 p1, pp6-7]; [S02 pp6-8, 17-22]; [S03 footnote 4].")
    b.table(["NSS milestone","Meaning and qualification"],[
        ["2027-01-01","CNSA 2.0 required for new NSS acquisitions; apply the FAQ's profile and conditional deployment qualifications."],
        ["2030-12-31","Phase out equipment/services unable to support CNSA 2.0 unless an exception is granted; plan fielded-equipment transition."],
        ["2031-12-31","CNSA 2.0 mandated for use, unless otherwise noted. Track remaining non-QR dependencies."]],[105,423],size=8.2)
    b.row([("profile","Profile",["undetermined","general","nss"],"undetermined","engagement.profile"),("authority","Decision authority"),("reviewed","Source review date")])
    b.row([("basis","Policy / contract / designation and evidence reference")],height=30)
    b.row([("milestones","Applicable dates, exceptions and unresolved questions")],height=33)
    b.note("Use dates in context","NSS milestones are not universal enterprise deadlines. The vendor guide's 2030 references reflect ASD planning objectives and require jurisdiction-specific application. [S02; S03]")

    b.new("Six-action crosswalk","NSA PP-26-4956, December 2026, version 1.0. Exact action headings below.","REFERENCE / CROSSWALK")
    b.para("<b>INPUTS</b>  Approved scope and baseline. <b>ACTIONS</b>  Assign an owner to each applicable action, link its assets and evidence, and open mitigation records for blocked dependencies. <b>OUTPUTS</b>  A complete action register. <b>EXIT</b>  Each action is assigned, evidenced or explicitly out of scope.",size=9.0,leading=12.8)
    b.table(["NSA action [S01]","Runbook evidence and destination"],[
        ["<b>1. Inventory where cryptography is currently used</b><br/>p1","Coverage and asset records; algorithm purpose, product/version, owner and actual use. Pages 5-6."],
        ["<b>2. Move TLS services to TLS 1.3 with approved crypto profiles</b><br/>p2","Separate protocol, cipher, key exchange and authentication evidence; fallback and termination paths. Page 7."],
        ["<b>3. Stand up PQC Certificate Authorities and roots of trust</b><br/>p2","CA ownership, trust dependencies and a staged trust deployment plan. Page 8."],
        ["<b>4. Replace or reconfigure certificates, PKI, and code signing</b><br/>p3","Credential reissue, signer/verifier compatibility and controlled retirement of prior trust. Pages 8-9."],
        ["<b>5. Update and upgrade software and firmware to enable PQC</b><br/>pp3-4","Versioned vendor support, test evidence and enabled approved configuration. Pages 11, 13-14."],
        ["<b>6. Triage non-upgradable systems and add live detection for residual weak cryptography</b><br/>p4","Containment, detection ownership, POA&M and follow-up validation. Pages 15-16."]],[278,250],size=8.8)
    b.row([("action_owner","Crosswalk owner"),("review_date","Review date")])
    b.row([("exceptions","Excluded / blocked actions and linked mitigation IDs")],height=37)
    b.note("Follow the dependency","TLS migration does not replace firmware trust, and modern storage settings do not prove historical objects were migrated. Link those workstreams through asset and action IDs.")

    b.new("Discovery and coverage","Define the denominator. A clean report is meaningful only within known coverage.")
    b.procedure("Approved asset lists, network/service inventories, identity systems, repositories, storage and backup catalogs.",
        ["Build coverage rows for services, hosts, applications, certificates, PKI, firmware, cloud storage, databases, backups and offline assets. Identify the owner and available method.",
         "Collect existing configuration exports, supported metadata, inventories and approved scanner results. The v0.1 local scan yields bounded leads; active probes and authenticated platform queries are separate work.",
         "Mark surfaces assessed, partial, not assessed or excluded. Record skipped paths, inaccessible systems, unsupported formats, sampling limits and observation windows. Reconcile conflicting evidence before closing gaps."],
        "A coverage register and prioritized collection gaps linked to assets.",
        "Each in-scope surface has a method, status and limitation; unknowns remain counted.",
        "Sources: [S01 action 1]; [S03 inventory and vendor-dependency sections].")
    b.section("Repeat a row for each surface")
    for i in range(1,4):
        b.row([(f"surface_{i}",f"{i}. Surface / asset group"),(f"status_{i}","Coverage status",["not_assessed","partial","assessed","excluded"],"not_assessed")],height=20,gap=5)
        b.row([(f"method_{i}","Method and evidence reference"),(f"limits_{i}","Limitations / missing coverage")],height=27,gap=8)
    b.row([("gaps_owner","Gap owner / next collection date"),("coverage_ref","Full coverage-register reference")])

def pages_06_10(b):
    b.new("Asset and evidence record","One cryptographic purpose per record; link records that belong to the same system.")
    b.procedure("A candidate dependency, its owner and source evidence.",
        ["Record algorithm, parameters and purpose. A data-encryption key and the public-key mechanism protecting it are separate dependencies. Use linked records for certificate public keys and issuer signatures.",
         "Label evidence observed, configured, declared, inferred or unknown. Observed behavior is specific to a path/time; configuration shows intent, vendor claims show stated capability, and source matches are leads.",
         "Record stable references, dates and limitations. Verify inferred matches with the owner. Store no private keys, credentials, plaintext or raw source lines in workbench findings."],
        "A traceable asset record with a clear next verification step.",
        "Purpose and provenance are explicit; missing evidence prevents a false pass.")
    b.row([("id","Asset record ID",None,"","assets[].id"),("name","Name / related system ID",None,"","assets[].name")])
    b.row([("owner","Owner",None,"","assets[].owner"),("location","Location / product / version",None,"","assets[].location")])
    b.row([("algorithm","Algorithm and parameter set",None,"","assets[].algorithm"),("purpose","Purpose",["unknown","key_establishment","signature","data_encryption","key_wrapping","hash","password_hash"],"unknown","assets[].purpose")])
    b.row([("key_bits","Key bits / curve / group; do not guess"),("evidence_type","Evidence type",["unknown","observed","configured","declared","inferred"],"unknown","assets[].evidence_type")])
    b.row([("evidence_ref","Evidence reference and observation time",None,"","assets[].evidence_ref")],height=27)
    b.row([("uncertainty","Limitations, conflicting evidence and next verification")],height=37)
    b.row([("state","Migration status",["not_started","planned","in_progress","verified","exception"],"not_started","assets[].migration_status"),("due","Next action owner / due date")])

    b.new("TLS dependency worksheet","Supported, configured and negotiated are separate states. Record the actual path.")
    b.procedure("Scoped endpoints, client/server versions, configuration evidence and approved external TLS-tool results.",
        ["Map client to CDN, load balancer, proxy and origin; record SNI, port, termination points and each protected leg. Observe an approved connection from a known vantage point, then compare negotiated, supported and configured choices.",
         "Record protocol, cipher, key-establishment group, certificate key and issuer signature, chain validation and handshake-signature evidence separately. Mark uncollected values unknown. PQ key exchange alone does not prove PQ authentication.",
         "Test intended clients, required fallback and rejection behavior in staging. Identify approved interim configurations and unsupported services. IKE group numbers 22-24 must not be treated as TLS group identifiers."],
        "A per-path TLS record and compatibility-tested target configuration.",
        "Each termination leg is covered or declared a gap; fallback and authentication are verified.",
        "Sources: [S01 action 2 and footnote 2]; [S04]; [S05 work in progress].")
    b.row([("target","Endpoint / SNI / port"),("path","Client, termination path and vantage")],height=27)
    b.row([("supported","Supported choices - evidence reference"),("configured","Configured choices - evidence reference")],height=27)
    b.row([("protocol_cipher","Negotiated protocol and symmetric cipher"),("group","Negotiated group; unknown if not collected")],height=27)
    b.row([("cert","Certificate public key and issuer signature"),("chain","Trust chain / hostname / validity result")],height=27)
    b.row([("sig","Handshake signature / evidence gap"),("fallback","Fallback, peer and denial tests")],height=27)
    b.row([("tls_next","Target / owner / action ID / due date")],height=27)

    b.new("PKI and trust transition","Stage verifier trust before issuing credentials that depend on it.")
    b.procedure("CA hierarchy, trust stores, credential owners, use cases and supported product profiles.",
        ["Inventory roots, intermediates, templates, issuance/revocation paths and clients. Identify hardware-bound trust and managed providers; obtain supported transition evidence.",
         "Design the target hierarchy and interoperability period. Deploy new verifier trust in staging, issue test credentials, validate path building, hostname/purpose constraints and revocation, then expand through an approved canary group.",
         "Reissue production credentials in waves. Confirm all dependents accept the new path before retiring old references. Preserve recovery decisions; route credentials that cannot migrate into an exception record."],
        "A trust-dependency map with rollout, renewal and retirement owners.",
        "Required relying parties validate the intended chain; retirement and recovery gates are satisfied.",
        "Sources: [S01 actions 3-4]; [S02 pp28-30].")
    b.note("Classical is still classical","RSA-3072 or P-384 roots cited as interim choices do not become post-quantum. The target must meet the applicable profile and supported trust-chain requirements. [S01 p2]")
    b.row([("pki_id","PKI / CA hierarchy ID"),("ca_owner","CA / trust-store owner")])
    b.row([("current","Current chain and dependent clients"),("target","Target hierarchy / vendor support")],height=30)
    b.row([("stages","Trust deployment, test issuance and canary sequence")],height=30)
    b.row([("retire","Old-chain retirement criteria and recovery path")],height=30)
    b.checkrow([("trust_test","Verifier trust tested"),("reissue_test","Reissue path tested"),("revocation_test","Revocation tested")])
    b.operator()

    b.new("Signing and firmware","Follow the signer, verifier and root of trust through the product's full lifetime.")
    b.procedure("Signing services, update pipelines, devices, secure-boot documentation and vendor roadmaps.",
        ["Map software, firmware and update signatures to every verifier and boot stage. Record fixed roots, hardware limits, stateful signing dependencies and whether supported updates can change the algorithm.",
         "Arrange verifier updates before releasing artifacts signed under the new scheme. Test authentic packages, unauthorized or corrupted packages, mixed-fleet behavior, recovery mode and rollback protection using vendor-approved procedures.",
         "Re-sign artifacts you own and are authorized to publish; obtain signed updates from third-party vendors. Stage rollout, verify installation/boot, then retire superseded trust only after dependent devices pass."],
        "A signing map, staged update plan and evidence the fleet can consume future updates.",
        "Compatibility, recovery and ownership are established; fixed dependencies have replacement plans.",
        "Sources: [S01 actions 3-5, appendix p6]; [S03 hardware and firmware questions].")
    b.row([("product","Product / model / firmware revision"),("owner","Signing / fleet owner")])
    b.row([("signer","Signer algorithm and service"),("verifier","Verifier / boot stage / trust root")],height=27)
    b.row([("fixed","Fixed hardware or state-management constraints")],height=30)
    b.row([("sequence","Verifier-first rollout and vendor-signed artifact references")],height=30)
    b.row([("recovery","Recovery, rejection and rollback-protection evidence")],height=30)
    b.row([("action","Replacement / update action ID and due date")])
    b.checkrow([("stage_tested","Staging passed"),("recovery_tested","Recovery passed"),("owner_accepted","Owner accepted")])

    b.new("Historical data and keys","Current encryption settings are not proof that retained objects have changed.")
    b.procedure("Data owners, object/container metadata, backup/snapshot catalogs, key IDs and retention requirements.",
        ["Find active and historical copies: versions, exports, archives, replicas, snapshots and backups. Identify data encryption, key wrapping and password-derived protection separately; do not infer an algorithm from ciphertext appearance.",
         "If the data cipher, mode or data key needs replacement, plan supported re-encryption. If only protection of a trustworthy data key needs replacement, supported rewrapping may suffice. Changing defaults or rotating a wrapping key does not prove either operation occurred.",
         "Test migration and restoration. Preserve needed decryption keys until retained dependencies migrate or expire under policy. Handle immutable copies through retention and compensating controls; previously exposed copies cannot be recalled by re-encryption."],
        "A copy-and-key map, selected migration mechanism and recovery evidence.",
        "The owner verifies actual object coverage and restoration before old keys are retired.",
        "Sources: [S07] key rotation; [S08] existing-object defaults. Use platform-specific migration evidence.")
    b.row([("collection","Data collection / store / owner"),("copies","Versions, backups and retained copies")],height=30)
    b.row([("data_cipher","Data cipher / mode / key ID"),("wrapping","Wrapping / KDF / key version")],height=27)
    b.row([("mechanism","Selected mechanism",["undetermined","re_encrypt_data","rewrap_data_key","provider_migration","retain_and_mitigate"],"undetermined"),("method_ref","Supported method / evidence reference")],height=23)
    b.row([("recovery","Recovery test, old-key dependencies and retirement gate")],height=37)
    b.row([("coverage","Migrated / pending copy counts and exception references")],height=30)

def pages_11_15(b):
    b.new("Vendor and hardware readiness","Convert generic assurances into versioned, supportable and testable commitments.")
    b.procedure("Product inventory, procurement/renewal dates, required profile and vendor technical contacts.",
        ["Request a current cryptographic inventory or equivalent: purposes, libraries, protocols, parameters, embedded dependencies and fixed trust. Ask which exact version/configuration implements each capability.",
         "Confirm supported production availability, update method, hardware replacement, resource needs, validation evidence, licensing, lifecycle and enablement. Distinguish generally available releases from previews and roadmap statements.",
         "Record a dated response and owner. Allow time for your tests and staged rollout. Escalate absent evidence, incompatible roadmaps and long-lead replacements into procurement and mitigation plans."],
        "A vendor readiness record and a decision on update, replacement or exception.",
        "The path is supported and testable, or the gap has an owner and review date.",
        "Source: [S03]. Its 2030 questions reflect ASD planning objectives, not universal deadlines.")
    b.row([("vendor","Vendor / product / version"),("contact","Technical contact / response date")])
    b.row([("bom","Cryptographic inventory / root-of-trust evidence")],height=30)
    b.row([("availability","Availability",["unknown","available","roadmap","unavailable"],"unknown","assets[].vendor_status"),("release","Supported release / delivery date")])
    b.row([("hardware","Hardware, memory, processing and replacement needs")],height=30)
    b.row([("validation","Validation scope, module/version/mode and evidence")],height=30)
    b.row([("decision","Support/licensing, decision, action owner and next review")],height=30)

    b.new("Priority waves and rationale","Use explainable investigation and planning waves, not a compliance percentage.")
    b.procedure("Findings, coverage gaps, mission impact, exposure, data lifetime and migration lead times.",
        ["Separate legacy review, quantum migration, symmetric review, contextual review and unknowns. Quantum vulnerability is not a claim of exploitation today; strong symmetric encryption can still depend on vulnerable wrapping or exchange.",
         "Choose a wave using exposure, mission impact, fixed hardware, lead time and uncertainty. v0.1 P1 highlights exposed/critical legacy findings, hardware-bound quantum migration, flagged confidentiality scenarios and high-criticality unknowns. Other migration/review gaps are P2; remaining candidates/symmetric review P3.",
         "Treat priority as a prompt for an owner decision. For a quantum-horizon scenario, enter every assumption; compare confidentiality years plus migration years with the chosen horizon. This is planning, not a prediction of quantum arrival."],
        "An ordered queue with written reasons, owners and dates.",
        "Every first-wave item has an actionable reason; unknowns and assumptions remain visible.")
    b.row([("asset","Asset / action IDs"),("wave","Planning wave",["undetermined","P1","P2","P3"],"undetermined")])
    b.row([("impact","Mission impact / exposure / dependency breadth")],height=27)
    b.row([("confidentiality","Confidentiality years (optional)"),("migration","Migration years (optional)"),("horizon","Chosen horizon years (optional)")])
    b.row([("assumptions","Scenario assumptions; blanks mean unknown, not zero")],height=27)
    b.row([("rationale","Priority rationale, uncertainty and owner decision")],height=37)
    b.row([("owner","Action owner"),("due","Due date / review trigger")])

    b.new("Migration change plan","Make the proposed change concrete, testable and reversible where possible.")
    b.procedure("Selected assets, supported vendor procedure, approved target profile and a verified recovery baseline.",
        ["Document exact before/after behavior and dependent peers, keys, trust stores, data copies and support teams. Choose staging/canary steps and a maintenance window reflecting business impact.",
         "Link page 14 acceptance tests. Identify irreversible steps and whether rollback restores security as well as service. Preserve backups, required keys and known-good configuration using approved controls.",
         "Name the change authority and operator. Define measurable stop conditions and escalation. Obtain required production approval after the plan, tests and rollback evidence are reviewable."],
        "An ordered change package with owners, acceptance criteria and recovery actions.",
        "The change authority approves the concrete plan; prerequisites and recovery evidence are complete.",
        "Sources: [S01 actions 4-5]; [S03 implementation questions].")
    b.row([("change_id","Change ID / linked asset IDs"),("owner","Operator / change authority")])
    b.row([("before_after","Before / target algorithms, versions and behavior")],height=35)
    b.row([("sequence","Staging, canary, rollout sequence and dependencies")],height=35)
    b.row([("window","Window and business impact"),("evidence","Backup / keys / baseline evidence")],height=27)
    b.row([("stop","Stop threshold, recovery action and escalation contact")],height=35)
    b.row([("approval","Approval reference and time"),("test_ref","Acceptance / rollback test reference")])

    b.new("Acceptance and rollback gate","Verify behavior and recoverability. Configuration intent alone cannot close a change.")
    b.procedure("Approved change package, baseline, representative clients/data and expected results.",
        ["Test successful approved operation and rejection of disallowed behavior. Include relevant peers, trust validation, signatures, data access, backup restoration and performance; document untested cases.",
         "Collect before/after evidence from actual changed paths or objects. Confirm capability is enabled and used. Verify old-data migration separately from new-write defaults and key rotation.",
         "Exercise rollback or recovery in staging. Stop when required criteria fail, investigate, and retest. Mark migration verified only after the reviewer accepts evidence and residual gaps."],
        "A reproducible test record and an explicit proceed, rollback or hold decision.",
        "Required tests pass, recovery works and a named reviewer accepts residual limitations.")
    b.row([("change","Change / asset ID"),("tester","Tester / reviewer / date")])
    for i in range(1,3):
        b.row([(f"case_{i}",f"Test {i}: scenario and expected behavior"),(f"result_{i}","Actual result / evidence reference")],height=33)
    b.checkrow([("allow_test","Approved operation passed"),("reject_test","Disallowed use rejected")])
    b.checkrow([("recover_test","Recovery / rollback passed"),("compat_test","Required peers passed")])
    b.row([("limitations","Untested cases, failures and compensating controls")],height=33)
    b.row([("gate","Gate decision",["hold","proceed","rollback"],"hold"),("acceptance","Reviewer acceptance / reference")])

    b.new("Containment and monitoring","Make remaining exposure visible while replacement or migration is pending.")
    b.procedure("Unupgradable dependencies, traffic paths, approved monitoring sources and mission constraints.",
        ["Select practical segmentation, access restriction or traffic-path controls with the owner. Describe exposure reduced and remaining risk. A compensating control does not change an algorithm's properties.",
         "Use separately authorized live monitoring to identify residual legacy use. Record placement, protocols visible, opaque blind spots, collection health, baseline and review cadence. v0.1 supplies no active probes or live sensor.",
         "Tune detections to the applicable policy and validate with approved test evidence. Assign response owners; link observations to actions. Recheck after remediation and changes to products, paths or configuration."],
        "A tested containment plan, monitoring coverage record and follow-up workflow.",
        "The owner understands residual risk; controls and coverage are evidenced and reviewed.",
        "Source: [S01 action 6].")
    b.row([("asset","Residual asset IDs"),("control_owner","Control / monitoring owner")])
    b.row([("contain","Containment measure, approved scope and evidence")],height=33)
    b.row([("sensor","Monitoring source / placement / health check")],height=33)
    b.row([("gaps","Protocols visible, blind spots and unmonitored periods")],height=33)
    b.row([("trigger","Detection trigger / triage / escalation"),("cadence","Review cadence / next review")],height=30)
    b.row([("validate","Detection test and post-change validation references")],height=30)

def pages_16_20(b):
    b.new("POA&M and exception record","An exception needs an accountable decision, expiry and a path out.")
    b.procedure("An unresolved finding, affected assets, failed prerequisites or vendor/hardware constraints.",
        ["Describe the dependency and mission impact. Record why it cannot yet be removed, supported interim options, current controls and residual exposure after those controls.",
         "Break remediation into measurable milestones with owners, dates and evidence. Include vendor delivery, procurement, testing, change windows and contingency dates as needed.",
         "Obtain the appropriate risk decision and review date. Reopen when evidence changes, controls fail, scope expands or the exception expires. Keep exceptions distinct from verified migration."],
        "An assigned remediation path and any time-bounded exception approval.",
        "An authorized owner accepts residual risk and milestones, or the item remains escalated.")
    b.row([("poam","POA&M / exception ID"),("asset_ids","Affected asset / action IDs")])
    b.row([("issue","Dependency, blocker and mission impact")],height=30)
    b.row([("interim","Interim controls and residual exposure")],height=30)
    b.row([("milestones","Milestones, owners, dates and completion evidence")],height=45)
    b.row([("risk_owner","Risk decision authority"),("expiry","Expiry / next review / trigger")])
    b.row([("decision","Decision",["pending","mitigate","replace","accept_time_bounded","escalate"],"pending"),("decision_ref","Decision / approval reference")])
    b.row([("status","Current status / next measurable step")],height=27)

    b.new("Closeout and handover","Close the engagement without losing ownership of the remaining work.")
    b.procedure("Scope, coverage, inventory, action/exception registers, test records and handling terms.",
        ["Reconcile each in-scope surface and action. Deliver findings with evidence type, limitations, affected dependencies, priorities and next steps. Identify unknown/excluded surfaces rather than treating absence of findings as completion.",
         "For internal work, transfer actions to system/change owners. For contracted work, reconcile agreed deliverables and acceptance criteria. For volunteer work, provide an owner-led plan and explicit boundaries on ongoing support.",
         "Obtain deliverable acceptance and separate risk decisions. Return artifacts, revoke temporary access, and retain/delete working evidence under the agreed schedule. Record deletion verification and unresolved retention holds."],
        "A handover, continuing-action ownership and evidence disposition record.",
        "The recipient accepts deliverables and limitations; ongoing work and disposition have owners.")
    b.row([("recipient","Recipient / accountable sponsor"),("handover","Handover date / deliverable reference")])
    b.row([("coverage","Accepted scope, coverage limits and exclusions")],height=33)
    b.row([("remaining","Open actions, owners and next review")],height=33)
    b.row([("retention","Evidence retained: location / access / expiry / owner")],height=30)
    b.row([("disposal","Evidence returned/deleted; method, date and verification")],height=30)
    b.checkrow([("received","Deliverables received"),("limits_ack","Limitations acknowledged"),("access_revoked","Temporary access closed")])
    b.row([("acceptance","Typed acceptance name / role and record reference")])

    b.new("Reusable action records","Use stable IDs and evidence references; duplicate this page as a separate record file.","RECORDS")
    b.para("<b>INPUTS</b>  A scoped finding or change task. <b>ACTIONS</b>  Assign an owner and measurable completion criteria; update status with dated evidence; link retests and exceptions. <b>OUTPUTS</b>  An auditable action history. <b>EXIT</b>  Close only when the owner verifies the criteria or records an approved alternative.",size=9.1,leading=12.8)
    for i in range(1,3):
        b.section(f"Action record {i}")
        b.row([(f"id_{i}","Action ID / asset IDs",None,"","actions[].id"),(f"owner_{i}","Owner / due date",None,"","actions[].owner")],height=21,gap=7)
        b.row([(f"title_{i}","Task, target behavior and completion criteria",None,"","actions[].title")],height=33,gap=7)
        b.row([(f"evidence_{i}","Evidence / retest / exception references",None,"","actions[].evidence_ref")],height=30,gap=7)
        b.row([(f"status_{i}","Status",["open","in_progress","blocked","done"],"open","actions[].status"),(f"checked_{i}","Reviewer / date / next step")],height=21,gap=7)
    b.note("Action completion and asset verification are separate","Update an asset to verified only after its required acceptance evidence is reviewed; keep other dependencies and retained copies open.")

    b.new("Using the v0.1 workbench","The runbook describes the full operation; the companion tool supports part of it.","TOOL WORKFLOW")
    b.procedure("Approved engagement, local Python package or static browser app, and permitted evidence.",
        ["Create an engagement and choose mode/profile. The CLI provides init, scan-path, validate, assess, report and export-csv; see docs/CLI.md for syntax. Scan an explicit approved local path with bounded limits; source matches are not verified operational use.",
         "Review public-certificate and source/configuration leads, then add references and coverage limitations. Exchange schema 1.0 JSON between CLI and browser. Keep IDs stable, avoid sensitive content, and check exports after a round trip.",
         "Review categories, reasons and actions. Export a report/registers, then use the human change process. Browser data is session-only by default; deliberately export records before ending the session."],
        "A portable evidence register, explainable triage and reviewable action plan.",
        "The operator checks data, limitations and exports; results are not treated as certification.")
    b.table(["Supported by v0.1","Separate operational work"],[
        ["Bounded local discovery leads; optional public-certificate parsing","Active TLS/SSH/IPsec probes; authenticated estate-wide discovery"],
        ["Inventory, coverage, actions and deterministic triage","Trust changes, upgrades, key rotation, rewrapping and re-encryption"],
        ["JSON/CSV exchange and human-readable reports","Live sensors, continuous detection, product certification and whole-estate proof"]],[264,264],size=8.7)
    b.row([("version","Tool / policy version used"),("input","Input register / approved scan root")])
    b.row([("limits","Collector limits, skipped items and review findings")],height=33)
    b.row([("exports","Export paths, report references and reviewer")],height=27)

    b.new("Sources and review log","Source IDs resolve the references used throughout this runbook.","REFERENCE / MAINTENANCE")
    b.para("Verified for this edition on 2026-12-03. Recheck changing standards, support and agency requirements before deployment. The supplied NSA PDF was read in full; linked versions may change. Citations support facts; the worksheets are R7 implementation guidance.",size=8.6,leading=12.1)
    sources=[
        ("S01","NSA, Immediate Actions to Push Toward Post-Quantum","PP-26-4956, December 2026 v1.0; uploaded seven-page advisory.","https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF"),
        ("S02","NSA, CNSA 2.0 and Quantum Computing FAQ","October 2026 v2.2; use current version and NSS qualifications.","https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/1/CSI_CNSA_2.0_FAQ_.PDF#page=17"),
        ("S03","ASD ACSC / CISA / NSA, vendor questions","Post-quantum questions to ask your vendors; reviewed November 2026.","https://www.cyber.gov.au/publication/post-quantum-questions-to-ask-your-vendors"),
        ("S04","IETF, RFC 10024","Post-Quantum Traditional Hybrid Key Agreement Mechanisms for TLS 1.3.","https://datatracker.ietf.org/doc/rfc10024/"),
        ("S05","Becker / Jenkins, CNSA 2.0 TLS 1.3 profile","draft-becker-cnsa2-tls-profile-06, October 30, 2026; work in progress.","https://datatracker.ietf.org/doc/draft-becker-cnsa2-tls-profile/"),
        ("S06","NIST PQC standards","FIPS 203 (ML-KEM), 204 (ML-DSA), 205 (SLH-DSA). Not blanket CNSA approval.","https://csrc.nist.gov/pubs/fips/203/final | https://csrc.nist.gov/pubs/fips/204/final | https://csrc.nist.gov/pubs/fips/205/final"),
        ("S07","AWS KMS, Rotate AWS KMS keys","Rotation does not itself re-encrypt data or rotate data keys.","https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html"),
        ("S08","Amazon S3, Configuring default encryption","Default-setting changes do not change encryption of existing objects.","https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-bucket-encryption.html")]
    for sid,title,detail,url in sources:
        b.para(f"<b>{sid} | {html.escape(title)}</b><br/>{html.escape(detail)}<br/><font color='#126BA3'>{html.escape(url)}</font>",size=7.9,leading=10.8,gap=8)
    b.row([("source_reviewer","Next source reviewer"),("next_review","Next review date / policy version")])
    b.row([("updates","Changed sources, interpretation and action references")],height=30)

def build(outdir):
    b=Runbook(outdir)
    pages_01_05(b); pages_06_10(b); pages_11_15(b); pages_16_20(b)
    b.finish()

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outdir",type=Path,default=ROOT/"docs")
    build(parser.parse_args().outdir)
