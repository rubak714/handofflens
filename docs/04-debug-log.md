# 🐞 Debug log

Real defects of this project, all from 26 December 2026. Claude made and found them while building. My own
entries follow when I have run into something myself.

| What looked fine | What was wrong | Found by | Fix |
|---|---|---|---|
| The last brief said: returned cases jumped from 25% to 35%, "worse" | the log takes in no new cases after 31 May, so only the difficult old ones were left | asking why everything changed in the last week | the weekly view ends where new cases end |
| A chart was called "Nothing gets better on its own" | the rate had risen from 55% to about 65% | reading the numbers behind the own title | a neutral title. Later this became [an experiment](05-evaluation.md) |
| 24% was called "better" than a range starting at 24% | the comparison used more digits than the table shows | reading the brief like a COO would | compare what the reader sees |
| The assumed cost was twice as high | a few cases forgotten for months were counted hour by hour | asking which cases make up the total | stop counting after two working days |
| The first evaluation page said that harder cases explain a part of the gap | the table below it did not show that | comparing each sentence with its table | the sentence was rewritten |
| Cases without a handoff took "0.0 days" | it was 36 minutes | looking at the picture | small values are shown in minutes |

They have one thing in common: all tests were green.
