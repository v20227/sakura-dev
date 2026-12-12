# Local workflow commands

Use Python 3.9+ and the absolute path to the installed `skills/sakura-dev/scripts` directory as `TOOLS`. Run from the target project root. The gate is for a single lead writer and one current outcome. Keep lightweight fixes in their existing record. No project command is taken from a work file.

## Recovery

```sh
python3 "$TOOLS/project_check.py" . --base "$BASE" --paths --json
python3 "$TOOLS/gate.py" status
```

Use a known accepted ancestor for BASE. Without one, omit --base and check history manually. Exit 1 from project_check means reconcile findings, 2 means incomplete inspection. Do not treat absence of findings as behavioral acceptance. Read existing state before changes. The gate maintains only its marked block inside WORK.md. Never adopt it over a conflicting active tracker.

## Explicitly authorized development

The following example assumes the source, tests and existing dependency files cover everything that can change this outcome. Include actual configuration, data migrations and assets where relevant. Choose files or small directories, outside build output, Git metadata and WORK.md. Use separate outcome IDs for independent acceptance scopes.

```sh
python3 "$TOOLS/gate.py" start M2 --goal "Reopen a saved draft" --next "Exercise restart" --mode full --input src --input tests --check suite --behavior reopen
python3 "$TOOLS/gate.py" check suite --environment local -- python3 -m unittest
python3 "$TOOLS/gate.py" observe reopen --environment desktop --expect "Body retained" --actual "Same text after restarting" --proof "run-18" --result pass
python3 "$TOOLS/gate.py" status
```

Start accepts --pending for a real unresolved product choice. Run confirm only after the decision. Use next with one action to update handoff. Use --independent for high-risk Lite work. Run only trusted, authorized check commands with no secret arguments. Output stays in the terminal. The receipt records the command, result, time and checked inputs. Observations need a real test and traceable proof. Binding includes the full declared input set. Changes to any one of these invalidate this outcome. Check completeness against the actual diff separately. If a path was deliberately renamed or removed, verify why, then use `inputs --input path1 --input path2` to replace the entire input set. This clears affected approvals and requires fresh checks. Missing proof or a changed completion digest also requires revalidation.

## Repair and closure

```sh
python3 "$TOOLS/gate.py" issue A --via reopen --repro "Open after restart"
python3 "$TOOLS/gate.py" failed A --tried "Flush before close" --evidence "Empty after restart"
python3 "$TOOLS/gate.py" diagnose A --evidence "Isolated test shows the alternate path is read"
python3 "$TOOLS/gate.py" resolve A
python3 "$TOOLS/gate.py" review --by "independent reviewer" --snapshot "$SNAPSHOT" --decision pass --proof "review receipt"
python3 "$TOOLS/gate.py" close
```

Initial reproduction costs zero attempts. After two failed repairs the direction pauses until distinct diagnostic evidence. Recheck the linked criterion after each repair before resolving. A review identifies the exact snapshot from status and a real independent assignment. Reviewer identity and observations are attestations, never inferred from a command. Only close after acceptance and any required independent verdict. Starting the next outcome retains a compact completion index. Preserve detailed receipts in the project's existing evidence history or a versioned checkpoint before advancing.
