import csv
import os
import random
import time

import requests

API_Key = os.environ.get("RIOT_KEY")
Server = "na1"
Queue = "Ranked_Solo_5x5"

Ranks = ["Bronze", "Silver", "Gold", "Platnium", "Emerald", "Diamond"]
Tiers = ["IV, III, II, I"]



Players_Per_Tier = 20

Max_Pages = {"Bronze": 10, "Silver" : 10, "Gold" : 10, "Platnium" : 10, "Emerald" : 10, "Diamond": 10}

Pause_seconds = 1.3

Random_Seed = 42

Out_Csv = "players.csv"

##obtain Id#

def get_Riot(url, params = None):
  for _ in range (5):
      time.sleep(Pause_seconds)
      r = requests.get(
              url,
              params = params,
              headers = {"X-Riot-Token": API_Key},
              timeout = 30,
            )
      if r.status_code == 200:
          return r.json()
      if r.status_code == 429:
          wait = int(r.headers.get("Retry-After", 10))
          print(f" Rate limited. Waiting {wait + 1} s...")
          time.sleep(wait + 1)
          continue
      if r.status_code == 403:
          raise SystemExit(
                  "403 Forbidden: your API key is expired."
                  "Get another one at developer.riotgames.com"
                  )
      if r.status_code >= 500:
          time.sleep(5)
          continue
      print(f" Req failed ({r.status_code}): {url}")
      return None
  return None
