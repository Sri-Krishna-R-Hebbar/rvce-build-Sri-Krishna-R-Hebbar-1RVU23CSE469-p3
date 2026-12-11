# SUBMIT

## How to run

Install once with `pip install -r requirements.txt`, then run:

```
python app.py
```

Open http://127.0.0.1:5000

## My first prompt

Tool: Claude Code

> explain me the problem statement , and look at the assumptions i have made in ASSUMPTIONS.md and then give me the code for what is necessary one by one , divide it into steps.

## Assumptions I made

1. The report date, 2026-12-08, is the last date included. Every shipment due on or before it is counted.
2. If a promised date falls on the hub's holiday, the deadline moves to the next day (SF4004, SF4007, SF4012, SF4102 at PNQ-HADP and SF4008 at BLR-KORA). Those still not delivered are counted as breached.
3. A shipment delivered after the shifted deadline is still late.
4. A shipment delivered on the hub's holiday is not counted as late (SF4010).
5. Delivery exactly at the deadline counts as on time (SF4100).
6. The date in SF4101 is day/month/year. Read as month/day, it would be far earlier than the promise.
7. SF4103 was promised before it was created, so it is treated as a data error and left out of the counts.
8. No timezone is given, so no conversion is done.
9. Only the holidays in `p3_holidays.txt` count as holidays.

## One thing the AI got wrong and how I caught it

The AI left Flask debug mode on (`debug=True`), which should not be in a submitted app. It pointed this out when I asked it what mistakes were in its code. Debug mode is now off.

## One bug I hit and how I fixed it

After I moved the CSV and holiday files into a `data/` folder, the paths in `app.py` still pointed next to the script, so the app could not find them. I added `"data"` to `DATA_FILE` and `HOLIDAY_FILE`.

## What I would do with more time

- List the breached shipment IDs under each hub, so operations can follow up on them.
- Show undelivered shipments separately from late deliveries.
- Add tests for the holiday, exact-deadline and date-format cases.
- Report bad rows on the page instead of failing on an unreadable date.
