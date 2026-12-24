# Fault catalogue

Each entry is a small, documented change that should make an application worse. Running these entries through the gate measures how many faults it catches. Harmless changes (controls) will sit here too, to measure how often the gate wrongly blocks.

Layout: `faults/<application>/<id>_<slug>/` holds `fault.yaml` (what it is and what the gate should do) and `fault.patch` (the change, applied with `git apply`).

| ID | Application | Kind | Change | Expected |
| --- | --- | --- | --- | --- |
| F001 | knowledge_intelligence | fault | Drop the top retrieved passage | Quick gate blocks |

## Seeding a fault as a pull request

```bash
git switch -c fault/F001-drop-top-passage
git apply faults/knowledge_intelligence/F001_drop_top_passage/fault.patch
git commit -am "Seed fault F001: drop the top retrieved passage"
git push -u origin fault/F001-drop-top-passage
```

Open a pull request from that branch. The quick gate should fail and attach its report. Keep the pull request open as a permanent example; never merge it.

Running the whole catalogue automatically, and publishing detection and false-block rates, is V1.0 work.
