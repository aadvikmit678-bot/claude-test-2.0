#!/bin/bash
# Tag every shot as footage or photo. Two at a time: the long doc alone, the rest in a row.
cd /home/user/claude-test-2.0/kanye-src
m() { f=$(ls raw/$1.* | head -1); python3 -I ../tools/footage/motion.py "$f" "sheets/$1.json"; }
m 01_rise-of-kanye-doc &
( for k in 04_how-kanye-built-yeezy 03_incredible-story 06_kanye-and-fashion-doc 05_funniest-moments 02_tragic-tale 15_edit-look-at-ya-runaway 11_scene-pack 10_forbes-yeezy-process 07_through-the-wire; do m $k; done ) &
wait
echo MOTION_DONE
