"""Decides which of the day's six slots publish a post: 4, 5 or 6 a day, random but fixed for each date.
Usage: python3 tools/today_plan.py YYYY-MM-DD HOUR   (IST hour of the slot: 8, 10, 12, 14, 16 or 18)"""
import random,sys
day,hour=sys.argv[1],int(sys.argv[2]); slots=[8,10,12,14,16,18]
r=random.Random('globriddge-'+day); on=sorted(r.sample(slots,r.randint(4,6)))
slot=max([s for s in slots if s<=hour],default=8)
print('target',len(on),'slots',on,'this slot',slot,'PUBLISH' if slot in on else 'SKIP')
