# Private chord feedback and candidate recognizers

Plan Type: Approved implementation and delivery plan
Workstream: ToneMatch TMP private feedback and chord accuracy
Version: v02 for v0.1.17
Status: Developer prerelease published and verified
Created: 2026-12-12 09:31 KST
Last Updated: 2026-12-12 18:37:05 KST
Related Plan: v0.1.16 mixer guitar FFT and chord roots, delivered
Current Completion State: Offline feedback and icon, chord guidance, recording comparison, archive, update and three public downloads verified
Completed So Far: Feedback drafts and mock delivery, purpose-specific recommendations, icons, study, Windows ZIP and public release checks.
Remaining Work: Private intake deployment, visual acceptance and the long-term 95 percent accuracy goal remain open.
Current Blockers: Live operation needs a private repository, a server-side installation and a configured HTTPS endpoint.
Next Step: Verify a dedicated private intake deployment before enabling desktop submission.

## What feedback can teach us

ToneMatch TMP already keeps the detector event and the user's replacement symbol separately. In chord_edits.py, set_correction records the edit by event index. effective_voicing applies it to a copy for display. Build the submission from the original event, the correction and the selected analysis context. This preserves the candidate labels and observation evidence that existed when the detector made the mistake. The rendered chart after an edit has already replaced some of those values.

A user correcting C to Cmaj7 can reveal that the seventh was missed. If one of the engines already supplied Cmaj7, the example can also show when that engine deserved more weight. A user intentionally simplifying Cmaj7 to C for rehearsal has a different purpose. Ask whether the report describes the recording, a playable arrangement, or an uncertain interpretation. Use the recording category for adjudicating model errors. Keep guitar-part reports distinct from full-mix reports, since other instruments can supply the seventh, root or bass. Keep conflicting interpretations available for review.

Allow an explicit “prediction was correct” report as well as an edited or uncertain one. An unchanged event, an unopened chart, or a user pressing Save supplies no confirmation. Voluntary reports overrepresent difficult intervals and particularly engaged players. They are useful for finding failure modes. Estimate population-level accuracy on independently annotated recordings. Without source audio or reproducible features, a correction alone cannot replay the event through a new acoustic model.

## Rechecking candidates on the two full mixes

Use the v0.1.16 local results and the public MIREX demo timelines for Electra Glider and You were a puppet master. Both demo references use zero audio offset. The SHA-256 values of the complete demo JSON files begin with 51695f1499c9 and a62e4b038904 respectively and match the complete digests in the v0.1.16 ledger. Reuse the interval intersection scorer and the frozen supported-chord set. Parse the submitted timelines as Harte symbols, interpreting bare roots as major triads and spelling equivalents by pitch class. Represent diminished triads by intervals 0, 3 and 6. Clip the event ends to the evaluation duration. Sum matching seconds across both songs before dividing. Tonal root time is 609.17 seconds and supported exact-label time is 523.49 seconds. Both denominators retain abstentions.

| Source and configuration | Root match | Full chord match |
|---|---:|---:|
| v0.1.16 local, all three engines, root priority | 80.01% | 58.83% |
| v0.1.16 local, all three engines, chord priority | 77.51% | 61.52% |
| MIREX submitted ChordFormer intervals | 85.85% | 47.33% |
| MIREX submitted MuQ-BTC intervals | 79.52% | 66.47% |
| MIREX submitted SLASH intervals | 82.93% | 56.79% |

These new rows use existing published outputs. There is no new runtime benchmark, inference on GuitarSet, or Windows package for these three systems in this study. The MIREX Chordino submission and the existing local Chordino run have different timelines. The published Chordino timeline gives 51.09% full agreement on these two recordings under our scorer. The local Chordino baseline gives 61.52%. Keep the local baseline when deciding whether TMP users would benefit from changing an engine.

The differences matter more than a single ranking. MuQ-BTC achieved full matches for 56.68% of supported time on Electra Glider and 77.45% on the other song. ChordFormer scored 9.76% and 89.48% respectively. Combining the two songs hides this spread. MuQ-BTC alone was correct for 104.05 seconds that local Chordino missed, while local Chordino alone was correct for 78.18 seconds. A selector with perfect hindsight between these two could reach 81.40% on this sample. That figure measures complementary errors. An implementable selector has to make the choice without seeing the reference.

