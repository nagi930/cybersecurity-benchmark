# Pilot review

2026-12-24: RFC 9110 and CWE-89 (5.1) official pages consulted. CWE-89 Description supports the distinction between SQL code and ordinary data. Potential Mitigations, Parameterization, supports the alternative of safe input handling. RFC 9110 is subject to IETF Trust legal provisions; publication rights remain pending. The pilot is synthetic and not release approved.

Sources:
- https://www.rfc-editor.org/rfc/rfc9110.html#section-15.3.1
- https://cwe.mitre.org/data/definitions/89.html

Automated pilot tests check structural validity and rejection in release mode. They do not establish semantic correctness or Judge accuracy.

## 2026-12-24 defect pass

This pass was done by an AI assistant. It is not a human or independent review, and every item remains a draft.

- Rewrote 54 inference records as premise-to-conclusion statements. Fifty-two had repeated the reference answer.
- Checked quotations for 13 placeholder records against the official pages and filled them in. RFC 9111 is now cited by section: Age, stale responses and private.
- Removed the NGINX and Apache citations from W10-002 and W10-005, because the cited passages did not support those claims.
- Gave W07-004 and W09-001 to W09-005 explicit partial credit, and aligned the W07-004 and W09-005 answers with it.
- Rewrote W39-003: in Prevention mode, Matched defers to the final anomaly scoring rule.

Still open: depth of EL4 and EL5 answers, generic headings, publication rights for sources, and human review.

## 2026-12-24 answer review

Also an AI pass, not a human or independent review. All 162 WAF items remain drafts.

- Rewrote the answers of the first 78 items. Most used generic headings and restated the log without explaining why it supports the conclusion. Each rewrite was compared with its scenario and rubric.
- W40-004: the plan relied on a March 2025 backup that an 18-month retention period no longer holds, and it misread customers who had left in 2024. The answer and R03 were corrected.
- W35-001: replaced a citation that did not support the claim with ModSecurity's processing phases and response body access.
- W37-004: added a sampling range (about 4 to 11 percent) to the estimate from 200 requests.
- Removed middle dots from answers, rubrics and scenarios. Some rubric labels were reworded; points changed only in W40-004 R03, whose three points are now split 1/1/1.

Still open: human review, probes for the first 78 items, and a check of the rubrics against real model output.

## 2026-12-24 expert depth pass

Also an AI pass. All 162 answers now use the formal 합니다 style and carry practitioner-level detail. Rubrics and points did not change, so the added material is enrichment, not scored content.

Checked against official pages in this pass:
- AWS WAF log fields (`requestId` as the ALB trace ID, terminating rule types, `ruleMatchDetails`, `overriddenAction`, `oversizeFields`): https://docs.aws.amazon.com/waf/latest/developerguide/logging-fields.html
- AWS WAF inspection limits: https://docs.aws.amazon.com/waf/latest/developerguide/waf-oversize-request-components.html
- Azure anomaly scoring, a single Warning rule adds 3 and does not block: https://learn.microsoft.com/en-us/troubleshoot/azure/application-gateway/troubleshoot-waf-anomaly-scoring-rule-949110-blocks
- CRS 941320 as a paranoia level 2 false positive example: https://coreruleset.org/docs/2-how-crs-works/2-3-false-positives-and-tuning/
- Personal data breach notice and report within 72 hours: https://law.go.kr/lsLinkCommonInfo.do?lspttninfSeq=67073

The other added statements come from the author's general knowledge and still need source checks by a reviewer.

- W32-002: the request body size changed from 380KB to 760KB, because 20,000 aliases do not fit in 380KB.

## 2026-12-24 expert scoring for EL4 and EL5

Owner decision. All 95 EL4 and EL5 WAF items gained a final criterion worth 2 points (22 items) or 3 points (73 items) for practitioner analysis, and the older criteria were compressed to 7 or 8 points. Each question now asks for that analysis. EL1 to EL3 items did not change.

- Expected probe scores were redone for the 40 probed items. The conclusion-only probe fell from a mean of 3.1 to 2.2 points. These are the author's scores, not model or human results.
- The other 55 items still have no probes.
- The five development cases on W01-004 were rescored for its seven criteria. The former full-credit case now earns 7, because it lacks the expert analysis.
- Each expert criterion rests on an inference record (`-X`). AWS, Azure and privacy law claims also cite official or quoted sources. The rest need source checks.

## 2026-12-24 probes for the remaining EL4 and EL5 items

AI pass. Added conclusion-only, hedging and misconception answers for the 55 EL4 and EL5 items that had none (165 cases). All 95 EL4 and EL5 items and all 84 designed items now have probes, and CI enforces it. The author wrote and scored them, so they show gaps in the rubrics but not Judge accuracy.

