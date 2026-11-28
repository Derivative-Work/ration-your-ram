#!/usr/bin/env bash
# The v1.0 release (user, Nov 28: "update the brief, then create the GitHub release"; production log 168), the way the
# series' earlier videos made theirs: the upload files with their captions and thumbnails, and the production archive
# git doesn't hold, in tars under GitHub's 2 GiB per-asset limit. Staged in release/ (git-ignored; the videos
# hard-linked), then a GitHub release of this repository with docs/release_notes.md.
#
#   ration_your_ram.mp4                  the main video, the YouTube upload file (deliverables/)
#   ration_your_ram_short_<name>.mp4     the two Shorts, 1080x1920 (deliverables/), and their .en.srt captions
#   ration_your_ram.en.srt               the main video's captions (deliverables/)
#   ration_your_ram_thumbnail_<A-D>.png  the four thumbnail options (deliverables/thumbnails/)
#   inputs-mix.tar       the human's mixes and their stems (audio/mix: the rough mix of Nov 25 to the master of Nov
#                        27d), none of which can be regenerated
#   takes-yue2-voice.tar the YuE2 song and piano takes (runs/new/song, runs/new/credits_piano) and the announcer's takes
#                        (runs/new/vo_intro, runs/new/vo_tag): every take, chosen or not
#   takes-acestep.tar    ACE-Step's takes: Act 2a on the new box (runs/new/song_take, verse1, verse1_chorus), the old
#                        box's intro (runs/old) and the bring-up runs on both boxes (runs_bringup)
#   pictures.tar         every generated still, clip and cutout, used or not, and the review page's captures (assets/gen)
#   footage.tar          the two live shots as the video uses them: S09's three clips cut together, and S32 from the
#                        frame the shot starts (footage/s09_2026-11-27/S09_*.mp4, footage/s32_2026-11-27/S32_*.mp4)
#   SHA256SUMS           for every file above; the files inside the tars are in MANIFEST.sha256
# Each run's record (run.json, its power and memory logs, its terminal recording, the scores) is in git already; the tars
# carry only the audio git doesn't.
# Left out: the receipt (private/) and the full screen recording (footage/s12_*: the human's Mac), both shown in the
# video only as cropped and redacted; the camera originals (footage/s09_*/C*.MP4, footage/s32_*/C*.MP4), whose cut
# encodes are in footage.tar; the earlier footage of the new box and the reference photos (footage/new_box_*,
# footage/reference_*); the PCPartPicker PDFs (their text is in git); the test runs' audio (runs_aux); the animatic's
# hard-linked copies (video/public/gen); the people kit library (assets/vendor/aso, from All Systems Operational);
# renders, frames, animatics and review copies, which regenerate from the logged commands; the restoration model's
# analyses and checkpoints (Act 3, cut; analysis/, music-deslop-data); and the Claude Code session transcript.
#
# Usage: scripts/release.sh [--create]   (stages release/; --create also creates the release v1.0 with gh)
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
TAG=v1.0
R=release
P=ration_your_ram
SHORTS=(chorus bridge)  # METADATA.md's order
mkdir -p "$R"
rm -f "$R"/*.mp4 "$R"/*.srt "$R"/*.png "$R"/*.tar "$R"/SHA256SUMS
FILES=("$P.mp4")
ln "deliverables/$P.mp4" "$R/$P.mp4"
for s in "${SHORTS[@]}"; do
  ln "deliverables/${P}_short_$s.mp4" "$R/${P}_short_$s.mp4"
  FILES+=("${P}_short_$s.mp4")
done
cp "deliverables/$P.en.srt" "$R/$P.en.srt"
FILES+=("$P.en.srt")
for s in "${SHORTS[@]}"; do
  cp "deliverables/${P}_short_$s.en.srt" "$R/${P}_short_$s.en.srt"
  FILES+=("${P}_short_$s.en.srt")
done
for t in A B C D; do
  cp "deliverables/thumbnails/${P}_thumbnail_$t.png" "$R/${P}_thumbnail_$t.png"
  FILES+=("${P}_thumbnail_$t.png")
done
# Sorted, without the local user and group, so the same files give the same tar.
TAR=(tar --sort=name --owner=0 --group=0 --numeric-owner)
audio() { find "$@" -type f \( -name '*.flac' -o -name '*.wav' -o -name '*.mp3' \) | sort; }
"${TAR[@]}" -cf "$R/inputs-mix.tar" audio/mix
"${TAR[@]}" -cf "$R/takes-yue2-voice.tar" -T <(audio runs/new/song runs/new/credits_piano runs/new/vo_intro runs/new/vo_tag)
"${TAR[@]}" -cf "$R/takes-acestep.tar" -T <(audio runs/new/song_take runs/new/verse1 runs/new/verse1_chorus runs/old runs_bringup)
"${TAR[@]}" -cf "$R/pictures.tar" assets/gen
"${TAR[@]}" -cf "$R/footage.tar" footage/s09_2026-11-27/S09_*.mp4 footage/s32_2026-11-27/S32_*.mp4
FILES+=(inputs-mix.tar takes-yue2-voice.tar takes-acestep.tar pictures.tar footage.tar)
(cd "$R" && sha256sum "${FILES[@]}" > SHA256SUMS)
for f in "${FILES[@]}" SHA256SUMS; do
  (( $(stat -c %s "$R/$f") < 2147483648 )) || { echo "$f is over 2 GiB" >&2; exit 1; }
done
# every file in the tars as the manifest lists it (or tracked by git, as a few small notes in assets/gen are)
TRACKED=$(mktemp); git ls-files > "$TRACKED"
for t in inputs-mix takes-yue2-voice takes-acestep pictures footage; do
  tar -tf "$R/$t.tar" | grep -v '/$' | while IFS= read -r f; do
    grep -qxF "$f" "$TRACKED" || grep -qF "  $f" MANIFEST.sha256 || { echo "$f: not in MANIFEST.sha256" >&2; exit 1; }
  done
done
rm -f "$TRACKED"
# and the manifest still matching them and the deliverables
(grep -F -e "  audio/mix/" -e "  runs/" -e "  runs_bringup/" -e "  assets/gen/" -e "  footage/s09_2026-11-27/S09_" \
  -e "  footage/s32_2026-11-27/S32_" -e "  deliverables/" MANIFEST.sha256 | sha256sum -c --quiet) \
  || { echo "MANIFEST.sha256 is stale" >&2; exit 1; }
ls -l "$R"
cat "$R/SHA256SUMS"
if [[ ${1:-} == --create ]]; then
  gh release create "$TAG" --target main --latest --title "Ration Your RAM v1.0" --notes-file docs/release_notes.md \
    "${FILES[@]/#/$R/}" "$R/SHA256SUMS"
fi
