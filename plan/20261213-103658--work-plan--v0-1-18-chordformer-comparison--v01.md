# ToneMatch TMP recognition study and optional model integration

Plan Type: Approved work plan
Workstream: ChordFormer root estimation and MuQ-BTC chord label comparison
Version: v01 for v0.1.18
Status: Developer prerelease published and verified
Created: 2026-12-13 10:36:58 KST
Last Updated: 2026-12-13 16:00:07 KST
Related Plan: v0.1.17 private feedback and icons, delivered
Current Completion State: Delivery verified. MuQ-BTC results are from published predictions only.
Completed So Far: Verified local ChordFormer analysis, paired recording study, Windows ZIP and public downloads.
Remaining Work: Local MuQ-BTC inference, visual and listening acceptance and the long-term accuracy goal remain open.
Current Blockers: A verified public copy of the submitted MuQ-BTC classifier remains unavailable.
Next Step: Reassess local MuQ-BTC inference if verified classifier weights become available.

## Objective

Give a player choosing a method for an unfamiliar recording an honest choice between recognizing harmonic roots and estimating the full chord label. The owner asked to try ChordFormer for roots and MuQ-BTC for detailed chords. Compare the two approaches with the current product under the same scoring rules, both alone and in combinations. Treat a recommendation as a measurable claim. Keep the ability to inspect a candidate and its basis, change the method independently of the objective, and correct errors on the existing chart. The long-term target of 95 percent agreement is an aspiration. It is independent of the owner's acceptance of verified developer prereleases below that level.

Treat the request to continue following the presented scope choices as approval for the feasible model and research route. Recheck for a released MuQ-BTC classifier before concluding that this route is necessary. Include working recognition options only when the associated inference can be exercised with input audio on this computer. If the exact MuQ-BTC model is unavailable, retain its published intervals in a reproducible paired analysis. Report that limitation conspicuously. A generic MuQ embedding, an unrelated chord network, or a classifier trained on the evaluation songs would answer a different question. Keep the existing default for people who have saved no preference and respect deliberate selections on restart.

## Establish the evidence and boundaries

Confirm the installed runtime, public release and current source at the start. Existing private research folders belong to the owner. Keep all audio, cached models, annotations, source recordings and temporary probes outside version control. Reuse the already decoded evaluation material where its checksum matches the prior recording study. Respect the no-window and no-playback requirement throughout, including tests of the frozen application and any inspection of external resources. Work with existing packages. Require a distinct user decision before installing additional packages or starting a paid service.

Validate the upstream source for each candidate. Check the retained ChordFormer snapshot against the authors' description of five folds. Inspect tensor structure, expected inputs, dimensions, pitch encoding and sequencing assumptions. A successful file transfer by itself provides no evidence of an accurate port. Use the existing PyTorch and audio stack to implement a narrow CPU inference path based on the documented architecture. Prefer simple mathematical operations and verifiable interfaces. Treat files downloaded for recognition as data. Require known lengths and strong hashes. Use restricted loading, constrain the resources required for long recordings, and avoid any dependency on remotely executed Python code. Keep third-party models separate from the application release. Include attribution to the work and its predecessors and explain which components are specific to ToneMatch. If the release does not include appropriate redistribution terms, ship the original integration and retrieve optional inputs directly from the documented origin only when needed.

Seek a verifiable source for the submitted MuQ-BTC weights, including the trained classifier and inference configuration. Preserve the distinction between the research submission and other projects that happen to use similar components. Treat precursor and related models as technical references only. Confirm what the labels can express. In particular, a model without an inversion output cannot establish a separate bass note. The current product must retain its ability to represent slash chords, suspended chords, richer extensions, ambiguous events and user edits. Avoid converting an unsupported or silent region to an ordinary major chord by default.

## Product behavior

Work inside the existing chord analysis controls. Keep the full source as the harmonic reference and preserve the separate FFT action in the guitar mixer. Maintain the current distinction between the priority, the recognition method and the selected estimate. Make optional choices comprehensible in both Korean and English. Give a clear notice of initial downloads, the size or cost of a new method, local processing, model availability and offline reuse. A failed optional download must leave the other methods usable. A cached file with modified bytes must fail verification before the model is loaded. Ensure cancellation and failed analysis return control of device selection. Retain previous results and avoid any background audio output.

Use evidence from recognized time intervals to compare model and legacy results. Prefer intact predictions to arbitrary combinations of a root from one engine and a quality from another. Preserve interval ordering, clip frame boundaries to the actual duration and handle estimates that stop before a song ends. Avoid assumptions that the lowest note determines the harmonic root. Preserve ambiguous and missing candidates. Expose the source of any chosen label in the details and support the selected engine in saved analysis, load, correction, feedback, export, and localized presentation. Keep credentials, input paths and recording titles outside of the narrow feedback contract. The new version must keep reading old files and settings.

