#!/bin/bash
# Rebuild the plot polygons from the orthomosaics, step by step in the order of the original analysis.
# Run from an empty working folder (intermediate files are kept there):
#   mkdir work && cd work && HTP_ROOT=/path/to/HTP_el_batan POLY_OUT=/path/to/polygons bash /path/to/plot_grid/run_all.sh
set -e
D=$(cd "$(dirname "$0")" && pwd)
for s in 00a_rotation 00b_layout 01a_G8_raw 01b_G8_points 02a_G8_search 02b_G8_fit 02c_G8_fit2 02d_G8_fit3 02e_G8_rows_cols \
         03a_F8_points 03b_F8_search 03c_F8_fit 03d_F8_rows_cols 04_PC_polygons 05_EYT_map 06a_EYT_points 06b_EYT_block_search \
         06c_EYT_section_search 06d_EYT_fit2 06e_EYT_table 06f_EYT_aff 06g_EYT_aff2 06g2_EYT_windows 06h_EYT_aff3 07_EYT_polygons \
         08a_flight_mosaics 08b_affine 08c_apply_affine 08d_section_shifts; do
    echo "=== $s"; python3 "$D/$s.py"
done
