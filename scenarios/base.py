"""Helpers for generated practical scenarios. Everything is synthetic and seeded."""
import hashlib
import random
from datetime import datetime, timedelta, timezone

KST=timezone(timedelta(hours=9))
UTC=timezone.utc

class World:
    """A seeded clock and event list, so a scenario can be rebuilt byte for byte."""
    def __init__(self,seed):
        self.r=random.Random(seed)
        self.events=[]
    def add(self,when,line):
        self.events.append((when,len(self.events),line))
    def lines(self):
        return [line for _,_,line in sorted(self.events)]
    def hexid(self,n=8):
        return "".join(self.r.choice("0123456789abcdef") for _ in range(n))

def at(text,zone=KST):
    return datetime.strptime(text,"%Y-%m-%d %H:%M:%S").replace(tzinfo=zone)

def after(when,seconds):
    return when+timedelta(seconds=seconds)

def fingerprint(text,n=6):
    return hashlib.sha256(text.encode()).hexdigest()[:n]
