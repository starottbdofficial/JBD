from datetime import datetime, timezone
import re
import requests

# সোর্স M3U প্লেলিস্ট URL
SOURCE_URL = "https://raw.githubusercontent.com/sm-monirulislam/jago_bd_auto_update_playlist-/refs/heads/main/jago_bd.m3u"
OUTPUT_FILE = "playlist.m3u"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; JBD-Playlist-Updater/1.0)"}


def fetch_and_convert():
    try:
        print("Fetching source playlist...")
        response = requests.get(SOURCE_URL, headers=HEADERS, timeout=20)
        response.raise_for_status()
        response.encoding = response.encoding or "utf-8"

        raw_text = response.text.strip()
        if not raw_text or "#EXTINF" not in raw_text.upper():
            print("ERROR: Source response is empty or not a valid M3U playlist. Existing file not overwritten.")
            return

        updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        updated_lines = []
        channel_count = 0

        for raw_line in raw_text.splitlines():
            line = raw_line.strip()
            if not line:
                continue

            if line.startswith("#"):
                # শুধু প্রথম #EXTM3U লাইনের নিচে আপডেট সময় যোগ করা
                updated_lines.append(line)
                if line.upper() == "#EXTM3U":
                    updated_lines.append(f"# Playlist update: {updated_at}")
                elif line.upper().startswith("#EXTINF"):
                    channel_count += 1
            else:
                # স্ট্রিম URL-এ ডোমেইন রিপ্লেস ও wmsAuthSign/referrer অংশ বাদ দেওয়া
                if "static.jagobd.com.bd" in line:
                    line = line.replace("static.jagobd.com.bd", "app24.jagobd.com.bd")
                if "?wmsAuthSign=" in line:
                    line = re.sub(r"\?wmsAuthSign=.*$", "", line)
                updated_lines.append(line)

        if channel_count == 0:
            print("ERROR: No channels found. Existing playlist.m3u not overwritten.")
            return

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(updated_lines) + "\n")

        print(f"Successfully converted {channel_count} channels to {OUTPUT_FILE} at {updated_at}")

    except requests.RequestException as e:
        print(f"Error fetching playlist: {e}")


if __name__ == "__main__":
    fetch_and_convert()
