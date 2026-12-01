# Final FlytBase Submission Checklist

The code/report package is prepared. Complete these items manually before submitting:

## Private GitHub repository

- [ ] Create a **private** GitHub repository for AEROGUARD.
- [ ] Push the complete project source, tests, README, architecture artifacts and report.
- [ ] Confirm the repository is private and contains no API keys, `.env`, local database files or the confidential source assignment PDF.
- [ ] Invite `assignments@flytbase.com` as a repository collaborator.
- [ ] Verify the collaborator has access before submission.

## Screen recording and voiceover (mandatory)

- [ ] Record the sample session being processed from a clean database.
- [ ] Show the synthetic visual frame gallery and selected-frame preview, clearly identifying the stills as illustrative assets.
- [ ] Show frame descriptions, telemetry fields and the indexed frame timeline.
- [ ] Show the blue Ford F150 sightings and search results by object/time/zone.
- [ ] Show after-hours and midnight loitering alerts with their evidence frame IDs.
- [ ] Show the one-sentence context summary and ask the analyst follow-up questions.
- [ ] Run `python scripts/benchmark_pipeline.py --sizes 100,500,1000` and show the scalability output.
- [ ] Explain the architecture, appearance-group limitation and optional VLM/LangChain paths.
- [ ] Include a clear **voiceover in your own voice**. The assignment explicitly says videos without voiceover will be incorrectly evaluated.
- [ ] Upload the video(s) with view access enabled.

## Report and final submission

- [ ] After recording, add the video link(s) to the PDF report or its submission email so the report references the actual recordings.
- [ ] Re-run `pytest` (14 tests) and the sample CLI demo from the final repository clone.
- [ ] Submit the private repository link, PDF report and video link(s) through the personalized FlytBase submission page before **Thursday, December 3, 2026, 12:15 PM IST**.
- [ ] Do not share the personalized submission link or confidential assignment PDF publicly.