[Public Electra timeline](https://futuremirex.com/demos/audio-chord-estimation-2026/data/electra_glider.json) · [Public Puppet Master timeline](https://futuremirex.com/demos/audio-chord-estimation-2026/data/puppet_master.json) · [Released TMP selector study](https://github.com/JH-Prime/ToneMatchTMP/blob/v0.1.16/parent-session-runs/v0-1-16/selector-study.json)

## Which algorithms to test

For chord names, study MuQ-BTC's use of a mix of harmonic instruments and its temporal decoder. Its published classifier predicts rooted chord qualities, including several sevenths, with no independent slash-bass output. Retain full-mix bass evidence. A first inexpensive experiment can use existing separation and compare Chordino on the original waveform and on the harmonically weighted remix. Score that experiment under its own method name. The availability and redistribution terms of the final MuQ-BTC classifier still need verification before any distribution decision. [Authors' system description](https://futuremirex.com/portal/wp-content/uploads/2026/audio-chord-estimation/MuQ-BTC.pdf)

For roots and boundaries, compare ChordFormer's time-aware component estimates. It estimates the triad/root, bass and extensions including sevenths. Check the exact trained checkpoint and decoder before comparing a local port. The official implementation describes pretrained folds and GPU settings. Pin a reproducible source and confirm weight rights, CPU parity, cold-start latency and peak memory on Windows before making a user-facing option. Jiang and colleagues' earlier component decoder is a useful reference for separately testing evidence for a seventh and for a bass. A dictionary-based decoder can only produce the combinations its chosen dictionary contains. Preserve candidates such as unusual slash sevenths when a component model has only partial evidence. [ChordFormer implementation](https://github.com/mwaseemrandhawa/ChordFormer) · [Jiang et al. paper](https://archives.ismir.net/ismir2019/paper/000078.pdf)

For guitar voicing, compare Basic Pitch on the separated guitar with TMP FFT on the same PCM. Measure sustained pitch classes and onset timing against instrument annotations. Compare the note tracker on a clean guitar input as a control for separation artifacts. A guitarist may omit the root while the bassist plays it. Use independent bass-stem pitch observations and their duration to evaluate a slash-bass hypothesis. A passing note should have less influence than a bass that persists across the harmonic interval. Tune this distinction on development recordings and report note agreement and full chord agreement separately. [Spotify Basic Pitch](https://github.com/spotify/basic-pitch)

## Consent and the submission contract

Add a Feedback action to the selected event in the existing chord view. Show the original symbol, the corrected or confirmed symbol, the input type and the original engines' candidates. Require an explicit affirmative action after showing exactly which fields will leave the device, who can review them, and how reviewed examples will be used. Ordinary analysis, editing, saving, reopening, exporting and startup produce no requests to the intake. Closing the preview or changing the selection invalidates the pending consent. Failed submissions leave the chart usable. Keep the normal audio player and analysis lifecycle separate from this network request.

Use a versioned JSON object for one interval. Include a new random submission ID, application and schema versions, engine and priority, whole mix or separated guitar, judgment category, original and user-confirmed chord symbols, the original engine labels, optional observed pitch classes and the relative interval duration. Accept an uncertainty judgment and missing evidence for older saves. Use a discrete optional onset correction in milliseconds only if the user actually supplied one. Distinguish unavailable evidence from observed silence. A duration and an optional offset relative to the interval are sufficient for error grouping. Absolute song times, adjacent charts, song identifiers and full spectra are unnecessary.

The client constructs these fields individually and the receiver enforces the same allowlist. Exclude audio, recordings, filenames, paths, titles, audio hashes, full charts, lyrics, free text, device identifiers, usernames and the export JSON. Keep engine labels bounded to known engine IDs and valid chord symbols. A receiving host necessarily sees network connection metadata such as the source IP. Suppress request-body logging and configure the host's access-log policy before describing the feature to users. Describe it as private feedback. Anonymity would be a different guarantee.

## Private delivery and error handling

The Windows client sends a small HTTPS POST to one fixed operator-controlled endpoint. The broker validates the payload and uses a GitHub App installation token to write an issue to one private, feedback-only repository. Ordinary contributors need no GitHub account or access to other reports. Install the App only on the intake repository and grant issue writing and the metadata access needed to check the destination. Retain its signing key in server-side secret storage. Set the destination by immutable repository ID in server configuration. The request cannot select a repository, recipient, issue title, link or API endpoint. Disallow cross-origin redirects carrying the body. [GitHub App installation tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app) · [Create an issue](https://docs.github.com/en/rest/issues/issues#create-an-issue)

Before each write, verify that the installation sees the configured repository as private and writable. Fail closed on an uncertain check, revoked installation or visibility change. Restrict who can change repository visibility, membership, integrations and exports. Keep raw submissions outside the public application repository, updater and release packaging. Set explicit service quotas and a spending cap compatible with the owner's no-cost distribution policy. Decide hosting, retention, deletion procedure and permitted reviewers before launch. The privacy notice should name the operator, GitHub and the actual retention window. Do not promise deletion from third-party backups beyond the documented retention capability.

Double clicks and retries share one random ID for the consented payload. Use an atomic uniqueness constraint at intake and store only the payload hash, processing state and private issue reference in the receipt index. Reject reuse of an ID with different content. Mark a timed-out GitHub write as indeterminate and reconcile its opaque submission marker in the private repository before permitting another write. A timeout can mean the issue already exists. While reconciling, report a pending state to the desktop. Mark acceptance only after a private issue exists. No fallback to a public issue, email, public artifact or automatic submission on next launch. Rate-limit the endpoint, bound request sizes and avoid retaining source network addresses in the training dataset.

## Review and evidence of accuracy

Treat all incoming reports as proposed labels. Normalize enharmonic equivalents with the existing chord parser, preserve user intent, identify repeated submissions, and quarantine malformed or contradictory entries. Rank error patterns by input source, chosen priority, disagreement between engines and whether the disputed degree was actually observed. Two music annotations can reasonably differ in granularity, especially for inversions. Do not turn a single disputed seventh into a regression test with an asserted musical truth. [Study of annotator variation in harmony](https://doi.org/10.1080/09298215.2019.1613436)

First use curated examples to choose which errors to reproduce on authorized, independently annotated recordings. Acoustic training needs an appropriately licensed recording paired to the target or a separately justified training representation. The privacy-minimal feedback contract does not provide such a pair. For selector tuning, the reported engine candidates and reviewed corrections can supply direct training evidence. Keep the final evaluation on a separate named corpus, split by song or arrangement before tuning. A random submission ID cannot establish that two private reports came from different songs. Report per-song results and coverage. Include wrong roots, abstentions, seventh detection, bass agreement, exact chord agreement and change-point F1 within 200 ms. Track examples the old version had correct and the new version loses. The two current songs are a development comparison and 95% remains a long-term target.

## Acceptance and rollback

Test client serialization with planted paths, titles and unknown keys. Verify that preview cancellation sends zero requests, failures preserve edits, and retries display a truthful status. Test server validation and access control against a mock GitHub API, covering simultaneous retries, an interrupted successful write, expired credentials, destination visibility changes and oversized or malformed inputs. For an authorized deployment, use a synthetic chord correction in the designated private repository to verify delivery and the retention/deletion procedure before enabling real submissions. Keep the broker independently switchable so intake can stop while local analysis and editing continue to work. Collect only aggregate operational counters needed to diagnose failures. Public release reporting can contain reviewed aggregate scores and sample sizes.

## Scoreboard

2026-12-12 09:31 KST · 46/100 provisional. Source comparison, privacy boundary and acceptance criteria are defined. User satisfaction has not been scored. A tested private deployment and independently measured improvement would support a higher assessment in a later implementation phase.

## Confirmed implementation scope

Expose the feedback button in the main header at the top right, including before any recording is selected and following errors. Offer a general issue and a correction to one chord interval. Extend the previous allowlist solely for two short fields deliberately typed by the reporter describing the operation and the symptom. Preview precisely what will be submitted. Never attach logs, charts, filenames or paths automatically. Offer a local draft when live intake is unavailable. Keep opt-in material outside the repository and out of the ZIP. The ship criterion permits private intake to remain disabled until an identified operator, restricted repository, HTTPS service and end-to-end delivery have been verified.

Use the installed Fender Pro Control executable as an optional local source for its Windows application icon on startup and the main window. Include an original pedalboard icon in the portable executable and resources for computers without Pro Control. Inspection and tests may read PE resources without launching the installed application. Exercise the existing accuracy comparisons on the same reference intervals and quantify recovered and lost correct time. Only promote a new rule if the results support it. Report limitations for synthetic accompaniment and for externally submitted predictions. Preserve published release assets. Test the actual ZIP, resource inventory, version, silent diagnostics, update, and public download bytes before recording completion.

2026-12-12 11:56 KST · Scope approved. Implementation and validation started. The private service is enabled only following an actual private end-to-end check.

Display the root and detailed-chord recommendations at the engine selector. Use the measured population and keep the selected algorithm under user control.

2026-12-12 18:37:05 KST · Approved developer delivery complete. Published the unsigned archive and verified all three public files by downloading their bytes. Existing assets and tag references passed preservation checks. Native UI and listening acceptance remain deferred. [Release](https://github.com/JH-Prime/ToneMatchTMP/releases/tag/v0.1.17)
