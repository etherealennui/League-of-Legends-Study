import csv
import os
import random
import time

import requests

API_Key = os.environ.get("RIOT_KEY")
Server = "na1"
Queue = "RANKED_SOLO_5x5"

Ranks = ["Iron","Bronze", "Silver", "Gold", "Platinum", "Emerald", "Diamond"]
Tiers = ["IV", "III", "II", "I"]



Players_Per_Tier = 20

Max_Pages = {"Iron": 10, "Bronze": 10, "Silver" : 10, "Gold" : 10, "Platinum" : 10, "Emerald" : 10, "Diamond": 10}

Pause_seconds = 1.3

Random_Seed = 42

Key_Csv = "player_key_PRIVATE.csv"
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

def get_puuid(entry):
    if entry.get("puuid"):
        return entry["puuid"]
    summoner_id = entry.get("summonerId")
    if summonder_id:
        data = get_Riot(
                f"https://{Server}.api.riotgames.com/lol/summoner/v4/summoners/{summoner_id}"
                )
        if data:
            return data.get("puuid")
        return None

def sample_division(rank, division, how_many):
      url = (f"https://{Server}.api.riotgames.com/lol/league/v4/entries/"
             f"{Queue}/{rank.upper()}/{division}")
      page = random.randint(1, Max_Pages[rank])
      entries = []
      while page >= 1:
          data = get_Riot(url, params = {"page": page})
          if data:
              entries = data
              break
          page //=2
      return random.sample(entries, k=min(how_many, len(entries)))

def main():
    if not API_Key:
        raise SystemExit("RIOT_KEY is not set. See top of file.")
    random.seed(Random_Seed)
    per_division = Players_Per_Tier // len (Tiers)

    rows = []
    seen = set()
    skipped = 0

    for rank in Ranks:
        for division in Tiers:
            print(f"Sampling {rank} {division}...")
            for e in sample_division(rank, division, per_division):
                puuid = get_puuid(e)
                if not puuid:
                    skipped += 1
                    if skipped == 1:
                        print("Puuida not found.", list (e.keys()))
                    continue
                if puuid in seen:
                        continue
                seen.add(puuid)
                rows.append({"puuid": puuid,
                                 "rank": rank,
                                 "division" : division,
                                 "league_points": e.get("leaguePoints"),
                                 "wins": e.get("wins"),
                                 "losses": e.get("losses"),
                                 })
    puuids = [row["puuid"] for row in rows]
    public_rows = []
    key_rows = [] #encrypt puuids! no leaky data here! :>
    for number, row in enumerate(rows, start=1):
        player_id = f"player_{number}"
        key_rows.append({"player_id": player_id, "puuid": row["puuid"]})
        public_row = {"player_id": player_id}
        for column, value in row.items():
            if column != "puuid":
                public_row[column] = value
        public_rows.append(public_row)

    with open(Out_Csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames = list(public_rows[0].keys()))
        writer.writeheader()
        writer.writerows(public_rows)

    with open(Key_Csv, "w", newline = "") as f:
        writer = csv.DictWriter(f, fieldnames = ["player_id", "puuid"])
        writer.writeheader()
        writer.writerows(key_rows)

    print(f"\nDone. Collected {len(puuids)} unique players"
            f"({skipped} skipped for missing puuid).")
    print(f"Saved rank info to {Out_Csv}")
    
    return puuids
                

if __name__ == "__main__":
    puuids = main()