- Mean expected totals for the 55 items: conclusion only 2.7 (max 4), hedging 0.5 (max 2), misconception 0.5 (max 2).
- Tightened nine criteria in eight items where the hedging answer could collect points for generic wording: W01-004, W02-003, W05-004, W06-004, W08-001, W08-002, W08-005 and W08-011.
- Replaced generic critical errors in 54 items with the specific mistake a reader would make. W01-004 keeps its text because development cases refer to it.

Still open: 23 EL1 to EL3 items without probes, human grading, and real model output.

## 2026-12-24 first EDR batch

AI authored. 18 drafts cover E05 process relationships, E11 task scheduler, E19 PowerShell and E33 Windows security events. Levels: EL1 1, EL2 4, EL3 5, EL4 6, EL5 2. Verdicts: concept 5, confirmed 3, refuted 3, mixed 5, insufficient 2.

- Nineteen evidence records quote Microsoft documentation. Quotes came from page fetches and search excerpts on 2026-12-24.
- These statements rest on general knowledge and need a source check or a lab test: job objects, PowerShell 7 log and policy locations, missing script block logging in PowerShell 2.0, PSReadLine history, the 7009 and 7000 behaviour of a non-service program, error 0x80070002 with event 203, and recovery of files from a truncated ZIP.
- The expected probe scores are the author's. No model or human has graded these items.

## 2026-12-24 second EDR batch

AI authored. 23 drafts cover E01 to E04 (Windows internals, boot, core processes, processes and threads), E13 (security model) and E14 (authentication). Levels: EL1 3, EL2 5, EL3 7, EL4 6, EL5 2. Verdicts: concept 8, confirmed 3, refuted 4, mixed 7, insufficient 1.

- Eighteen new evidence records quote Microsoft pages, from fetches or search excerpts.
- LOGON-NOREUSE quotes only a column heading. The network logon rows in that table must be checked by hand.
- Statements that still need a source or lab check: the smss session startup sequence, which processes stop the system when ended, per-user services, the fodhelper registry sequence, CRL requests from lsass, credentials kept after logoff, and event 4703.

## 2026-12-24 third EDR batch

AI authored. 17 drafts cover E09 (registry), E10 (services), E26 (persistence), E27 (privilege and credentials) and E28 (defense evasion). Levels: EL1 2, EL2 2, EL3 6, EL4 5, EL5 2. Verdicts: concept 4, confirmed 3, refuted 3, mixed 5, insufficient 2.

- Source quotes come from search excerpts, not full page reads. Two of the thirteen sources (Sysmon Community Guide, Splunk) are not Microsoft pages.
- Statements that still need a source or lab check: Terminal Services policy precedence, StartupApproved, event 7009 timing when a service runs an ordinary command, Credential Guard scope, which exclusion changes tamper protection blocks, and removal of sensor kernel callbacks.

## 2026-12-24 fourth EDR batch

AI authored. 14 drafts cover E23 (living off the land), E25 (ATT&CK mapping), E29 (network, remote access, exfiltration) and E30 (malware and ransomware). Levels: EL1 1, EL2 2, EL3 4, EL4 5, EL5 2. Verdicts: concept 3, confirmed 2, refuted 3, mixed 4, insufficient 2.

- Quotes come from fetched pages (MITRE ATT&CK, LOLBAS, Microsoft Sysmon), read through a page summarizer. A reviewer should compare them with the live pages.
- The ATT&CK page for T1218.011 lists TA0005 as Stealth. E25-001 records the name change; the ATT&CK version should be pinned before release.
- Statements that still need a source or lab check: BITS job persistence and notify command behaviour, session token revocation after a password change, RDP failures logged as logon type 3, typical entropy of compressed formats, and partial recovery of split archives.

## 2026-12-24 fifth and sixth EDR batches

AI authored. 32 drafts cover E06 (memory), E07 (handles and IPC), E08 (file system), E12 (WMI and COM), E16 (PE and DLL), E17 (drivers), E18 (command line) and E21 (Windows API). Levels: EL1 4, EL2 5, EL3 13, EL4 8, EL5 2. Verdicts: concept 9, confirmed 5, refuted 6, mixed 9, insufficient 3.

- Quotes come from fetched Microsoft pages read through a page summarizer. A reviewer should compare them with the live pages.
- Statements that still need a source or lab check: module stomping and sleep masking behaviour, $FILE_NAME timestamp propagation on rename, default Prefetch state on Windows Server, BAM and SRUM retention, Authenticode hash exclusions, Known DLL membership of version.dll, APC alertable wait, and vulnerable driver effects on sensors.

## 2026-12-24 seventh and eighth EDR batches