Choose the simplest practical combination that can be compared using exactly the same procedure during measurement and normal use. Keep derived labels visibly distinct from the published model if the runtime uses a locally designed decoder. Keep the source of every claim clear. Any advisory percentages must name the measured group. Assign no live role to a model that exists only in the research results. Existing recommendations should be reconsidered if a fully exercised choice improves results, taking account of the low number of full-band recordings and possible regressions on solo guitar.

## Paired measurement

Use the earlier recognition baseline on the two public full mixes and the GuitarSet performed annotations. Check the waveform hash for each recording and bind each evaluation to the corresponding label file. Use the exact reference boundaries and time intersections for each method. A new set of boundaries cannot increase the denominator simply by subdividing a sustained harmony. Score root agreement on all eligible tonal intervals. Score strict chord agreement using the prior supported vocabulary, requiring root, complete pitch-class content and bass. Include the amount of previously correct time lost and newly correct time gained. Keep uncovered intervals in the relevant denominators. Evaluate every available eligible recording where practical, record any exclusions and the reason, and report both per-recording scores and aggregate time-weighted values. Measure processing time so the gain can be judged alongside CPU cost.

Predefine the comparison rule independently of the correct label. Keep the earlier two-song replay as a separate experiment, including standalone public predictions and scenarios where the available systems can correct each other. A valid comparison can use the model output and other predictions at test time. An upper bound that selects whichever method happened to be right after reading the reference is not a deployable combination. Differentiate the two known full mixes, real guitar takes and synthetic regressions. Do not treat the number of method runs as the number of unique examples. Keep public competition per-file statistics separate from direct audio inference and from the local strict label metric. Aggregate competition results cannot establish simultaneous agreement or the effectiveness of an ensemble on those songs.

Evaluate boundaries and note-related evidence when the retained scoring sources permit. Explain disagreement between published and local results in terms of measured differences in preprocessing, checkpoint selection, decoding or source timing where these can be established. Avoid attributing a discrepancy to one cause without isolating it. Avoid making a universal recommendation from two songs, especially when the guitar set points in a different direction. Use fixed reproducible examples for regressions in signal processing, input validation and selector behavior. Keep the research scripts and compact summaries public while retaining source media locally.

## Verification and delivery

Use guarded automated tests to check model loading, short and silent material, chunk boundaries, malformed data, resource validation, cancellation and selection. Test both priorities and confirm older results still reopen. Exercise the real application code on representative material and compare it to the measured changes. Preserve the existing FFT, CQT, mixer, PDF, manual edits, practice backing, private feedback and icon behavior. Perform a final read-only review of source and staged changes, avoiding unrelated refactors. Recheck any repairs against the relevant regressions and rerun the final guarded suite before declaring acceptance. Native visual and listening acceptance require the owner's permission and stay deferred.

Increment the version consistently across the app, Windows metadata, packaging and handoff records. Update guidance and third-party notices for the options that actually work. Use the supported unsigned Development build. Maintain the existing no-cost signing policy for future SignPath and Store enrollment. Keep private media, analysis caches, new model files, service credentials and local workstation details out of the archive. Verify its manifest, Windows file metadata, source identity, optional resources, silent executable diagnostics, HTTPS update behavior, installation from the prior updater, offline cache reuse and recovery. Preserve old releases and tags, verify the new tag points to the tested commit, and compare every public download by size and SHA-256. Update the project record with the delivery details only after those checks have passed.

An inability to use one proposed external model should lead to an accurate partial-availability report and the strongest independently verified work in scope. If the actual runtime fails, avoid promoting that route as a verified option. Preserve the earlier working method and all prior release artifacts. A verified selectable method can remain experimental when another method is preferable on part of the corpus. Completion requires a clear account of the current implementation, remaining limitations, comparative results, the sample sizes behind them and any deferred verification.

## Scoreboard

Current score: 49/100 provisional
Last updated: 2026-12-13 16:00:07 KST
Rationale: Portable ChordFormer inference and publication checks passed. MuQ-BTC depends on published predictions.
Improved: Paired evidence on 182 inputs, cold and offline diagnostics, and verified public bytes.
Remaining gaps: Local MuQ-BTC inference, unseen full mixes, visual inspection and listening acceptance.
Next improvement: Repeat local measurements with independent full mixes and a verified MuQ-BTC model.

### Score history

- 2026-12-13 10:36:58 KST · 38/100 provisional. The existing two-song replay informs a hypothesis, with local inference and delivery pending.
- 2026-12-13 15:44:01 KST · 47/100 provisional. Developer requested inline usage labels only, removal of accuracy blurbs, a dark feedback layout and clear private handoff. Guarded source tests passed.

2026-12-13 16:00:07 KST · Approved developer delivery complete. Published the unsigned archive and verified all three public files by downloading their bytes. Existing assets and tag references passed preservation checks. Native UI and listening acceptance remain deferred. [Release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.18)

- 2026-12-13 16:00:07 KST · 49/100 provisional. Developer release downloads and prior version preservation verified.
