# v0.1.16 mixer guitar FFT and chord roots

Plan Type: Work plan
Version: v01
Status: Developer prerelease published and verified
Created: 2026-11-30 21:21 KST
Baseline: v0.1.15 at ed3089468c5abf44d60cefff8375d5aef521e1a8
Current Completion State: Both chord priorities, optional engine cache, archive, update and three public downloads verified
Remaining Work: The approved developer delivery is complete. The longer-term 95 percent target remains open.
Next Step: Use the per-recording errors and method comparison to prioritize the next accuracy patch.
Score: 25/100 provisional. No user score recorded.

## Scope and acceptance

The user requested an independent FFT analysis of the guitar already separated by the instrument mixer. Reuse its temporary PCM, include the original selection offset and open a guitar-specific chart. Preserve whole-mix chart state, manual edits and export behavior. Work only after explicit user interaction inside the product. Reserve the stem during a job and release it after success, cancellation, errors or window closure.

Study root errors first. Read published open-source implementations and evaluate transferable ideas against the v0.1.15 baseline. Use Electra Glider and GuitarSet players 00–02 for development. Freeze both detectors before measuring You were a puppet master and players 03–05. The evaluation split is reserved for this patch and appeared in earlier published evaluations. Use exactly the same samples, references, scorer and denominators. Report root correct, wrong, abstained and exact label agreement separately. Score the six controlled accompaniment excerpts against their guitar references as a separate experiment. Treat 95% exact-label accuracy as the long-term goal.

Use isolated synthetic failures plus the full guarded software suite to detect regressions. Review worker lifetime and source isolation, confirm packaging source hashes and verify the immutable unsigned Development ZIP, update path and actual public download bytes. Preserve published assets and tag references. Native UI and listening are deferred by request. Keep source audio, reference scores and research downloads local. Public deliverables are implementation, reproducible descriptions and aggregate measurements.

2026-12-04 21:04 KST · 48/100 provisional. Matched three-way comparison verified across 182 recordings, source parity verified on six stems, and guarded tests passed. See the QA snapshot for method-specific accuracy. Native UI and audible acceptance deferred.

## Added scope confirmed December 5 KST

Keep one chord analysis action. Choose one priority (root or chord name), then an engine: original TMP FFT/CQT, Chordino, madmom, TMP with either external method, the two external methods together, or all three. Ship the new selectors in this unpublished v0.1.16. Run real engine code on demand, show corroborating labels, keep original-source and mixer results separate, and verify the final routes and distributable. Preserve the old detector benchmark and record separately how the new app modes score.

2026-12-06 20:38:19 KST · Approved developer delivery complete. Published the unsigned archive and verified all three public files by downloading their bytes. Existing assets and tag references passed preservation checks. Native UI and listening acceptance remain deferred. [Release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.16)