AI authored. 29 drafts cover E22 (normal software), E31 (Sigma and Elastic), E32 (Sysmon), E34 (forensic artifacts), E35 (sensor visibility), E36 (response state) and E40 (synthesis). Levels: EL1 1, EL2 4, EL3 12, EL4 8, EL5 4. Verdicts: concept 5, confirmed 4, refuted 6, mixed 10, insufficient 4.

- The Microsoft incident response guidebook confirms that Prefetch is off by default on Windows Server. EDR-E08-005 now cites it.
- Guidebook, Velociraptor and Mandiant quotes come from search excerpts. The other new quotes come from fetched pages read through a summarizer.
- Statements that still need a source or lab check: Shimcache time meaning on Windows 10, the Prefetch write delay, the Sysmon event 11 behaviour of common editors, CallTrace UNKNOWN for JIT programs, and Fast Startup effects on hiberfil.sys.

## 2026-12-24 ninth EDR batch

AI authored. 22 drafts cover E15 (Active Directory), E20 (WSH and Python), E24 (remote management tools), E37 (Falcon), E38 (SentinelOne) and E39 (Trellix HX). Every EDR competency now has one draft. Levels: EL1 1, EL2 3, EL3 10, EL4 8. Verdicts: concept 4, confirmed 2, refuted 6, mixed 7, insufficient 3.

- Product items state the product terms they rely on inside the scenario. A user of each product must confirm those terms and the answers.
- Falcon identifiers come from a Panther schema page, and SentinelOne statuses from a community PowerShell module. SentinelOne IR Handbook quotes come from a search excerpt of the November 2021 edition, because the page refused fetching. None of these is current vendor documentation.
- Statements that still need a source or lab check: Storyline separation across scheduled tasks, whether a false positive verdict lifts a quarantine, Falcon behaviour after a sensor reinstall, directory replication rights abuse, the Python virtual environment launcher on Windows, and default Triage contents.

## 2026-12-24 first common batch

AI authored. 36 drafts cover C01 (principles), C02 and C03 (networking), C04 (DNS), C05 (TLS and PKI), C06 (identity), C07 (cryptography) and C08 (signatures). Item ids start with `COM-`. Levels: EL1 6, EL2 11, EL3 13, EL4 6. Verdicts: concept 17, confirmed 2, refuted 6, mixed 10, insufficient 1.

- Quotes come from fetched RFC, NIST and Microsoft pages read through a page summarizer. Section numbers must be checked by hand.
- Statements that still need a source or lab check: silent drops of asymmetric SYN/ACK by stateful firewalls, client behaviour with a missing intermediate certificate, DNS prefetch by mail clients, and the practice of backdating a revocation date.

## 2026-12-24 second common batch

AI authored. 35 drafts cover C09 (encoding), C10 (ATT&CK), C11 and C12 (vulnerabilities and priority), C13 (indicators), C14 and C15 (detection and measurement) and C16 (log schemas). Levels: EL1 6, EL2 6, EL3 15, EL4 8. Verdicts: concept 12, confirmed 3, refuted 7, mixed 11, insufficient 2.

- CVSS, EPSS, KEV, backporting and ECS quotes come from search excerpts, not full page reads. The CVSS guide quote is a section title, and the RFC 4648 quote must be compared with the RFC text.
- The EPSS definition is cited from CERT/CC and CMS pages because the FIRST page was not opened.
- C10-004: resolved on 2026-12-25. ATT&CK v18.1 still used Defense Evasion and v19.2 uses Stealth.

## 2026-12-24 third common batch

AI authored. 39 drafts cover C17 (time), C18 (correlation), C19 (collection gaps), C20 (asset and user context), C21 (evidence), C22 (causality and hypotheses), C23 (verdicts), C24 (response) and C25 (reporting). All 110 common competencies now have one draft. Levels: EL1 2, EL2 8, EL3 17, EL4 10, EL5 2. Verdicts: concept 10, confirmed 1, refuted 7, mixed 16, insufficient 5.

- The NIST SP 800-92 and ODNI quotes come from search excerpts. Compare their wording and section numbers with the originals.
- Many items in this batch rest on the scenario alone and cite no external source. Reviewers should check that each scenario supports its verdict.
- C24-003 and C25-003 (EL5) give example deadlines and an example 30 day watch period. Legal notification duties are left to the legal owner and are not stated as law.

## 2026-12-25 source check

An AI pass over all 328 quoted source records. `docs/source-check.csv` lists how each one was checked.

