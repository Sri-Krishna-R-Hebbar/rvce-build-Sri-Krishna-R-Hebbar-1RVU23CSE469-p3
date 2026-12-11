# ASSUMPTIONS

1. We would consider 08-12-2026 as the last date , as the promised_by is on or before this end date itself.
2. If any promise falls on some hub's holiday then the deadline moves to the next day. Like in SF4004, SF4007, SF4012 and SF4102 (PNQ-HADP) and SF4008 (BLR-KORA) we saw this case , so we move onto the next day for them if they are delivered , some of them aren't delievered , so they are excluded and called "breached".
3. So even if a shipment arrived later even after a holiday shift , it is still considered as late.
4. If any hub's delivery is on a holiday , then its considered odd , and I wouldnt consider it as late delivery.
5. Delievered exactly on time counts as on-time.
6. I consider the date in SF4101 as the format day/month/year as if its considered as month/day , it would way earlier than what was promised which doesn't look right.
7. SF4103 is promised_by before even creation, which might be wrong, and hence considered as an error. 
8. No timezone is given, so i dont convert or do anything with that.
9. I consider only the holidays list given in the p3_holidays.txt and don't consider anything else as holidays.