## Differences found and fixed

In the new programs:

| What was wrong | What showed it |
|---|---|
| CBACT01C: the two unused entries of the repeating record had a signed zero; the original leaves an unsigned one | Hand-written cases |
| CBACT01C: the variable-length record copied an unsigned amount as it was; the original writes it with a sign | Generated cases |
| Opening a sequential file that is a folder gave status 30; the original gives 37 | Generated cases |
| CBTRN02C: when closing the rejects file fails, the original reports the status of a different file, `0000` | Suite, injected file error |
| **A record added to an indexed file was read back at the end instead of in key order by the next program.** Ten thousand single-program cases had not shown it; the first chained night did | Chained nights |

In the harness itself, where a mistake would make the evidence worth less:

| What was wrong | What showed it |
|---|---|
| File record areas kept their content from the previous case in the same process. Programs are now unloaded between cases | Generated cases, then a run with one process per case |
| An injected error could replace "record not found", which no real error does | Suite |
| The COBOL side of the night went on after a program had stopped | Chained nights |
| The reader attached `NOT INVALID KEY` to the wrong statement, so a branch was missing | Reading the branch list |
| The clock changed hundredths of a second between two builds | Comparing the build with probes to the one without |