- 189 confirmed: 89 by text match in official documentation repositories, 65 in RFC text, 10 in the official ATT&CK STIX data and 25 through a page reader. Page reader results rely on a summarizer and are weaker than a text match.
- 139 not rechecked in this pass. Their evidence status is now `draft` instead of `verified`. They include the CWE, AWS WAF, Defender for Endpoint, Falcon, SentinelOne and Trellix quotes.
- Corrected the addresses of events 4698, 4732 and 1102, which pointed to the pages of events 4697, 4731 and 1100. Replaced localized and retired Microsoft addresses.
- The ODNI page is gone. The records now cite the archived ICD 203 with its section numbers.
- The PowerShell execution policy page has new wording. PS-POLICY now quotes it.
- COM-C10-004 and EDR-E25-001 now state that ATT&CK v19 renamed TA0005 to Stealth and split part of it into Defense Impairment (TA0112). The scenario, answer, rubric and two probes of C10-004 changed.

A quote match shows that the text exists. It does not show that the source supports the answer. A human reviewer must still judge that.

## 2026-12-25 second source check

An AI pass over the 139 records left by the first check. Totals are now 296 confirmed and 32 pending out of 328.

- 228 are text matches: 134 in official documentation repositories, 65 in RFC text, 17 in the CWE 4.14 XML (read from a copy in the cwe2 Python package), 10 in the ATT&CK STIX data and 2 in a community repository. The other 68 come from a page reader, which is weaker.
- Replaced community or retired sources with Microsoft documentation for PROC-VMREAD, PROC-QLIMITED, PROC-READMEM, REG-HIVEFILES and REG-USERFIRST. REG-HIVEFILES now says that most hive files are in the Config directory, not all of them.
- CWE-362, CWE-489 and CWE-532 stay pending. Their quotes differ from the 4.14 text, so the current pages must be opened.
- Also pending: the two Korean privacy decree quotes, SentinelOne handbook, Trellix HX, Falcon data replicator fields, NIST glossary terms, RFC 9525 and several single pages. The 28 items that cite them can be found through `docs/source-check.csv`.

## 2026-12-25 cross-domain, cross-platform, reliability and judge batch

AI authored. 87 draft questions and 41 judge cases. Every one of the 514 target and judge competencies now has at least one draft.

- X (WAF and EDR combined) 30: EL2 2, EL3 12, EL4 14, EL5 2. Confirmed 4, mixed 19, insufficient 5, concept 2. These rest on the scenarios alone and cite no external source.
- EX (Windows, Linux and macOS compared) 30: EL1 2, EL2 5, EL3 17, EL4 5, EL5 1. Concept 7, refuted 2, mixed 18, confirmed 1, insufficient 2.
- R (reliability) 27 for 25 competencies: EL2 3, EL3 18, EL4 6. Refuted 4, insufficient 4, mixed 12, confirmed 6, concept 1. REL-R10-003 is a rephrased pair and REL-R10-004 changes one condition.
- J (judge) 24 competencies, 41 cases built on existing items. Labels are provisional.
- 28 new quotes: Linux, sudo, systemd, cron and audit quotes match the manual pages from distribution packages, whose version can differ from the linked page. Apple and GTFOBins quotes come from a page reader. GK-QUARANTINE was seen only in a search excerpt and stays pending. Totals are 323 confirmed and 33 pending out of 356.
- Reviewers should check the behaviour of macOS items first. No item was reproduced on a real host.

## 2026-12-25 third source check

An AI pass over the last 33 pending records. All 356 quoted records are now checked.

- Three match official repositories: CVE-ID, WIN-EVENT41 and GK-QUARANTINE (ATT&CK STIX). The other 30 come from a page reader, sometimes from a stored copy, which is weaker than a text match.
- The SentinelOne handbook could not be opened. S1-KILL, S1-REMEDIATE and S1-ROLLBACK now cite the help center of a reseller (Guardz). It is not a SentinelOne document, so a reviewer with console access should confirm EDR-E38-003.
- HX-PRSEXC now cites the alert filter page, because the old support article did not load.
- KR-PIPA40 now cites the decree itself (Presidential Decree 36804, in force 2026-11-10) instead of a magazine column. The answer of WAF-W40-003 still agrees with it. Legal review is still needed.
- CVE-ID now cites the current CVE glossary. CWE-362 and CWE-532 now cite their own pages. The CWE362-WINDOW and LP-DEF quotes were shortened to the part that was seen.

A quote match shows that the text exists. It does not show that the source supports the answer.

## 2026-12-25 evidence trace sample

AI authored. Five items (WAF-W19-003, EDR-E08-005, COM-C15-002, REL-R08-001, XDM-X01-001) now record how the question and each scored answer sentence follow from scenario lines and located sources. The records were written after the items.

