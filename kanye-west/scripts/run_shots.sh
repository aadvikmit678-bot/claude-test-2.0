#!/bin/bash
# One thumbnail per shot for every Kanye video, shortest first.
cd /home/user/claude-test-2.0/kanye-src
for k in 34_ig10_CiYwxQVjG8- 33_ig08_DaO-tPxRHvO 29_ig04_DY1_omkzusb 28_ig09_De_lUvFPlVi 30_ig12_DgWBYfRNbrM 17_edit-beautiful-morning-4k \
  23_vmas-2009-taylor-swift 25_yeezy-700-hospital-blue 19_wsj-apology-news 16_ig01_DhDyvA4NmrM 20_ig02_Dfhl5Qrtsvn 24_ig03_DZDtl_mP_88 \
  26_ig11_DboIyQ_MIoO 27_yeezy-350-cinder-trailer 32_yeezy-boost-commercial 18_chicago-return-news 13_edit-i-guess-well-never-know \
  14_jeen-yuhs-roc-a-fella 31_urban-music-seminar-2004 21_bbc-adidas-cuts-ties 15_edit-look-at-ya-runaway 07_through-the-wire \
  11_scene-pack 22_msg-yeezy-season-3 09_fast-company-uncut 12_nike-issues-adidas-deal 10_forbes-yeezy-process 04_how-kanye-built-yeezy \
  05_funniest-moments 03_incredible-story 08_x17-free 02_tragic-tale 06_kanye-and-fashion-doc 01_rise-of-kanye-doc; do
  f=$(ls raw/$k.* | head -1)
  [ -s sheets/$k.json ] && continue
  python3 -I ../tools/footage/shots.py "$f" sheets "$k" 0.30 2>&1 | tail -1
done
echo SHOTS_DONE
