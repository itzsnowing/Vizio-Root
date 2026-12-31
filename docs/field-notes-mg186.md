# MG186 field notes (second-unit reproduction)

Reproduced on another V505-G9 / firmware 2.600.596.0-10 unit. Lessons that
cost hours, in the order they bite:

## Home app row: sorted UIDs must be JSON strings
`/app/loki/home/apps/sorted` entries must be strings (`["5504","122",...]`).
Writing numbers (`[5504,122,...]`) renders every tile grey and unclickable,
while Recent Apps still works. SysRegInspector quoting trap: from a
single-quoted SSH command, the value needs double-escaped quotes
(`-v "[\\\"5504\\\",\\\"122\\\"]"`) to store strings; single-escaped quotes
store numbers. Verify with GET: entries must show quotes.

## Cloud Home bundle overrides local templates
A downloaded `home-manifest.json` + `.lokibundle` in
`/vendor/data/app/storage/loki/` silently overrides `loki_dev` templates on
next Loki start / HOME reload, and re-downloads during a run. Durable fix:
at Loki start, move manifest/bundle aside and create *directories* at
`home-manifest.json` and the known bundle path so downloads cannot write
them. Blocking `catalog-prod.smartcasttv.com` breaks the app row (spinner);
blocking `images.vizio.com` blanks icons. DNS blocking is not the fix.

## owner-bootd autostart
`systemctl start owner-bootd` fails from inside the Loki container. Launch
the `owner-bootd` binary directly from `loki.sh` (background, if not already
running) — tile launcher then survives reboots and HOME reloads.

## launch-on-tv.sh: no hexdump in bootd environment
Bootd's PATH lacks `hexdump`; launch blocks at step 1. Replace
`hexdump -v -e '1/1 "%02x"'` pipelines with `md5sum | cut -c1-32`.

## One Alpine launch per cold boot
Repeated dry-runs/launches in one stock boot exhaust held-RAM allocations:
`insmod ram_log_probe.ko: No space left on device` with plenty of /tmp free.
Reboot stock, then launch directly without a dry-run.

## IR HOME code varies by remote
Some remotes send HOME as `0x2d`, not repo `MENU_HOME 0x43`. Accept both.
Log last IR frame to a file; press button first, then read the log.

## Alpine SSH: rootfs ownership
CI rootfs ships `/root`, `/root/.ssh`, `/etc/shadow` owned by uid 1001;
Dropbear rejects key login (`/root must be owned by user or root`). Fix
ownership to 0:0 in rootfs / at net-up.

## Alpine Wi-Fi profile
Staged `wpa.conf` may contain no `network=` block if stock profile is empty.
Write your own on the USB stick; keep credentials on-stick only.

## Dashboard timezone
`owner_dash.c` defaults TZ to PST8PDT. Export your TZ before starting it;
a running dashboard caches TZ at process start, restart after changing.
Run exactly one dashboard process: two instances fight over /dev/fb0 and the
fbterm status bar flickers. Touch `/tmp/owner-fb-pause` for fullscreen apps.

## Windows screen mirror
Browser mirror needs HTTPS (getDisplayMedia secure context), so it fails on
plain-HTTP LAN. `mirror_win_to_tv.py` (Pillow ImageGrab -> POST
/api/mirror-frame) is the Windows equivalent of `mirror_mac_to_tv.py`.
~5 fps: photo/slideshow grade, not gaming. Local apps (dashboard, DOOM)
render on-TV at full speed; only the network mirror is slow.

## Prime Video registry UID
Prime Video is registry UID `123` in apps/all, not catalog id 29788.
Keeper row example: YouTube 5504, Netflix 122, Prime 123, WatchFree+ 111648,
Tubi 123342, Amazon Music 146961, Pandora 23293.