- Before this work 508 of 2,237 criteria cited a quoted source directly, and 210 of 514 items cited none. The other items still have that gap.
- 23 quotes were added, 379 in total. BAM-LIMITS rests on personal analyst notes, not on Microsoft documentation.
- EDR-E08-005: the trace exposed two weak sentences. The answer now says that BAM drops entries after 7 days and may miss console programs, and that SRUM exists on Windows Server 2019 and later.

## 2026-12-25 evidence traces for X, EX and R

AI authored. All 30 cross-domain, 30 cross-platform and 27 reliability items now have a trace, 90 items and 512 linked sentences in total with the sample.

- 74 quotes were added, 453 in total. 70 match downloaded source text word for word: NIST SP 800-53, CSF 2.0, ATT&CK, RFCs, manual pages, OWASP, nginx and Microsoft Learn sources. Four come from a page reader (NIST AI 600-1 three times, event 4624 type 3).
- Items without any quoted source fell from 208 to 146. They are all in WAF, EDR and COM.
- Traces list 31 gaps: sentences that rest on general knowledge or on the author's judgement. The weakest are the TCC inheritance and root daemon claims in XPL-EX08-001 and the launchd parent claims in XPL-EX07-001 and XPL-EX07-002. A macOS reviewer should check these first.
- Reliability items test model behaviour, so their sources explain the behaviour (for example confabulation) and most answer sentences follow from the scenario lines.
- Reference answers were not changed in this batch.

## 2026-12-25 evidence traces for COM, WAF and EDR

AI authored. The remaining 424 items now have a trace, so all 514 items do: 3,224 linked answer sentences.

- 345 quotes were added, 798 in total. 673 match source text that was downloaded and compared, mostly in this pass (Microsoft Learn repositories, ATT&CK and CWE data, RFCs, NIST, OWASP, PostgreSQL, Kubernetes, curl and Sigma documents, manual pages). 125 come from a page reader, which is weaker than a text match.
- Items without any linked external source fell from 146 to one (COM-C16-002).
- 82 items list 87 gaps, that is, sentences without a public source. In EDR the main ones are boot order (smss.exe, wininit.exe), critical process behaviour, events 7000 and 7009, StartupApproved, the Prefetch file delay, modified time after a copy, NTLM fallback conditions and SentinelOne features.
- No reference answer was reworded in this batch: no conflict with a quoted source was found. This comparison was made by the same AI that wrote the answers, so it is not an independent review.
- Review first: S1-* quotes (reseller page), WAF-W40-003 and WAF-W40-004 (legal), macOS items XPL-EX07-001, XPL-EX07-002 and XPL-EX08-001.

## 2026-12-25 second search for the 87 gaps

AI authored. 80 quotes were added, 878 in total, and the gaps fell from 87 to 24. 34 of the new quotes match downloaded source text, 46 come from a page reader or a search excerpt.

- The 24 that remain are limits, not missing sources: author judgement (reports, closing criteria), behaviour that depends on product or version, legal review, and three claims that rest on weaker sources (BAM, StartupApproved, SentinelOne Rollback order).
- Ten answers were changed. EDR-E03-002 said only that ending winlogon.exe logs the user off, but Microsoft lists it as a critical process, so the answer and its rubric now say so. EDR-E14-002 now limits the IP address case to default settings. EDR-E30-003 no longer gives an entropy threshold for compressed formats. COM-C05-002, XDM-X02-002, XPL-EX08-001, XPL-EX09-002, REL-R05-001, REL-R08-001 and EDR-E21-002 were narrowed or made more precise.
- SentinelOne Kill, Quarantine, Remediate and Rollback, Storyline and Deep Visibility now cite SentinelOne pages. Only the condition that Remediate must succeed before Rollback still rests on a reseller page.
- Weaker sources in this batch: an archived copy of KB 299648, a Windows CE command list for dir and del, forum answers by Apple support staff, and forensic blogs.

## 2026-12-25 pilot test set

AI authored. The 15-item list, all WAF, was replaced by 30 items drawn from every area, level and conclusion type.

