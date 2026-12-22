#!/bin/bash
# faster-whisper transcripts of every Kanye file, most useful speech first.
cd /home/user/claude-test-2.0/kanye-src
R=raw
python3 tools/fw.py txf base.en \
  $R/12_nike-issues-adidas-deal.mp4 $R/19_wsj-apology-news.mp4 $R/21_bbc-adidas-cuts-ties.mp4 $R/18_chicago-return-news.mp4 \
  $R/23_vmas-2009-taylor-swift.mp4 $R/22_msg-yeezy-season-3.mp4 $R/09_fast-company-uncut.mp4 $R/10_forbes-yeezy-process.mkv \
  $R/08_x17-free.mp4 $R/04_how-kanye-built-yeezy.mp4 $R/02_tragic-tale.mp4 $R/03_incredible-story.mp4 $R/05_funniest-moments.mp4 \
  $R/06_kanye-and-fashion-doc.mp4 $R/01_rise-of-kanye-doc.mp4 \
  $R/16_ig01_DhDyvA4NmrM.mp4 $R/20_ig02_Dfhl5Qrtsvn.mp4 $R/24_ig03_DZDtl_mP_88.mp4 $R/29_ig04_DY1_omkzusb.mp4 \
  $R/33_ig08_DaO-tPxRHvO.mp4 $R/28_ig09_De_lUvFPlVi.mp4 $R/34_ig10_CiYwxQVjG8-.mp4 $R/26_ig11_DboIyQ_MIoO.mp4 $R/30_ig12_DgWBYfRNbrM.mp4 \
  $R/07_through-the-wire.mp4 proxy/13_edit-i-guess-well-never-know.mp4 $R/15_edit-look-at-ya-runaway.mp4 $R/17_edit-beautiful-morning-4k.mp4 \
  $R/11_scene-pack.mp4 $R/25_yeezy-700-hospital-blue.mp4 $R/27_yeezy-350-cinder-trailer.mp4 $R/32_yeezy-boost-commercial.mp4 2>&1 | grep -v -i warning