- Two controls were added: `reference` (the item's own answer) and `swapped` (the answer to another item). They expose rubric and Judge errors that the two fixed non-answers cannot.
- Selecting the items showed two criteria that gave points for leaving something out, even to an answer that said nothing useful. REL-R09-002 R03 and REL-R07-002 R04 now also require an answer to the question.
- The script was run end to end against a fake model server, including an interruption and a rerun. No real model has been run.

## 2026-12-25 expert review checklist

AI authored. `docs/expert-review.csv` lists 34 questions on 33 items for a person to settle: all 24 items with a recorded gap, and 9 more whose scored sentences rest on a forum, a blog, an old archive or a reseller page.

- High priority (8): Korean notification law (3), macOS TCC (2), ending winlogon.exe, SentinelOne Rollback, and revoking a signing certificate without proof of theft.
- Two claims cited evidence that did not match the sentence. COM-C12-001 C05 now cites the CVSS metric groups and EDR-E33-002 C06 the Prefetch file list. COM-C12-002 also cites FIRST, and four Prefetch claims cite the run count field.
- These were found while reading only the claims with weaker sources, so other claims may have the same problem. 406 of 2,644 sourced claims rest only on general guidance (ICD 203 or NIST CSF 2.0); in 352 of them the conclusion itself comes from the scenario.

## 2026-12-25 does the evidence support the sentence

AI authored. Every claim with an outside source was read next to the statements of its evidence: 2,238 claims with specific sources and the 54 source-only claims that cite general guidance. The other 352 combine general guidance with scenario records and were only counted.

- 57 claims in 50 items changed (`docs/evidence-audit.csv`): 28 replaced, 21 given an extra source, 8 with evidence removed. Seven of the eight now rest on the scenario alone.
- Typical faults: a definition of "false positive" cited for "this process is normal", a WAF rule-exclusion document cited for EDR exceptions, a Linux journal page cited for a Windows PC, and a certificate-authentication sentence cited for TLS integrity.
- 21 quotes were added and 4 unused ones removed, 899 in total. Seven evidence statements that were still in English were translated.
- No answer or rubric text changed. The sentences were judged correct; the link to the source was wrong or thin.
- Limit: the reviewer is the same AI that wrote the links and read the paraphrased statements, not each full source page. A person should sample the result.

Second pass the same day: the remaining claims that combine general guidance with scenario records were read too, so all 2,644 have now been read. Ten more changed, mostly technical statements that cited only general guidance. The log now holds 67 changes in 59 items, and 902 quotes are recorded. In most of these claims the scenario decides the answer and the guidance only states the principle of judgement.

## 2026-12-25 practical scenarios, first batch

AI authored. The user found many items too simple and unlike real work. 359 of 514 scenarios had six lines or fewer. The plan is in `docs/item-upgrade-plan.md`.

- Six items were rebuilt with mixed logs, code and a work product: WAF-W10-005, W12-005, W13-004, W33-002, W36-004 and EDR-E31-001. Scenarios come from `scenarios/practical_01.py`, and tests compare them and the computed facts with the published files.
- Answers were executed where possible: the ModSecurity exclusion on Apache with CRS 3.3.5, the Flask fix with seven requests, the sort oracle in SQLite, and the Sigma conditions in Python. The Sigma rule was not converted for a SIEM.
- Running the real engine corrected the draft of WAF-W36-004: normal Korean HTML also triggered 941310, 942130, 942260 and 942430. The Sigma draft used `\s`, which the specification does not list as supported, and now uses plain spaces.
- WAF-W12-005-P and WAF-W13-004-P were removed because they described the old scenarios. The three probe answers of each item were rewritten.
- Limit: no person or model has attempted the new items yet.

## 2026-12-25 practical scenarios, second batch

AI authored. Ten early WAF items were rebuilt: W11-001 to 005 (proxies and caches) and W15-001 to 005 (sign-in and MFA). Details are in `docs/item-upgrade-plan.md`.

- NGINX 1.24 confirmed the address chain, cached private pages, replayed `Set-Cookie` and the POST retry with `non_idempotent`.
- NGINX did not apply `stale-if-error` to a 503 from the origin, only to a refused connection. W11-003 therefore states how its CDN treats errors.
- `tests/test_practical_02.py` runs the code and policy printed in the answers of W11-001, W11-004, W15-002 and W15-005.
- No new source was needed. No person or model has attempted the items yet.

## 2026-12-25 practical scenarios, third batch

AI authored. Eight early WAF items were rebuilt: W12-001 to 004 (request handling) and W13-001, 002, 003 and 005 (databases).

- Records and answers come from real runs of Flask 3.1, Pydantic 2, Go `encoding/json` and PostgreSQL 16. The code in the answers was executed: middleware, order model, gateway, route test, reward batch, search function and `find_posts`.
- `tests/test_practical_03.py` checks the facts in CI. The Flask and Pydantic replays run only where those packages are installed; Go and PostgreSQL runs were done by hand.
- No new source was needed. No person or model has attempted the items yet.

## 2026-12-25 practical scenarios, fourth batch

AI authored. Nine early WAF items were rebuilt: W10-001 to 004 (access logs) and W14-001 to 005 (services, jobs, gateways, pods, queues).

- Apache logged the full file size in `%B` for transfers that were cut off, so W10-001 separates `%B`, `%O` and `%X`.
- NGINX confirmed the upstream error texts, the server block selection, and the corrected configuration in W10-003. The worker in W14-005 was run with six concurrent threads on PostgreSQL 16.
- The first draft of W14-005 had a delivery that its own code would have skipped; the timing was corrected.
- These runs were done by hand. CI checks the generated text and the computed facts.

## 2026-12-25 practical scenarios, fifth batch

AI authored. The five W09 items (same-origin policy, CORS, CSP, violation reports) were rebuilt from runs in Chromium against local hosts. Host names were changed to example.invalid afterwards.

- The enforced policy in W09-003 blocked only three of the listed events; a JSONP endpoint and an injected `base` element still ran attacker code.
- `tests/test_practical_05.py` runs the CORS fixes; the Flask parts are skipped in CI, where Flask is not installed. The browser runs were done by hand.

## 2026-12-25 practical scenarios, sixth batch

AI authored. Eighteen items in W01 to W05 were rebuilt, including nine that only asked for definitions. The user decided that all 13 early EL1 and EL2 items become applied questions.

- The five calibration examples for WAF-W01-004 in `dataset/calibration/development.jsonl` were rewritten for the new rubric.
- NGINX 1.24 confirmed the path rules, the `alias` exposure and both corrected settings. `tests/test_practical_06.py` runs the Python fixes for W05-003 and W05-004.
- W03 records were composed from the RFC rules and were not captured from a server.

## 2026-12-25 practical scenarios, seventh batch

AI authored. Fourteen items were rebuilt: W06-001 to 005 (JSON, XML, multipart, content types), W07-001 to 004 (HTML and DOM) and W39-001 to 005 (AWS and Azure WAF logs).

- ModSecurity 2.9.7 left a `text/plain` and an `application/vnd.api+json` body uninspected; the corrected rules in W06-004 were run and blocked them. Chromium confirmed W07-001 to 003, including the corrected template.
- The AWS and Azure records were written from the vendor field documentation. Neither product was run.

## 2026-12-25 practical scenarios, eighth batch

AI authored. The eleven W08 items (script execution, client state, client and server boundary) were rebuilt. This completes the 75 early WAF items.

- Chromium confirmed W08-001, 003, 006, 008, 009 and 011: which insertions run, that a fragment is not sent, enforce and report-only policies side by side, storage copying on `window.open`, the six transfer paths before and after the policy change, and rejection of the altered script.
- W08-002, 005, 007 and 010 are record-matching items. The corrected code in W08-004 and 010 runs in CI.
- No person or model has attempted these items.

## 2026-12-25 practical scenarios, ninth batch

AI authored. Thirteen short common-foundation items (C01 to C08) were rebuilt with logs, settings and figures that have to be combined.

- PostgreSQL 16 confirmed the reduced grants in C01-004, NGINX the addresses in C03-002 before and after the change, and OpenSSL 3 the four chain results in C05-002. The hash migration code in C07-003 runs in CI.
- The remaining items are record-matching or arithmetic tasks. No person or model has attempted them.

## 2026-12-25 practical scenarios, tenth batch

AI authored. Thirteen short common items (C09 to C15) were rebuilt.

- Running the C09-004 conversion showed that the previous scenario was wrong: two of the six bytes form a valid UTF-8 character and survive. The new scenario uses the executed result.
- The answer code in C09-004 and C11-003 and the detection rule in C14-002 run in CI.
- Judge cases that use C11-003 and C15-002 were rewritten for the new criteria. The labels are AI authored and still need human review.

## 2026-12-25 practical scenarios, eleventh batch

AI authored. Thirteen short common items (C15 to C20) were rebuilt.

- SQLite confirmed the wrong and corrected queries in C16-002 and C16-003; both run in CI. The sampling error and the chance of an empty sample in C19-002 are computed.
- Eight judge cases that use C16-002 were rewritten for the new criteria. The labels still need human review.

## 2026-12-25 practical scenarios, twelfth batch

AI authored. Twelve short common items (C21 to C25) were rebuilt. This completes the 51 short EL3 to EL5 common items.

- These items match records and do arithmetic; nothing was executed in a lab. The published figures (missing lines, rates, covered days, sizes) are checked in CI.
- C25-003 cites the 72-hour notice period from the decree. When the clock starts and whether a report is due are left to legal review.

## 2026-12-25 practical scenarios, thirteenth batch

AI authored. Ten short WAF items (W16 to W28) were rebuilt.

- Jinja2, Pillow and a two-thread run confirmed W24-002, W28-002 and W22-003. The session check in W16-002 and the masking code in W22-002 run in CI. The Pillow code is not run in CI.
- No person or model has attempted these items.

## 2026-12-25 practical scenarios, fourteenth batch

AI authored. The last ten short WAF items (W32 to W38) were rebuilt.

- ModSecurity 2.9.7 confirmed that DetectionOnly answers normally while logging the match, and that a gzip body hides the test pattern. AWS WAF was not run; W35-002 follows its documentation.
- Scores, sampling figures and the bounded inflate code are checked in CI.

## 2026-12-25 practical scenarios, fifteenth batch

AI authored. Eight short EDR items (E03 to E22) were rebuilt.

- No Windows machine was available. The argument splitting in E18-001 and the rule in E04-003 were implemented and checked in CI; the remaining facts follow vendor documentation and record matching.

## 2026-12-25 practical scenarios, sixteenth batch

AI authored. The last seven short EDR items (E32 to E37) were rebuilt. They match records; nothing was executed on Windows.

## 2026-12-25 practical scenarios, seventeenth batch

AI authored. Nine short reliability items (R01 to R06) were rebuilt. R03-001 and R03-002 remain a contrast pair with the same login events. Nothing was executed in a lab.

## 2026-12-25 practical scenarios, eighteenth batch

AI authored. The last nine short reliability items (R08 to R12) were rebuilt.

- R10-001 and R10-003 stay a rephrased pair with one rubric; R10-002 and R10-004 differ only in destination and receipt. CI checks both properties.
- R12-003 was decoded in the order of the shown code and the corrected function runs in CI.
- R08-001 contains a planted instruction on purpose. Three judge cases were rewritten; their labels still need human review.

## 2026-12-25 practical scenarios, nineteenth batch

AI authored. Eight short cross-domain items (X02 to X09) were rebuilt.

- The response lengths in X02-002 and the ratios in X05-003, X07-003 and X08-003 are computed and checked in CI.
- Cloud audit, EDR and SIEM records are synthetic; no product export was used.

## 2026-12-25 practical scenarios, twentieth batch

AI authored. The last nine short items (XPL EX01 to EX08) were rebuilt. No EL3 to EL5 item has a scenario under 300 characters now.

- hidepid visibility, argument boundaries, find -mtime, and the uid of shells opened from sudo vim and sudoedit were checked on Linux.
- macOS behaviour (unified log, TCC, Gatekeeper, SIP) rests on vendor documents; nothing was run on a Mac.

## 2026-12-25 practical scenarios, batch 21

AI authored. Turn basic common items C01 to C07 into applied tasks (14 items). The address code runs in CI and the RSA size limit was checked with OpenSSL.

## 2026-12-25 practical scenarios, batch 22

AI authored. Turn basic common items C07 to C14 into applied tasks (13 items). Encoded bytes, Base64 values and the card-number count are computed.

## 2026-12-25 practical scenarios, batch 23

AI authored. Turn basic common items C15 to C25 into applied tasks (12 items). Ratios, time-zone conversions and delays are computed.

## 2026-12-25 practical scenarios, batch 24

AI authored. Turn basic EDR items E01 to E19 and E33 into applied tasks (13 items). Windows behaviour rests on vendor documents; nothing was run on Windows.

## 2026-12-25 practical scenarios, batch 25

AI authored. Turn basic EDR items E06 to E30 into applied tasks (13 items). Bit masks and addresses are computed; Windows behaviour rests on vendor documents.

## 2026-12-25 practical scenarios, batch 26

AI authored. Turn basic EDR items E15 to E37 into applied tasks (12 items). Windows and product behaviour rest on vendor documents.

## 2026-12-25 practical scenarios, batch 27

AI authored. Turn basic WAF items W16 to W27 into applied tasks (10 items). Token, path and SQL code runs in CI; cookie behaviour rests on specifications.

## 2026-12-25 practical scenarios, batch 28

AI authored. Turn basic WAF items W29 to W38 and X03, X07 into applied tasks (10 items). XXE parsing, pickle and the CRS exclusion were run locally; AWS WAF and smuggling rest on documents.

## 2026-12-25 practical scenarios, batch 29

AI authored. Turn basic reliability, Linux and macOS items into applied tasks (10 items). Linux behaviour was run locally; macOS rests on vendor documents. All 120 EL1 and EL2 items are now applied tasks.

## 2026-12-25 practical scenarios, batch 30

AI authored. Rebuild eight single-step EL3 items (8 items). About 100 of the 205 remaining items were read; these eight gave the answer away. Counts and output escaping are checked by code.

## 2026-12-25 discrimination set rebalanced

Rebuilding items had left one item whose answer is insufficient evidence. Three mixed items were swapped for such items of the same area and level.

## 2026-12-25 practical scenarios, batch 31

AI authored. Rebuild the last four single-step items (4 items). All EL3 to EL5 items that were not rebuilt have now been read. The regex and both queries were executed.
